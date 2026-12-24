# Add a System Message

A **system message** is an instruction to the model about how to behave. It
differs from a user message: the user asks a question, while the system message
sets guidance for answering.

```python
messages = []

messages.append(
    {
        "role": "system",
        "content": "Act like a very humble agent and respond always under 20 words."
    }
)
```

- `messages` is the conversation list from Day 03.
- `append` puts the instruction at the start of that list, before any user
  turn.
- `"role": "system"` labels the message as assistant guidance.
- The `content` string contains two requests: use a humble tone and keep the
  response under 20 words.

When a user message is later appended, the request's list is ordered like this:

```python
[
    {"role": "system", "content": "Act like a very humble agent ..."},
    {"role": "user", "content": "Explain photosynthesis"}
]
```

The model receives both entries. The instruction can shape the response, but
it is not a Python word-count check; the program does not count or reject a
long answer.

The README described prompting as role, audience, task, constraints and output
format. For this particular prompt, humility is the role/tone and “under 20
words” is the constraint.
