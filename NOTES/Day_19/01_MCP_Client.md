# Keep an MCP Connection Ready for Tool Calls

This module uses `asyncio` for asynchronous tasks, `threading` for a
background event-loop thread, `sys` to select the current Python executable,
and FastMCP's `Client` and `StdioTransport` for its MCP connection.

## Bridge Synchronous Assistant Code to Async MCP

The main assistant calls its tool dispatcher like an ordinary Python
function. FastMCP's client operations are asynchronous, so the MCP client
keeps an asyncio event loop running in a helper thread. The synchronous
assistant submits each coroutine to that loop and waits for its result.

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

- `_loop` will hold the running event loop; `_client` will hold the open
  connection.
- `run_coroutine_threadsafe` schedules asynchronous work on `_loop` from the
  assistant's ordinary thread. `.result()` waits and returns the coroutine's
  value.
- `sys.executable` is the current Python executable, so the server starts
  under the same interpreter.
- `StdioTransport` launches the server program and communicates through its
  standard input/output streams (the process's input and output channels).
  `keep_alive=False` means this transport does not keep the server process
  alive after its client connection is closed.
- `Client(transport)` creates the MCP client. `await client.__aenter__()`
  opens the async context and leaves the connection open for later calls.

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

As in the local dispatcher, the model's argument text is converted from JSON
to a Python dictionary. `_client.call_tool` sends the named call to the remote
server; `_run` waits for it. `_result_to_text` joins text items in the
protocol result. The result can flag an error with `is_error`; exceptions
during conversion or invocation also become text for the outer assistant.
`_result_to_text` uses the same content-item extraction idea as the
[Day 17 client](../Day_17/02_Discover_and_Call.md).

The `stop()` function closes the async client context at shutdown. The
assistant registers it with `atexit`, so the server connection is closed when
Python exits. Startup and shutdown are part of the connection lifecycle, not
individual tool calls.
