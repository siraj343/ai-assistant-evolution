# Stream, Rebuild, Execute, Continue

## Stream One Model Round

The integrated helper returns two values: all text received and complete
tool-call objects reconstructed from deltas.

```python
def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True,
    )

    full_response = ""
    calls = {}
    label_printed = False

    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta

            if delta.content:
                if not label_printed:
                    print("Assistant: ", end="", flush=True)
                    label_printed = True
                print(delta.content, end="", flush=True)
                full_response += delta.content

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
    except KeyboardInterrupt:
        print("\n {Stopped By You}")
        calls = {}

    if label_printed:
        print()

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])
    return full_response, calls_list
```

- `history` is the conversation sent to the model. `tools=TOOLS` gives it
  the available functions.
- `full_response`, `calls` and `label_printed` are state accumulated during
  this one stream.
- `label_printed` begins as `False`. On the first nonempty text delta, the
  inner `if not label_printed` prints `"Assistant: "` and switches the flag
  to `True`. Later text fragments skip the label, so it is not repeated.
- `delta.content` is a new piece of answer text. `print(..., end="", flush=True)`
  puts that piece on the same terminal line immediately; `full_response +=`
  keeps a copy so the completed answer can be added to history.
- The tool path uses the Day 09 index-based reconstruction. It accumulates
  IDs, names and JSON argument fragments.
- `KeyboardInterrupt` is Python's Ctrl+C interruption exception. This handler
  prints a marker and discards partial tool calls.
- The final `return` gives the caller a pair:
  `(full_response, calls_list)`.

The handler only surrounds iteration over the stream. If interrupted, any
partial text already received remains in `full_response`; only the calls are
cleared. The caller may still append that partial text to history. This is the
actual behavior of this version, not a complete cancellation design.

The tool fragment's nested path is `tc.function.arguments`: `tc` is one
partial tool call; `.function` contains its function fields; `.arguments` is
the fragment of JSON text. The guards (`if tc.function` and then
`if tc.function.arguments`) check that each nested value exists before
concatenating it. When the fragment `"\"Mumbai\"}"` arrives after
`"{\"city\":"`, the stored text becomes `"{\"city\":\"Mumbai\"}"`.

One response may contain ordinary text, tool-call fragments, or both. The
function appends text only when it receives `delta.content`, and independently
updates `calls` for each item in `delta.tool_calls`.

## Convert Calls to the Assistant Message Shape

```python
def build_tool_calls_payload(tool_calls):
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
            },
        }
        payload.append(tool_call_dict)
    return payload
```

The stream returns `SimpleNamespace` objects for easy accumulation. The API
conversation history needs dictionaries, so this function copies each
completed ID, function name and arguments into the expected nested shape.
`payload` starts empty and grows once per call.

For a reconstructed call, the object-to-dictionary conversion is:

```text
tool_call.id                 -> payload item "id"
tool_call.function.name      -> payload item "function" -> "name"
tool_call.function.arguments -> payload item "function" -> "arguments"
```

The outer `"type": "function"` tells the chat API how to interpret the
payload. `payload.append(...)` adds exactly one assistant-side call record per
reconstructed call; the returned list is stored in the assistant history
message next to `full_response`.

## Run Tools Until There Is a Final Answer

```python
for step in range(MAX_STEPS):
    full_response, tool_calls = stream_chat(messages)

    if not tool_calls:
        break

    messages.append({
        "role": "assistant",
        "content": full_response,
        "tool_calls": build_tool_calls_payload(tool_calls)
    })

    for tool_call in tool_calls:
        result = run_tool(tool_call)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        })

else:
    fallback = "Sorry, I could not finish this within the step limit."
    messages.append({"role": "assistant", "content": fallback})
    print("Assistant: " + fallback)
    continue

messages.append({"role": "assistant", "content": full_response})
```

`MAX_STEPS` is set to `5` for one user question, so `range(MAX_STEPS)` gives
step values `0` through `4`. Each iteration asks the model for the next
streamed response. For step `0`, `stream_chat` returns
`(full_response, tool_calls)`. If there are calls, the assistant adds the
request to `messages`, then the inner loop runs once per call:

```text
tool call -> run_tool -> result string -> matching role=tool message
```

Inside the inner loop, `tool_call.id` copies the ID from the request and
`str(result)` makes the tool return value text before it is placed in the
message's `"content"`. After all results are appended, the next outer
iteration sends that expanded history to the model. If there are no calls,
`break` means the returned text is final and the code appends it as an
assistant message. If every allowed step has tool calls and no `break`, the
`for ... else` branch appends/prints the fallback and `continue` returns to
the user's input loop.

Illustrative one-tool trace:

```text
stream_chat(messages)
  -> full_response = ""
  -> tool_calls = [call(id="call_1", name="get_city_weather",
                        arguments='{"city":"Pune"}')]
  -> append assistant message containing that call
  -> run_tool(call) returns "Pune: 28 C"
  -> append tool message with tool_call_id="call_1"
  -> next model round reads both messages
  -> stream_chat returns ("It is 28 C in Pune.", [])
  -> no calls, so break; append final assistant text
```

The values above are illustrative. They show why a tool request is first
appended as an assistant message and why the result uses the same call ID:
the next model request needs to see which tool request the result answers.

The streaming experiments were removed from the project root after
integration and preserved under `code_snippets/` for study. That is a move of
learning examples, not a removal of streaming from the assistant.
