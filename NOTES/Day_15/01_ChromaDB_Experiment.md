# Save and Search Vectors with ChromaDB

This experiment uses the embedding request from
[Day 11](../Day_11/01_Embeddings_and_Similarity.md) and imports `chromadb` to
store and search the vectors.

```python
EMBED_MODEL = os.getenv("EMBED_MODEL")

def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    return response.data[0].embedding
```

The function sends the passage or query text to the configured embedding
model and returns the first vector. Both stored passages and the query must
use the same embedding model so their vectors can be compared.

## Prepare the Example Data

```python
chunks = {
    "c0": "Leave Policy - Maternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
    "c1": "Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
    "c2": "Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbursed within 7 working days.",
    "c3": "Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM.",
}

ids = list(chunks.keys())
documents = list(chunks.values())

embeddings = []
for text in documents:
    embedding = get_embedding(text)
    embeddings.append(embedding)
```

Here `chunks` is a dictionary mapping stable IDs to example text. `keys()`
produces the IDs; `values()` produces the corresponding passages. The loop
sends each passage to the embedding model and appends its numeric vector.
Because dictionary insertion order is preserved in the Python version used
for this project, the IDs, documents and embeddings are built in matching
order.

The parallel-list relationship is important. With the four entries above,
the first loop iteration uses ID `"c0"` and its maternity text; its returned
vector is appended at embedding index `0`. The next text, medical coverage,
produces the vector at index `1`, and so on:

| Position | `ids` | `documents` | `embeddings` |
| --- | --- | --- | --- |
| 0 | `"c0"` | maternity-leave passage | vector for that passage |
| 1 | `"c1"` | maternity-cover passage | vector for that passage |

Each position must continue to describe the same record. If the lists were
reordered independently, Chroma could store one passage with another
passage's ID or vector.

## Open a Persistent Collection and Upsert

```python
chroma = chromadb.PersistentClient(path="./chromadbStorage")

zorvex_collection = chroma.get_or_create_collection(
    name="zorvex_technology",
    configuration={"hnsw": {"space": "cosine"}}
)

zorvex_collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
)
```

`PersistentClient` stores its database under the given local folder. A
**collection** is a named group of records that can be searched together.
`get_or_create_collection` reuses it if present or creates it otherwise.
HNSW is the approximate-neighbor index Chroma uses to find nearby vectors;
the `space` setting makes it compare them using cosine similarity.

`upsert` receives parallel lists: one ID, passage and embedding at each
position. It inserts a new ID or updates an existing one. The local folder is
generated database data and was added to `.gitignore`.

`PersistentClient(path=...)` opens or creates Chroma's on-disk database
directory. A collection is the named group inside that database. The
configuration sets HNSW's distance space to `"cosine"`; in this experiment,
nearby vectors are ranked by cosine distance/similarity behavior rather than
by the default distance space.

When `upsert` runs, the three values at position `0` are stored together as
record `"c0"`; values at position `1` become record `"c1"`. If `"c0"` already
exists, `upsert` replaces its stored record instead of creating a duplicate.

## Search by Query Vector

```python
query = "When is the production deployment allowed ? "
query_embdding = get_embedding(query)

results = zorvex_collection.query(
    query_embeddings=[query_embdding],
    n_results=1
)

print(results["documents"][0])
```

The query is embedded using the same embedding model as the stored passages.
The API expects a list of query vectors, hence `[query_embdding]`.
`n_results=1` requests one nearest passage. `results["documents"]` is grouped
by query; `[0]` selects results for the first query. Since one result was
requested, the printed value is a list containing the best-matching passage.

The nested result can be pictured like this (illustrative passage text):

```python
results = {
    "documents": [
        ["Production deployments are allowed on Tuesdays and Thursdays ..."]
    ]
}
```

The outer list is one result group for each submitted query vector. The inner
list contains the nearest document strings for that query. Thus
`results["documents"]` produces the outer list, `[0]` picks the group for the
single query, and `print(...)` displays that inner list. If multiple query
vectors were submitted, `[0]` would still mean the results for the first
query only.

`get_embedding(query)` must create a vector with the same dimensions and
model space as the stored passage vectors. Chroma compares that query vector
to the indexed vectors and returns up to `n_results` matching documents.

The historical variable is spelled `query_embdding` (with a missing `e`).
Python allows that spelling because it is used consistently in the assignment
and request; it is a typo in the name, not a runtime error.

The experiment's expected top passage mentions the deployment days. This is
an illustrative result; an actual query needs ChromaDB and the configured
embedding service.

This example supplies no metadata fields and no metadata filter to `query`;
it demonstrates vector similarity search. Its local storage folder is
`chromadbStorage/`, which the project ignores.
