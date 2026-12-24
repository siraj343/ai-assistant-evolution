# Let One Model Choose Local or Remote Tools

## Combine the Descriptions

```python
import mcp_client
from tools import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool

mcp_client.start()
atexit.register(mcp_client.stop)

TOOLS = LOCAL_TOOLS + mcp_client.TOOLS
```

The local import is renamed so the code can distinguish the local registry
from the combined list. `mcp_client.start()` connects and discovers remote
tools before the conversation begins. `atexit.register` schedules cleanup
when the process exits. List concatenation creates one list for the model:
local tools first, then discovered MCP tools.

## Route Each Call

```python
def run_tool(tool_call):
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)

    return run_local_tool(tool_call)
```

The model returns a function name. If that name is in the set of names
discovered from MCP, the remote client handles it. Otherwise the local
dispatcher handles it. Both return text, so the outer loop can append the
result using the same `"role": "tool"` message shape.

```text
model tool name
   |
   +-- in mcp_client.NAMES? -- yes --> MCP server
   |                           no  --> local Python function
   |
   +-- result text -> tool message -> model's next response
```

In this integration, current time and user city are remote utility tools;
weather and company knowledge search remain local tools. For example, a
`get_current_time` request travels over MCP stdio, while
`search_knowledge_base` runs through the local `tools.py` dispatcher.

The MCP client module's startup code also handles text content and logs
diagnostics through the shared utility logger. The documentation-only
follow-up expanded those explanations and the Day 19 README progress entry;
it did not change the routing behavior.
