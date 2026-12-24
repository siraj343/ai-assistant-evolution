# Fix the Tool List, Then Add a Bounded Loop

## Corrected Tool Definitions

The following excerpt shows the two tools changed for this lesson; the
`get_current_time` entry from the previous day remains in the full registry.

```python
def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text

def get_user_city():
    return "Bangalore"
```

The HTTPS URL encrypts the network connection. `raise_for_status()` raises an
exception for an unsuccessful HTTP status rather than treating an error page
as weather text. `get_user_city()` has no input and returns the example city
string `"Bangalore"`.

The model-facing schema now has separate list entries:

```python
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the current weather for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City to get the weather for."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "description": "Returns the city where the user lives. Use this when the user says 'my city', 'my Home', 'where I live' or 'my location' without naming the city.",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]
```

`properties` describes possible inputs. `required: ["city"]` tells the model
that it must supply the city for `get_city_weather`. The no-argument city tool
has no properties.

## Limit How Long the Agent Can Continue

```python
MAX_STEPS = 5

for step in range(MAX_STEPS):
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS,
    )
    msg = response.choices[0].message

    if not msg.tool_calls:
        break

    messages.append(msg)
    for tool_call in msg.tool_calls:
        func_name = tool_call.function.name
        func_args = {}
        try:
            funt_args = json.loads(tool_call.function.arguments or "{}")
            fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
            result = fn(**funt_args)
        except Exception as e:
            result = f"Error while running {func_name}: {e}"

    messages.append({
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": str(result)
    })
else:
    fallback = "Sorry, I couldn't finish this within the step limit."
    messages.append({"role": "assistant", "content": fallback})
    print("Assistant: " + fallback)
    continue
```

- `range(5)` produces `0, 1, 2, 3, 4`, so one user question can trigger at most
  five model rounds.
- In each round, the assistant sends the history and available tool schemas.
- If `msg.tool_calls` is empty, the model has replied with ordinary text and
  `break` exits the loop.
- Otherwise, the assistant records the model's tool-call message, then tries
  to parse and execute each call.
- `msg.tool_calls` is the list of requests in the response message. Each
  `tool_call.function.name` walks from one call, to its `function` object, to
  the requested name. Its `function.arguments` string is passed to
  `json.loads`. For example, `'{"city": "Bangalore"}'` becomes
  `{"city": "Bangalore"}` before Python calls a function.
- `FUNCTION_NAME_TO_FUNCTION_MAP[func_name]` retrieves that Python function.
  The source initializes `func_args = {}` but then assigns the parsed value
  to `funt_args` (a spelling typo). `func_args` is left unused;
  `fn(**funt_args)` unpacks the actual parsed dictionary into named
  arguments, so the weather tool receives `city="Bangalore"`.
- `except Exception as e` turns a parsing or function error into text, so
  later code can return the failure to the model instead of stopping here.
- Python's `for ... else` runs `else` only when the loop finishes without a
  `break`. The fallback explains that the round limit was reached.

### Important indentation bug in this version

The `"role": "tool"` append is aligned after the inner `for tool_call` loop.
That means it uses only the last `tool_call` and `result` from that loop. If
the model requested two tools in one response, only one result is appended.
The next refactor moves the append into the loop by putting it inside
`run_tool`'s caller. Keep the indentation in mind: indentation determines
which calls belong to a loop in Python.

The result append is also not inside the `try` block. `tool_call.id` is taken
from the last request still held in the loop variable, and `result` is the
last function return or error text. That single tool dictionary then goes
into `messages`, where the next model round can read it.

For the `for step in range(5)` loop, the values of `step` are `0`, `1`, `2`,
`3`, and `4`. If the model requests a tool in steps 0 and 1, those iterations
continue. If step 2 returns an ordinary assistant message, `break` skips the
loop's `else`; the code proceeds to save and print that final message.

## Dry Run: “What Is the Weather in My City?”

Illustrative sequence:

```text
Round 1: model requests get_user_city()
          Python returns "Bangalore"
Round 2: model requests get_city_weather(city="Bangalore")
          Python returns weather-service text
Round 3: model reads tool result and replies to the user
```

The exact number of rounds and weather text depend on the model and service.
The fixed city is an example, not a location lookup.
