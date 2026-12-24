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

`from tools import TOOLS as LOCAL_TOOLS` binds the local function schemas to
the clear name `LOCAL_TOOLS`. The second import binds the local dispatcher
function to `run_local_tool`; these aliases avoid confusing it with this
file's router, also named `run_tool`.

`mcp_client.start()` must happen before `TOOLS` is combined: `start()` fills
`mcp_client.TOOLS` and `mcp_client.NAMES` by querying the server. At that
point, list concatenation makes a new list:

```text
TOOLS = [local schema 1, local schema 2, ...]
      + [remote schema 1, remote schema 2, ...]
```

The model receives the combined schemas and may select either kind. The
combined list contains descriptions only; it does not merge the local and
remote Python execution code.

`atexit.register(mcp_client.stop)` stores the cleanup function for normal
process shutdown. It does not call `stop()` immediately. When Python exits,
the registered function closes the MCP connection as explained in
[the client lifecycle](./01_MCP_Client.md).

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

`tool_call.function.name` reads the name from the model's nested call object:
`tool_call` is the full request, `.function` is its function information,
and `.name` is the string key. `mcp_client.NAMES` is a set such as
`{"get_current_time", "get_user_city"}`. The `in` condition asks whether
the requested name is one of those discovered remote names.

If it is present, `mcp_client.run_tool(tool_call)` decodes the arguments,
sends the call over the open MCP connection, and returns result text. If it
is absent, `run_local_tool(tool_call)` looks it up in the local dispatcher.
The router returns the selected function's text directly; it does not wrap
the result or create the chat message itself.

```text
model tool name
   |
   +-- in mcp_client.NAMES? -- yes --> MCP server
   |                           no  --> local Python function
   |
   +-- result text -> tool message -> model's next response
```

For a remote example, the model may request
`get_current_time` with argument text `"{}"`. The router sees that the name
is in the remote-name set, and the MCP client turns the argument text into
`{}`, calls the server, extracts the returned text, and returns it. The
assistant's caller then creates a message with `"role": "tool"`,
`"tool_call_id"` matching the request, and `"content"` containing that text.
For local `search_knowledge_base`, membership is false, so the local
dispatcher performs retrieval and returns its source-labelled passages.
After either tool message is appended, the next model request sees the same
message shape.

In this integration, current time and user city are remote utility tools;
weather and company knowledge search remain local tools. For example, a
`get_current_time` request travels over MCP stdio, while
`search_knowledge_base` runs through the local `tools.py` dispatcher.

The same return contract is why the outer loop does not need separate
message-building logic for local and remote tools: both branches return
text, and the caller attaches that text to the matching request ID.
