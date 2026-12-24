# Read Settings and Repeat a Request

## Let the Machine Read Its Settings

An **environment variable** is a named setting provided outside the Python
file. A `.env` file is a convenient local text file for those settings.
`load_dotenv()` copies values from that file into the process environment;
`os.getenv("NAME")` reads the value named `NAME`.

```python
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
```

- `from dotenv import load_dotenv` imports the loader from `python-dotenv`.
- `import os` gives access to environment variables through `os.getenv`.
- `load_dotenv()` loads the local `.env` settings before the client is made.
- `os.getenv("BASE_URL")` reads the endpoint setting; its returned string
  becomes the `base_url` argument. `os.getenv("API_KEY")` does the same for
  the key expected by the client library.
- `client` is the configured client object, as in Day 01. The difference is
  that its address and key now come from settings instead of literals in
  source code.

Example local settings (values are illustrative):

```text
BASE_URL=http://127.0.0.1:11434/v1
API_KEY=dummy_key
MODEL=qwen3:4b
```

The same change added `.env` and `.env.*` to `.gitignore`, alongside Python
virtual environments, caches and editor settings. Ignore rules keep those
local files out of version control.

## Repeat the Request

The historical loop was:

```python
while True:
    user_input = input("\nSiraj: ")

    if user_input.lower in ["exit", "quit", "bye", "byeee", "goodboy"]:
        break

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "user",
                "content": "Hello LLM!"
            }
        ]
    )
    print("Assistant: " + response.choices[0].message.content)
    print(response.choices[0].message.role)
```

- `while True` repeats its indented block until a `break` statement exits it.
- `input(...)` displays the prompt and waits for the person to type a line.
  The returned text is stored in `user_input`.
- `user_input.lower` is meant to make the comparison case-insensitive.
  **In this historical code it is missing `()`.** `lower` is a method, and
  `user_input.lower` refers to the method itself; it does not produce the
  lowercase text. Therefore the method object never equals any of those
  strings, and `break` is not reached by typing an exit word.
- `model=os.getenv("MODEL")` now reads the model from the environment.
- The request still sends the fixed text `"Hello LLM!"`, not `user_input`.
  So the typed text is collected but does not affect the model's answer yet.
- The first `print` shows the response's text; the second prints the response
  role such as `"assistant"`.

In the first print, `response.choices[0].message.content` follows the same
response-object path shown in [Day 01](../Day_01/01_First_Chat_Completion.md):
the returned `response`, its `choices` list, item `[0]`, that choice's
`message`, then its text `content`. The final value is a string passed to
`print`; the next print reads the role from the same message.

To dry-run the intention, suppose the user types `HELLO`: `input` returns
`"HELLO"` and the loop stores that string. The request nevertheless sends
`"Hello LLM!"`. If the user types `exit`, the broken comparison still falls
through and sends another request.

The next lesson uses `user_input` as the actual message. The `lower()` fix is
made when tool calling is added.
