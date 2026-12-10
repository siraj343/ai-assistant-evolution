"""Theory: reconstructing streamed tool calls.

In streaming mode, a tool call can arrive across multiple chunks. Each chunk
contains a tool-call index, optional ID, function name fragment, and argument
fragment. The code uses the index as a key and appends fragments to the same
call object. Sorting indices restores the original tool-call order.

Example: chunk 1 may contain arguments '{"city":', and chunk 2 may contain
'"Pune"}'. The code joins them to form {"city": "Pune"} before parsing.
"""

# standard library imports
import os
from types import SimpleNamespace

# Third-party imports
from openai import OpenAI
from dotenv import load_dotenv

# Local modules
from tools import TOOLS

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

stream = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[{"role": "user", "content": "What is the weather in Pune ?"}],
    tools=TOOLS,
    stream=True,
)

calls = {}   # index -> tool call being built

for chunk in stream:
    if not chunk.choices:                       # some servers send chunks with no choices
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