# Keep Conversation History in a List

## The Message List

The key change is to create `messages` before the conversation loop and add
each side of every turn:

```python
messages = []

while True:
    user_input = input("\nSiraj: ")

    if user_input.lower in ["exit", "quit", "bye", "byeee", "goodboy"]:
        break

    messages.append({
        "role": "user",
        "content": user_input
    })

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages
    )

    messages.append({
        "role": "assistant",
        "content": response.choices[0].message.content
    })
```

- `messages = []` creates an empty list once. Because it is outside the
  `while`, the list survives from one iteration of the loop to the next.
- This historical checkpoint still has `user_input.lower` without `()`.
  It therefore still has Day 02's exit bug; the actual `lower()` fix arrives
  with Day 05 tool calling.
- `messages.append(...)` adds one dictionary to the end of the list.
- For a user message, `content` is the value typed. The assistant request gets
  the entire list, not only the newest message.
- After the response arrives, its content is appended with role `"assistant"`.
  The next request therefore contains both the user's turn and the answer.

`response.choices[0].message.content` gets the generated text through the
same nested response path introduced in
[Day 01](../Day_01/01_First_Chat_Completion.md). That string becomes the
value stored under `"content"` in the new assistant-message dictionary;
`append` then places that dictionary at the end of `messages`.

`append` changes the existing list. For example:

```text
Before turn 1: []
After user:    [{"role": "user", "content": "My name is Sam"}]
After answer:  [{"role": "user", "content": "My name is Sam"},
                {"role": "assistant", "content": "Nice to meet you, Sam."}]
```

The second request sends those two messages plus the new user message. This is
how the model can answer “What is my name?” using earlier context. The list is
only in memory: closing the program discards it. Persistent memory arrives on
Day 16.

The README was also updated to describe this behavior. That documentation
change did not alter the Python flow.
