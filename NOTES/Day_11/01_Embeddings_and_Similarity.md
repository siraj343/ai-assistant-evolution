# Compare Text by Meaning

## Ask the Embedding Model for Numbers

An **embedding** is a numeric representation of text. The embedding model
returns a vector (a list of numbers); text with related meaning often has
vectors pointing in similar directions.
The examples use **NumPy**, a Python library for working with numeric arrays
and vector calculations.

The experiment loads its local settings and creates the same kind of client
introduced on [Day 01](../Day_01/01_First_Chat_Completion.md):

```python
from openai import OpenAI
import os
import numpy
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
```

`load_dotenv()` makes the configured endpoint available through
`os.getenv(...)`. `client` then sends requests to that endpoint; the secret
values themselves are not part of the notes.

```python
def get_embedding(text):
    response = client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=text,
    )
    return response.data[0].embedding
```

- `text` is the input parameter: the sentence to represent.
- `client.embeddings.create(...)` sends that sentence to the embedding
  endpoint.
- `model` selects the embedding model from the environment; it is separate
  from the chat model.
- `input=text` is the sentence being encoded.
- The returned response has a `data` list. `[0]` selects its first result,
  and `.embedding` gives the vector. `return` sends that vector to whoever
  called `get_embedding`.

For a sentence such as `"Python is a good programming language"`, the function
returns an illustrative vector like `[0.12, -0.04, 0.31, ...]`. The actual
length and values depend on the configured model.

## Measure Vector Direction

```python
def cosine_similarity(A, B):
    dot_product = numpy.dot(A, B)
    norm_A = numpy.linalg.norm(A)
    norm_B = numpy.linalg.norm(B)
    return dot_product / (norm_A * norm_B)
```

`A` and `B` are embedding vectors. `numpy.dot` combines matching positions
to measure alignment. `numpy.linalg.norm` calculates each vector's length.
Dividing the dot product by both lengths normalizes the comparison, producing
a cosine score. The function returns that number.

Here is a small hand-calculated example (not an embedding returned by the
project's model):

```text
A = [1, 0]
B = [0.8, 0.6]
dot(A, B) = (1 * 0.8) + (0 * 0.6) = 0.8
norm(A) = 1
norm(B) = sqrt(0.8^2 + 0.6^2) = 1
cosine_similarity(A, B) = 0.8 / (1 * 1) = 0.8
```

This lets you trace the return expression: `numpy.dot(A, B)` supplies the
numerator, the two norms make the denominator, and division produces the
final score.

The experiment computes embeddings for:

```text
text1 = "Python is reallly good language for AI and data science"
text2 = "Python is a good programming language"
text3 = "I love eating Apples everyday"
```

It compares `text1` with `text2`, then `text1` with `text3`. The expectation
is that the programming-related pair is more similar. The script prints each
score to two decimal places; actual scores must come from the configured
embedding service.

The separate embedding-shape experiment also requests several vectors in one
call and inspects each returned vector:

```python
response = client.embeddings.create(
    model=os.getenv("EMBED_MODEL"),
    input=["I am a good boy", "Python is a good programming language", "He is a good coder"]
)

for i, embedd in enumerate(response.data):
    print(f"embedding {i} length: {len(embedd.embedding)}")
    print(f"Embedding for input {i}: {embedd.embedding[:5]}...")
```

`enumerate` supplies both an index (`i`) and one returned embedding
(`embedd`) on each iteration. `len(...)` shows the vector size;
`[:5]` selects its first five numbers instead of printing a potentially long
vector. The label associates each vector with its input index.

The project has learned to represent and compare text, but it has not yet
searched a document collection. The next lesson adds documents and ranking.
