# Keep an MCP Connection Ready for Tool Calls

This module uses `asyncio` for asynchronous tasks and `threading` to keep
their event loop running in the background. A **thread** is an execution path
inside the Python process; the assistant's normal chat loop runs on its main
thread while the MCP event loop runs on another. An **event loop** schedules
async operations and resumes them when their I/O is ready.

MCP client methods such as listing or calling tools are asynchronous. The
assistant's dispatcher is ordinary synchronous Python, so `_run` is the
bridge: it submits one async operation to the other thread's loop and waits
for the result before continuing.

## Bridge Synchronous Assistant Code to Async MCP

```python
SERVER_FILE = str(Path("mcp_servers/utilityServer.py").resolve())
TOOLS = []
NAMES = set()

_loop = None
_client = None

def _run(coroutine):
    return asyncio.run_coroutine_threadsafe(coroutine, _loop).result()

async def _connect():
    transport = StdioTransport(
        command=sys.executable,
        args=[SERVER_FILE],
        keep_alive=False
    )
    client = Client(transport)
    await client.__aenter__()
    return client
```

- `SERVER_FILE` starts as a relative path. `Path(...).resolve()` produces an
  absolute filesystem path, and `str(...)` stores that path as ordinary text
  for the process launcher.
- `TOOLS` is a list of model-facing tool schemas. `NAMES` is a set of tool
  name strings used later by the router. `_loop` and `_client` begin as
  `None`; `start()` fills them before any remote tool call is made.
- `_run(coroutine)` receives a coroutine object, such as the object created
  by `_connect()` or `_client.list_tools()`. `asyncio.run_coroutine_threadsafe`
  submits it to `_loop` from the assistant's main thread. It returns a
  future-like handle; `.result()` waits (blocks this caller) until the async
  operation finishes, then returns its value. For `_connect()`, that value
  is the connected client.
- `sys.executable` is the path of the Python interpreter currently running
  the assistant. `StdioTransport` uses that executable as the command and
  `SERVER_FILE` as its script argument, so the server starts as a child
  process using the same interpreter. Standard input/output are the channels
  the two processes use to exchange MCP messages. `keep_alive=False` means
  the transport does not preserve the server process after its connection
  is closed.
- `Client(transport)` creates the MCP client around that communication
  channel. `await client.__aenter__()` opens its async context. Normally an
  `async with` statement calls this method automatically; here it is called
  directly so `_connect` can return the still-open client to synchronous
  code. The returned value from `_connect()` is that `client`.

The bridge's value flow is:

```text
_client.list_tools() -> coroutine object
    -> _run(coroutine)
    -> schedule on _loop's thread
    -> .result() waits on assistant thread
    -> list of discovered tool descriptions
```

## Discover the Remote Tools

```python
def start():
    global _loop, _client

    _loop = asyncio.new_event_loop()
    threading.Thread(target=_loop.run_forever, daemon=True).start()
    _client = _run(_connect())

    for tool in _run(_client.list_tools()):
        TOOLS.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema,
            },
        })
        NAMES.add(tool.name)
```

`asyncio.new_event_loop()` creates the loop. A daemon thread runs it in the
background; a daemon thread does not keep Python alive after the main program
has finished. `start()` connects to the server, asks for its tool descriptions,
converts each schema into the shape expected by the chat model, and stores
each name in `NAMES`. The assistant can now show these tool definitions to
the model and identify which names are remote.

`global _loop, _client` tells Python these assignments should update the
module-level variables rather than create local names inside `start`.
`threading.Thread(...)` builds a thread configured to run `_loop.run_forever`;
`.start()` begins it. The loop keeps processing submitted coroutines until
shutdown.

`_run(_connect())` calls the async function, creating a coroutine, then
bridges it to the newly running loop. Its returned client is assigned to
`_client`. Next, `_run(_client.list_tools())` waits for a list of remote tool
descriptions. Each `tool` is converted to a dictionary for the model and its
name is inserted into the `NAMES` set.

For a discovered weather tool, the description might supply:

```text
tool.name         -> "get_city_weather"
tool.description  -> "Returns weather for a city"
tool.input_schema -> {"type": "object", "properties": {"city": ...}}
```

