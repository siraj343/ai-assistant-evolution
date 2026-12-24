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
