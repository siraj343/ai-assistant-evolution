# Register and Run a Local Tool

## Describe a Function to the Model

A **tool call** is a structured request from the model asking the application
to run a function. The model does not run Python itself. The application
advertises the function's name and inputs, runs it, then returns its result.

```python
from datetime import datetime

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time in the format YYYY-MM-DD HH:MM:SS.",
            "parameters": {"type": "object", "properties": {}},
        },
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
}
```

- `datetime.now()` reads the computer's current date and time.
- `.strftime(...)` formats it as year-month-day and hour:minute:second. The
  returned value is a string such as `"2026-12-24 23:33:12"`.
- `get_current_time()` returns that string to its caller. It takes no
  parameters, so its schema has an empty `properties` dictionary.
- `TOOLS` is the description sent to the model. The outer `"type"` says this
  is a function tool. The nested `function` dictionary gives the name,
  description and input schema.
- The model returns the function name as text. The map connects that name to
  the actual Python function object. The key and function name must agree.

The assistant sends `tools=TOOLS` with the chat request. It then handles a
tool response this way:

```python
msg = response.choices[0].message

if msg.tool_calls:
    messages.append(msg.model_dump(exclude_none=True))

    for tool_call in msg.tool_calls:
        func_name = tool_call.function.name
        funt_args = json.loads(tool_call.function.arguments or "{}")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**funt_args)

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        })

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages
    )
    msg = response.choices[0].message
```

- `msg` is the first model response's message. `msg.tool_calls` is a list of
  requests; an empty/absent list means the model answered normally.
- `model_dump(exclude_none=True)` turns the SDK message object into a
  dictionary-shaped message the chat history can store.
- Each `tool_call` contains a function name and an `arguments` string. For
  example, the string `"{}"` becomes an empty Python dictionary through
  `json.loads`. JSON is a text format for structured data; Python needs the
  dictionary so it can pass named arguments to a function.
- `FUNCTION_NAME_TO_FUNCTION_MAP[func_name]` looks up the callable. Here the
  name `"get_current_time"` produces the function `get_current_time`.
- The source spells the variable `funt_args`; the spelling is unusual, but
  it works because the same name is used for the assignment and call.
- `fn(**funt_args)` calls the function. `**` unpacks dictionary entries as
  named parameters; an empty dictionary means no arguments are passed.
- The result is converted to text for the `"content"` of a `"tool"` message.
  `tool_call_id` connects this result to the exact request that caused it.
- The second `.create(...)` call sends the tool result back to the model. The
  model can now write a normal user-facing answer.

The exit condition was also corrected from `user_input.lower` to
`user_input.lower()`: calling the method produces lowercase text to compare
against the exit words.

## Follow One Example

For “What time is it?”, the model may request:

```text
name: get_current_time
arguments: "{}"
```

Python turns `"{}"` into `{}`, calls `get_current_time()`, and gets a
formatted timestamp string. That string goes into the tool message; the next
model response turns it into conversational text. The precise timestamp and
answer depend on when the program runs.
