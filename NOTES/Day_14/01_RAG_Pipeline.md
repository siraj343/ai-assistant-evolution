# Load and Search the Knowledge Base

**RAG** means retrieval-augmented generation: first find relevant source text,
then give that text to a language model while it writes an answer. The
retrieval module combines the earlier document-loading, chunking and
embedding work.

## Prepare the Chunks Once

This pipeline reuses paragraph chunks from
[Day 13](../Day_13/01_Chunking_and_JSON_Store.md).

```python
def load_chunks():
    if os.path.exists(VECTOR_STORE_FILE):
        chunks = load_vector_store()
        print(f"Loaded {len(chunks)} chunks from the {VECTOR_STORE_FILE}")
    else:
        chunks = create_chunks()
        chunks = add_embeddings(chunks)
        save_vector_store(chunks)
        print(f"Created and embedded {len(chunks)} chunks and saved to {VECTOR_STORE_FILE}")
    return chunks

chunks = load_chunks()
```

If the generated vector-store path exists, the module reads its chunks and
vectors. Otherwise it loads source documents, splits them, asks the embedding
model for each vector, and saves the result. `len(chunks)` counts the chunk
records for the progress message.

`chunks = load_chunks()` runs when this module is imported. That means
importing `rag` can load files, call the embedding service and write the
vector store. This is how the historical module is initialized; it is not a
lazy, first-search-only setup.

The branch can be traced with the configured path:

```text
os.path.exists(VECTOR_STORE_FILE) == True
    -> load_vector_store() returns saved chunk dictionaries
    -> print the loaded count
    -> return chunks

os.path.exists(VECTOR_STORE_FILE) == False
    -> create_chunks() reads and splits source files
    -> add_embeddings(chunks) adds vectors to those chunk dictionaries
    -> save_vector_store(chunks) writes the generated data
    -> return chunks
```

`len(chunks)` counts the dictionaries in the returned list; it does not count
the number of words or vectors inside one chunk. Because the final assignment
is at module level, importing this module executes the selected branch once
and stores the returned list in the module variable `chunks`.

## Rank the Chunks for a Question

```python
def search(query, top_k=3):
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

`query` is the user's question. It is embedded in the same way as the stored
passages. The loop compares it with each `chunk["vector"]`; the result record
keeps the score beside the source filename, chunk number and text.
`reverse=True` orders the largest similarity first. The slice returns at most
`top_k` results (three by default).

The search values move through the function like this:

```text
query string
  -> get_embedding(query)
  -> query_vector (list of numbers)
  -> compare with each chunk["vector"]
  -> score for that one chunk
  -> result dictionary holding score + source + text
  -> sort all result dictionaries by score, highest first
  -> return results[:top_k]
```

For each chunk, `float(score)` converts a NumPy number into a built-in
Python float. `len(chunk["text"])` stores its character count under `"size"`.
In `key=lambda rec: rec["score"]`, `rec` is temporarily one result
dictionary; the lambda returns its score so `sort` knows what to compare.
`reverse=True` changes the default low-to-high ordering to high-to-low.

The result shape looks like this (illustrative):

```python
{
    "score": 0.83,
    "source": "leave_policy.txt",
    "chunk_id": 3,
    "text": "Maternity leave is 26 weeks of paid leave.",
    "size": 48
}
```

The score ranks similarity; it does not guarantee that the passage answers
the question. The returned `text` is the evidence passed to the generation
step.

For example, if three illustrative chunks score `0.83`, `0.51`, and `0.91`,
the sorted list is `0.91`, `0.83`, `0.51`. With `top_k=2`, the returned
results are the first two records, including each record's own source and
text. Retrieval keeps evidence attached to its citation details so the next
stage can show where an answer came from.
