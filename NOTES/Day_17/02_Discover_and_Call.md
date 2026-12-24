# Discover Tools with an Async Client

**Asynchronous execution** lets Python wait for network or process work
without blocking the event loop's other tasks. An `async def` function can
pause at `await` while waiting for an operation to finish. This test uses
that pattern because starting a server and communicating with it take time.

The test selects a server script and the sample arguments before running:

```python
SERVER_FILE = "mcp_servers/weatherServer.py"
SAMPLE_INPUT = {"get_city_weather": {"city": "Mumbai"}}
```

`SERVER_FILE` is the program the client will connect to. `SAMPLE_INPUT` maps
the exposed tool name to the dictionary of arguments used for the sample call.

```python
async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tool(s)")

        for tool in tools:
            print("Tool:", tool.name)
            print("Description:", tool.description)
            print("Inputs:", tool.input_schema)

            result = await client.call_tool(
                tool.name,
                SAMPLE_INPUT.get(tool.name, {})
            )
            print("Result:", result_to_text(result))

asyncio.run(main())
```

`async def` defines a coroutine function; calling it creates work that an
asyncio event loop can run. `async with` opens a client connection and closes
it when the indented block finishes. `await client.list_tools()` pauses until
the server returns its tool descriptions. Each `tool` includes its name,
description and input schema.

`Path(SERVER_FILE)` turns the string filename into a `Path` object, which
represents a filesystem path and is accepted by this client's local-server
transport. The `Client(...)` context starts/opens the connection; leaving the
`async with` block closes it, even if the body exits early.

An event loop is the part of `asyncio` that schedules coroutine work. When
`await` reaches a network/process operation, this coroutine pauses instead
of blocking the thread; the loop can run other ready work and resume `main`
when the operation completes. This small script has one main coroutine, but
the same pause/resume behavior is what makes the async API useful.

The execution order is:

```text
asyncio.run(main())
  -> create event loop and run main()
  -> enter Client context (start connection)
  -> await list_tools() (wait for tool descriptions)
  -> inspect each tool and await call_tool(...)
  -> leave context (close connection)
  -> finish and close event loop
```

`SAMPLE_INPUT.get(tool.name, {})` looks up sample arguments by tool name and
uses an empty dictionary when no sample is configured. `await client.call_tool`
sends the call and waits for its result. `asyncio.run(main())` creates and
runs the event loop for this test.

If `tool.name` is `"get_city_weather"`, `.get(...)` returns
`{"city": "Mumbai"}`. For a tool not present in `SAMPLE_INPUT`, it returns
`{}`, which is suitable for a no-argument tool. `call_tool` receives two
separate values: the tool-name string and its input dictionary. The awaited
result is stored in `result`, then passed to `result_to_text` before printing.

The helper extracts only text content:

```python
def result_to_text(result):
    parts = []
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
    return "\n".join(parts).strip()
```

MCP results can contain multiple content items. The loop keeps the text items,
joins them with newlines, and trims surrounding whitespace. For the test
input `{"get_city_weather": {"city": "Mumbai"}}`, the client lists the
weather tool and then calls it. The returned weather depends on the external
service.

For an illustrative result with two content items:

```text
result.content = [
  {type: "text", text: "Mumbai: 30 C"},
  {type: "image", ...}
]
```

The first item passes `item.type == "text"`, so `"Mumbai: 30 C"` is appended
to `parts`. The image item fails the condition and is skipped. `"\n".join`
turns the text list into one string, and `.strip()` removes whitespace at
its two ends. If there are no text items, `parts` stays empty and the helper
returns an empty string.