The resulting model-facing schema stores the name and description under
`"function"` and maps `input_schema` to `"parameters"`. The same name is
added to `NAMES`, allowing later routing to recognize it.

### Convert one MCP description into the model's schema

```python
def _to_openai_tool(tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema,
        },
    }
```

`tool` is one MCP tool-description object returned by `list_tools()`.
`tool.name`, `.description`, and `.input_schema` read its three fields.
The returned Python dictionary changes the outer shape to the chat
completion API's expected function-tool format. For example, the input
schema's `{"type": "object", ...}` becomes the value of `"parameters"`; its
fields are not parsed or executed here. `TOOLS.append(...)` stores this
converted dictionary for the next model request.

This conversion is a boundary between two formats:

```text
MCP tool description object
  -> _to_openai_tool
  -> ordinary Python dictionary
  -> included in chat request's tools list
```

## Invoke and Read a Tool Result

```python
def run_tool(tool_call):
    func_name = tool_call.function.name
    try:
        arguments = json.loads(tool_call.function.arguments or "{}")
        result = _run(_client.call_tool(func_name, arguments))
        text = _result_to_text(result)
        if result.is_error:
            text = f"Error while running {func_name} : {text}"
    except Exception as e:
        text = f"Error while running {func_name} : {e}"
    return text
```

`func_name` is the model-requested tool name. Its argument field is JSON
text, for example:

```text
before json.loads: "{\"city\": \"Mumbai\"}"
after json.loads:  {"city": "Mumbai"}
```

The first value is a string; `json.loads` converts it to a Python dictionary
so it can be passed as the second argument to
`_client.call_tool(func_name, arguments)`. `_run` schedules that async MCP
call on the background loop and waits for the result. The result object has
content blocks and an `is_error` flag. `_result_to_text` extracts text blocks
into a string. If the protocol says it is an error, the code prefixes the text with the
tool name. If parsing, logging, invocation or result conversion raises an
exception, `except` converts it into a readable error string. Either way,
`text` is the string returned to the assistant's outer tool loop.

The `try` contains argument conversion, logging, remote invocation, result
conversion and protocol-error handling. `as e` names an exception object
raised in any of those operations. `log(...)` records both the attempted call
and the final string; it does not replace the returned value.

### Extract readable content from the MCP response

```python
def _result_to_text(result):
    parts = []
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
    return "\n".join(parts).strip()
```

`result.content` is a list of content items. Each `item` has a `type`; when
it equals `"text"`, `item.text` is appended. Simplified illustrative view of fields on the content objects (the code reads
these as attributes, such as `item.type`, not as dictionary keys):

```python
[
    {"type": "text", "text": "10:42 AM"},
    {"type": "image", "data": "..."},
    {"type": "text", "text": "local time"},
]
```

`parts` becomes `["10:42 AM", "local time"]`. Joining inserts a newline
between those text values, and `strip()` removes whitespace at the two ends.
The image item is skipped because its `type` is not `"text"`. An empty text
list returns `""`.

### Close the connection at process shutdown

```python
def stop():
    global _client

    if _client is not None:
        try:
            _run(_client.__aexit__(None, None, None))
        except Exception as e:
            log(f"Could not close the MCP connection cleanly: {e}")
        _client = None
```

`global _client` allows the function to clear the module-level reference.
The `if` prevents attempting to close a connection that was never created.
`__aexit__(None, None, None)` is the async context-manager exit method; the
three `None` values say no exception is being passed into the context exit.
`_run` schedules that cleanup on the same event loop and waits for it.
If shutdown raises, the exception message is logged. Finally `_client` is
set to `None`, so this module no longer treats it as an open connection.

The assistant registers `mcp_client.stop` with `atexit.register(...)` after
startup. Python calls the registered function when the process exits
normally. Startup, per-call invocation and shutdown therefore use one
long-lived client connection rather than launching a fresh connection for
every tool request. `stop()` closes the client context but does not call
`_loop.stop()`; the event-loop thread was marked daemon, so it does not keep
the process alive after the main program exits.
