# A Shared Tool Dispatcher

## Optional Debug Output

```python
import os

START_SEQUENCE = "\033[90m"
END_SEQUENCE = "\033[0m"

def log(text):
    if os.getenv("DEBUG") == "True":
        print(f"  {START_SEQUENCE}{text}{END_SEQUENCE}")
```

`os.getenv("DEBUG")` reads the setting as text. Only the exact string
`"True"` enables the print. `\033[90m` and `\033[0m` are terminal color
control codes; the first makes text gray and the second resets terminal
formatting. `log` receives any text and prints it only in debug mode.

## Parse, Find and Call

```python
def run_tool(tool_call):
    func_name = tool_call.function.name
    func_args = {}

    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        log(f"🔧 {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)
    except Exception as e:
        result = f"Error while running {func_name} : {e}"

    log(f"   ↳ {result}")
    return str(result)
```

Think of `tool_call` as a request envelope. For example, its nested values
could be:

```text
tool_call.function.name      -> "get_city_weather"
tool_call.function.arguments -> "{\"city\": \"Mumbai\"}"
```

The first value is already a Python string. The second is also a string, but
its characters encode JSON. Before conversion:

```text
"{\"city\": \"Mumbai\"}"
```

After `json.loads(...)`:

```python
{"city": "Mumbai"}
```

Now `func_args` is a Python dictionary. `or "{}"` supplies an empty JSON
object if the model's arguments are empty or missing. `FUNCTION_NAME_TO_FUNCTION_MAP`
uses `"get_city_weather"` to find the Python function. `fn(**func_args)` turns
the dictionary entry into the call `get_city_weather(city="Mumbai")`.
`result` captures the returned weather string.

The `try` covers conversion, lookup and execution. If any of them raises an
exception, `except` makes an error string that can be returned as the tool
result. This is specifically tool error handling; the chat API request itself
is not covered by this block.

`return str(result)` ensures the dispatcher returns text. In the assistant's
outer loop, the result is appended immediately for each tool call:

```python
for tool_call in msg.tool_calls:
    result = run_tool(tool_call)
    messages.append({
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": str(result)
    })
```

Because the append is now indented inside the loop, each call gets a matching
result. That fixes the Day 07 case where only the last call's result was
appended.

The code also moved debug logging into `Utilities/utilities.py` so tools and
the assistant can use the same `log` function. The README described broader
API safety, but this code change concretely centralizes tool dispatch and
logging.
