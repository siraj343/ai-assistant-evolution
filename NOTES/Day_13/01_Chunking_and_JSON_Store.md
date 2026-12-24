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

- `source` carries forward the original filename for citations.
- `chunk_id` is the current number of chunks, so IDs start at `0` and increase
  within this document. The historical code also increments a separate
  `chunk_id` variable after appending, but does not use that variable in the
  dictionary; `len(chunks)` supplies the stored ID.
- `text` is the paragraph that will be embedded.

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

The condition gives two paths:

```text
store exists     -> read chunks and vectors from JSON
store is missing -> load docs -> split -> embed -> write JSON
```

The saved file is generated data and is ignored by the project. The code
creates it locally when missing. This simple cache checks only whether the
file exists; it does not check whether the source documents or embedding
model have changed.
