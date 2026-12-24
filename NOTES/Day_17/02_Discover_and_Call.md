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

`Path(SERVER_FILE)` turns the server filename into a path object the client
transport can use.

`SAMPLE_INPUT.get(tool.name, {})` looks up sample arguments by tool name and
uses an empty dictionary when no sample is configured. `await client.call_tool`
sends the call and waits for its result. `asyncio.run(main())` creates and
runs the event loop for this test.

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
