# Collect Streamed Text and Tool Calls

## Stream Text as It Arrives

A normal completion waits for the full answer. With **streaming**, the server
sends a sequence of smaller updates called chunks. The program can print each
piece while it is still waiting for later pieces.

```python
stream = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[{"role": "user", "content": "Explain what an API is in 100 words."}],
    stream=True,
)

full_response = ""

for chunk in stream:
    if not chunk.choices:
        continue

    piece = chunk.choices[0].delta.content
    if piece:
        print(piece, end="", flush=True)
        full_response += piece
```

- `stream=True` asks for incremental updates rather than one finished
  response.
- `full_response` starts as an empty string and will hold the complete answer.
- `for chunk in stream` waits for and processes each update in order.
- Some chunks have no choices, so the condition skips those before indexing.
- `delta.content` is only the new text in this chunk, not the entire answer.
- `if piece` avoids printing or appending an empty value.
- `end=""` tells `print` not to add a newline after each piece.
  `flush=True` asks Python to send output to the terminal immediately.
- `+=` adds this piece to the end of `full_response`.

If the server sends `"An "`, `"API "`, and `"connects systems."`, the loop
prints each as it arrives and the variable grows like this:

| Iteration | `piece` | `full_response` afterward |
| --- | --- | --- |
| 1 | `"An "` | `"An "` |
| 2 | `"API "` | `"An API "` |
| 3 | `"connects systems."` | `"An API connects systems."` |

The accumulated string is what can later be stored in conversation history.

## Rebuild a Streamed Tool Call

Tool-call names and arguments can also arrive in fragments. The experiment
uses the tool call's index as a key, so fragments from separate calls do not
get mixed together.

This is a separate streaming request from the text example above:

```python
stream = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[{"role": "user", "content": "Tell me the weather of Pokhara and Mumbai"}],
    tools=TOOLS,
    stream=True,
)
```

The request asks for two cities and supplies the tool descriptions. If the
model chooses two calls, the streamed updates carry indexes such as `0` and
`1`; those indexes keep the two partial calls separate.

```python
from types import SimpleNamespace

calls = {}

for chunk in stream:
    if not chunk.choices:
        continue
    delta = chunk.choices[0].delta

    for tc in (delta.tool_calls or []):
        obj = calls.setdefault(
            tc.index,
            SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
        )
        if tc.id:
            obj.id = tc.id
        if tc.function and tc.function.name:
            obj.function.name += tc.function.name
        if tc.function and tc.function.arguments:
            obj.function.arguments += tc.function.arguments

calls_list = []
for key in sorted(calls):
    calls_list.append(calls[key])
```

The expression `chunk.choices[0].delta` follows the same path as a chat
response, but the `delta` contains only this update:

```text
chunk -> choices -> [0] -> delta -> tool_calls -> [one partial call]
```

`SimpleNamespace` is a small Python object that lets the code store named
attributes such as `id` and `function`. `calls` begins as `{}`. For each
partial call, `tc.index` is the dictionary key. `setdefault(key, default)`
returns the existing partial object for that key; if it has not been seen,
it stores and returns a new object with an empty name and argument string.

The default object is initialized with three placeholders:

```text
id = None                    no call ID has arrived yet
function.name = ""           start with no function-name characters
function.arguments = ""      start with no JSON-argument characters
```

The inner `SimpleNamespace` is stored in the outer object's `function`
attribute, so later code can write `obj.function.name`. When `tc.id` arrives,
`obj.id = tc.id` stores it as one complete ID. Names and arguments use `+=`
because they may arrive in several fragments and must be appended to their
existing strings.

The nested guards prevent appending absent fields. For example, early
fragments may contain an ID but no function name yet; later fragments may
contain only more argument characters. `obj.function.name += fragment`
extends the name already collected, and the same operation extends the JSON
argument text.

Example fragments for index `0`:

```text
fragment 1: id="call_1", name="get_city_", arguments="{\"city\":"
fragment 2:             name="weather",  arguments="\"Mumbai\"}"
```

After concatenation:

```text
calls[0].id                     -> "call_1"
calls[0].function.name          -> "get_city_weather"
calls[0].function.arguments     -> "{\"city\":\"Mumbai\"}"
```

The arguments are still a JSON string here. Day 08's dispatcher converts that
string into a Python dictionary before calling the function. Sorting the
indexes restores the model's call order when building `calls_list`. The loop
turns the keys `[0, 1]` into an ordered list `[calls[0], calls[1]]`; it does
not execute either tool.
