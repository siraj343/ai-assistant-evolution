# Turn Paragraphs into Searchable Chunks

The code reuses the embedding client from
[Day 11](../Day_11/01_Embeddings_and_Similarity.md) and reads `KB_FOLDER` and
`VECTOR_STORE_FILE` from local settings.

## Split a Document

The chunk records keep the same source information used in
[Day 12](../Day_12/01_Document_Retrieval.md), but add a paragraph-sized text
and a chunk number.

```python
def chunk_document(document):
    chunks = []
    chunk_id = 0
    for part in document["text"].split("\n\n"):
        part = part.strip()
        if part:
            chunks.append({
                "source": document["source"],
                "chunk_id": len(chunks),
                "text": part,
            })
            chunk_id += 1
    return chunks
```

The document's text is split wherever two newline characters separate
paragraphs. Each `part` is stripped of whitespace. Empty paragraphs are
skipped by `if part`. A nonempty paragraph becomes one dictionary.

For this input:

```text
" First paragraph. \n\n\n Second paragraph. \n\n "
```

`split("\n\n")` creates pieces, including some pieces made only of whitespace.
`strip()` removes spaces and remaining newline characters at each edge; the
`if part` test skips any piece that becomes `""`. Only the two nonempty
paragraphs are added.

- `source` carries forward the original filename for citations.
- `chunk_id` is the current number of chunks, so IDs start at `0` and increase
  within this document. The historical code also increments a separate
  `chunk_id` variable after appending, but does not use that variable in the
  dictionary; `len(chunks)` supplies the stored ID.
- `text` is the paragraph that will be embedded.

Because `len(chunks)` is measured immediately before each append, the first
stored chunk gets ID `0`, the next gets ID `1`, and so on. The separate
`chunk_id += 1` also changes that variable from `0` to `1`, but the changed
variable is never read; it has no effect on the IDs. This is an historical
redundancy, not something to silently substitute into the walkthrough.

Example input, using two paragraphs from the project's leave-policy file:

```text
Leave Policy - Casual Leave
Every employee at Zorvex Technologies gets 12 days of casual leave per year.
Casual leave must be applied at least one day in advance and cannot be carried forward.

Leave Policy - Earned Leave
Employees earn 1.5 days of earned leave per month, which is 18 days per year.
Up to 30 days of earned leave can be carried forward to the next year.
```

becomes two chunks. Each can be ranked independently, so the sick-leave
question need not retrieve the casual-leave paragraph.

## Create and Embed All Chunks

```python
def create_chunks():
    documents = load_documents()
    chunks = []
    for document in documents:
        chunks.extend(chunk_document(document))
    return chunks

def add_embeddings(chunks):
    for chunk in chunks:
        chunk["vector"] = get_embedding(chunk["text"])
    return chunks
```

`extend` adds every chunk returned for one document to the combined list.
This differs from `append`: `append` would add the returned list as one nested
item; `extend` adds its individual chunk dictionaries. The next loop attaches
one embedding to each chunk's text.

Example of the list shape:

```text
before extend: chunks = []
chunk_document(doc) -> [chunk0, chunk1]
after extend:  chunks = [chunk0, chunk1]
```

Then `chunk["vector"] = get_embedding(chunk["text"])` changes each dictionary
in place. A chunk containing `"Maternity leave is 26 weeks."` gets that text
sent to the embedding model and stores the returned number-list alongside
`source`, `chunk_id` and `text`.

## Rank the Chunks

```python
def search(query, chunks, top_k=3):
    query_vector = get_embedding(query)
    results = []

    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        results.append({
            "score": float(score),
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "size": len(chunk["text"])
        })

    results.sort(key=lambda rec: rec["score"], reverse=True)
    return results[:top_k]
```

The function embeds the question, compares it with each chunk vector, and
keeps each score beside the original source and text. The `lambda` tells
`sort` to look at each result's `"score"`; `reverse=True` puts the highest
score first. The slice returns at most `top_k` passages.

`lambda rec: rec["score"]` is a tiny function: `rec` stands for one result
dictionary, and the expression after the colon returns that record's score.
Python's sort calls it for each record to decide their order. If scores are
`0.91`, `0.37`, and `0.72`, descending order becomes `0.91`, `0.72`, `0.37`.
`results[:top_k]` then returns the first three (or fewer, if fewer exist).

## Save and Reuse the Results

```python
def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=4, ensure_ascii=False)

def load_vector_store():
    with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

if os.path.exists(VECTOR_STORE_FILE):
    chunks = load_vector_store()
else:
    chunks = create_chunks()
    chunks = add_embeddings(chunks)
    save_vector_store(chunks)
```

**JSON** is a text format for lists, dictionaries, strings and numbers.
`json.dump` writes the chunk list to a file; `json.load` reads it back into
Python lists and dictionaries. `indent=4` makes the file easier to inspect;
`ensure_ascii=False` keeps non-English characters readable instead of
escaping them. The numeric vector values can therefore be reused without
asking the embedding model again.

For example, before saving, a chunk is a Python dictionary containing a list
of floating-point vector values. `json.dump(chunks, f, ...)` converts the
whole list into JSON text and writes it to the already-open file `f`.
`json.load(f)` performs the reverse conversion: JSON array -> Python list,
JSON object -> Python dictionary, and JSON number -> Python number. The
`with open(...)` blocks close the file after the read or write finishes.

The condition gives two paths:

```text
store exists     -> read chunks and vectors from JSON
store is missing -> load docs -> split -> embed -> write JSON
```

The saved file is generated data and is ignored by the project. The code
creates it locally when missing. This simple cache checks only whether the
file exists; it does not check whether the source documents or embedding
model have changed.
