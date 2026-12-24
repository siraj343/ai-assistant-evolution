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
- The text path prints the `"Assistant: "` label only once. Each delta is
  printed and appended to `full_response`.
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

## Convert Calls to the Assistant Message Shape

```python
def build_tool_calls_payload(tool_calls):
    payload = []
    for tool_call in tool_calls:
        payload.append({
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
            },
        })
    return payload
```

The stream returns `SimpleNamespace` objects for easy accumulation. The API
conversation history needs dictionaries, so this function copies each
completed ID, function name and arguments into the expected nested shape.
`payload` starts empty and grows once per call.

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

Each iteration asks the model for the next streamed response. If there are
tool calls, the assistant request and every tool result are appended to
history, then the next iteration asks the model to continue. If there are no
tool calls, the text is final and the loop breaks. If all allowed iterations
are used without a break, Python runs the loop's `else` and the user sees the
fallback.

The streaming experiments were removed from the project root after
integration and preserved under `code_snippets/` for study. That is a move of
learning examples, not a removal of streaming from the assistant.
