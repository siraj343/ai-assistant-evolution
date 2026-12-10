"""Theory: streamed chat responses.

Streaming lets the client print a model's answer as it is generated instead of
waiting for the complete response. Each chunk contains a delta, which may hold
a small text fragment. Empty choices are skipped, text fragments are printed
and accumulated, and the accumulated string is kept for conversation history.

Example: chunks might contain "An ", "API ", and "connects systems." The
screen shows the words immediately, while full_response becomes the complete
sentence.
"""

# standard library imports
import os

# Third-party imports
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

stream = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[{"role": "user", "content": "Explain what an API is in 100 words. No need to mention the number of words used."}],
    stream=True,
)

full_response = ""

for chunk in stream:
    if not chunk.choices:                       # some servers send chunks with no choices
        continue

    piece = chunk.choices[0].delta.content
    if piece:
        print(piece, end="", flush=True) #streaming
        full_response += piece


print("\nFull response:")
print(full_response) #I will send this to LLM for history