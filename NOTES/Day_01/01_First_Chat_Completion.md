# Send a Message to Ollama

## Set Up the Client

An **API** is a defined way for one program to ask another program to do
something. Here, Python sends a chat request to Ollama, which runs a language
model and sends a response back.

A **client** is the Python object that handles sending those requests. Think
of it like a phone: it needs Ollama's address before it can contact the model.

```python
from openai import OpenAI

client = OpenAI(
    base_url = "http://127.0.0.1:11434/v1",
    api_key ="dummy_key"
)
```

- `from openai import OpenAI` loads the `OpenAI` client class from the
  installed `openai` package. Ollama supports the same chat-request format, so
  this client can be pointed at Ollama instead of OpenAI's hosted service.
- `client = OpenAI(...)` creates the client and saves it in the variable
  `client`. Later, `client` is how this program reaches the chat API.
- `base_url` tells the client where to send requests.
  - `http://` means this connection uses HTTP.
  - `127.0.0.1` means “this computer.”
  - `11434` is the Ollama service's port in this setup.
  - `/v1` selects Ollama's OpenAI-compatible API routes.
- `api_key` supplies the key-shaped setting expected by the client library.
  `"dummy_key"` is the placeholder used by this local example; it is not a
  real secret or a key to reuse with a hosted service.

The request path is:

```text
Python program -> client -> http://127.0.0.1:11434/v1 -> Ollama
```

## Build and Send the Chat Request

The client needs two important pieces of information: the model to run and
the messages to give it. A **message** is a small record with a speaker
(`role`) and text (`content`). The API accepts a list of messages so a chat
can later contain more than one turn.

```python
response = client.chat.completions.create(
    model="qwen3:4b",
    messages = [
        {
            "role":"user",
            "content":"Hello LLM!"
        }
    ]
)
```

Read this from the outside in:

- Read `client.chat.completions.create(...)` one part at a time:
  - `client` is the object configured above with Ollama's address.
  - `.chat` selects the client's chat features.
  - `.completions` selects the feature that asks the model to generate a reply.
  - `.create(...)` sends that request and gives back the response object.
- `model` and `messages` are named inputs to `create(...)`. They tell it which
  model to ask and what conversation to send.
- `model="qwen3:4b"` selects the local model by its Ollama name. Ollama must
  already have this model available.
- `messages` is a Python list. In this first request it contains one
  dictionary:

  ```python
  [
      {"role": "user", "content": "Hello LLM!"}
  ]
  ```

- Inside that dictionary, `"role": "user"` says who is speaking.
  `"content": "Hello LLM!"` is what the user says.
- The request travels from the Python client to Ollama. Ollama passes the
  message to `qwen3:4b` and returns a response object.
- `response =` stores that returned object in the variable `response`, so
  the next lines can read the answer from it.

The value sent as `messages` is not the plain sentence by itself. It is the
sentence wrapped with its role, inside a list:

```text
"Hello LLM!"
      |
      v
{"role": "user", "content": "Hello LLM!"}
      |
      v
[ one message dictionary ]
```

## Find the Answer in the Response

The response is an object supplied by the client library. It contains one or
more possible answers, called **choices**. This program asks for the first
choice and reads its message text.

```python
print("LLM Response:")
print(response.choices[0].message.content)
```

First, the label is printed. Then follow the second expression one step at a
time. Here is a simplified, illustrative view of the kind of data it may
represent; SDK responses are objects with attributes, not necessarily this
literal Python dictionary:

```text
response
└── choices
    └── [0]
        └── message
            ├── role: "assistant"
            └── content: "Hello! How can I help?"
```

| Part | Meaning | Value after reading this part |
| --- | --- | --- |
| `response` | The complete object returned by the chat request | The response object |
| `.choices` | Its collection of possible completions | A list of choices |
| `[0]` | The first item in that list; Python indexes lists starting at zero | The first choice object |
| `.message` | The message in that choice | An assistant message object |
| `.content` | The text inside that message | `"Hello! How can I help?"` in this example |

So the value flows like this:

```text
response
  -> response.choices
  -> response.choices[0]
  -> response.choices[0].message
  -> response.choices[0].message.content
  -> print the text
```

`print(...)` displays the value it receives. The model's exact wording can
change from run to run; the example text above is illustrative.
