# Follow One Request from Start to Finish

## Before Running It

This source imports `openai`, so that package must be installed in the Python
environment. Ollama must be running on this computer and must have the
`qwen3:4b` model available. These needs come directly from the import, address
and model name in the code.

Run the historical program from the project folder:

```text
python simple_ai_assistant.py
```

## What Python Does

```text
1. Import OpenAI from the openai package
2. Create client with Ollama's local address
3. Build a list containing the user message
4. Send the model name and message list to Ollama
5. Receive a response object
6. Read the first choice's message text
7. Print the label and answer
```

The request and response travel in opposite directions:

```text
Request:
Python
  -> model: "qwen3:4b"
  -> messages: [{"role": "user", "content": "Hello LLM!"}]
  -> Ollama

Response:
Python <- response object <- Ollama / qwen3:4b
             |
             +-> choices[0].message.content
                     |
                     +-> print(...)
```

## Track the Important Values

| Variable | First value | What happens to it next |
| --- | --- | --- |
| `client` | Client configured for the local Ollama address | Sends the chat request |
| `response` | Object returned by `.create(...)` | Provides the first answer choice |
| `response.choices[0].message.content` | Model-generated text | Passed to `print` |

`response` is not itself the answer text. It is the container that lets the
program reach the answer. The `.choices[0].message.content` path walks through
that container, one level at a time.

## Example Output

The program always prints the label below, followed by the answer returned by
the model:

```text
LLM Response:
Hello! How can I help?
```

The answer shown is only an example. Ollama may return different wording.

## Try Explaining It Yourself

Using the source in [the code walkthrough](01_First_Chat_Completion.md), try
to explain:

1. Why the request has a list containing a dictionary instead of just the
   string `"Hello LLM!"`.
2. How the program knows which computer and model should handle the request.
3. How the answer travels from the response object to the terminal.

If you can trace `client`, `messages`, `response`, and the final `content`
value without guessing, you understand the complete first request.
