# Load, Embed, and Rank Documents

## Read Text Files

This experiment reuses the configured client and embedding function from
[Day 11](../Day_11/01_Embeddings_and_Similarity.md). Its directory comes from
the `KB_FOLDER` environment variable.

```python
def load_documents(folder=KB_FOLDER):
    documents = []
    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".txt"):
            continue

        path = os.path.join(folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append({
                "source": filename,
                "text": f.read(),
            })
    return documents
```

`folder` defaults to the knowledge-base directory from configuration.
`os.listdir` gives filenames; `sorted` makes their order repeatable.
`endswith(".txt")` filters out files that are not text documents. For each
remaining file, `os.path.join` builds its path and `open(..., encoding="utf-8")`
reads its text. A dictionary keeps the filename (`source`) beside the text,
and `append` adds it to the `documents` list.

The knowledge base has separate text files for HR, leave,
medical policy, travel expenses, hiring, technical process and an incident
report. `source` later lets a result say which file supplied it.

## Attach an Embedding to Each Document

```python
def add_embeddings(documents):
    for document in documents:
        vector = get_embedding(document["text"])
        document["vector"] = vector
    return documents
```

Each loop iteration reads one document's `text`, sends it to
`get_embedding`, then stores the returned vector under `"vector"` in the same
dictionary. The list is updated in place and returned.

## Search and Sort

```python
def search(query, documents, top_k=3):
    query_vector = get_embedding(query)
    results = []
    for document in documents:
        score = cosine_similarity(query_vector, document["vector"])
        results.append({
            "score": float(score),
            "source": document["source"],
            "text": document["text"],
            "size": len(document["text"])
        })

    results.sort(key=lambda rec: rec["score"], reverse=True)
    return results[:top_k]
```

The question gets its own embedding. For each document the function compares
that vector with the stored document vector. It keeps the numeric score,
filename, text and character count together in a result dictionary.

`sort(key=..., reverse=True)` orders the results from highest score to lowest.
The small `lambda rec: rec["score"]` tells `sort` which value to use for each
record. `float(score)` makes the similarity value a regular Python float.
`results[:top_k]` selects the first three by default; this is called top-k
retrieval.

Dry run with the corpus:

```text
Question -> "How many days ... maternity leave?"
          -> embed question
          -> compare to each document vector
          -> sort descending by score
          -> return up to 3 documents
```

This first search ranks entire files. A useful passage can be buried among
unrelated paragraphs, which motivates Day 13's smaller chunks. The initial
code embeds documents on each run; it does not yet cache those vectors.
