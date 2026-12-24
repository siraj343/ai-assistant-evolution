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

`folder=KB_FOLDER` means a caller may choose a folder, but if it does not,
the configured knowledge-base folder is used. `os.listdir(folder)` returns
the filenames in that folder; `sorted(...)` puts them in a predictable
alphabetical order so repeated loads visit the files consistently.

On each loop:

1. `filename.endswith(".txt")` checks the filename's ending. `continue`
   skips the rest of this iteration for non-text files.
2. `os.path.join(folder, filename)` combines the folder and filename into a
   usable path, for example `"knowledge_base/leave_policy.txt"`.
3. `open(path, "r", encoding="utf-8")` opens that file for reading text.
   `with` closes it automatically when its indented block ends, including if
   reading raises an error.
4. `f.read()` returns the complete file contents as one string. The
   dictionary stores that string under `"text"` and the original filename
   under `"source"`. `documents.append(...)` adds this one record to the list.

Illustrative value after reading one file:

```python
documents = [
    {
        "source": "leave_policy.txt",
        "text": "Employees get 12 casual leave days per year."
    }
]
```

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

`for document in documents` visits each dictionary. For the example above,
`document["text"]` is the leave sentence. `get_embedding(...)` sends that
string to the embedding service and returns a list of numbers representing
the text. The assignment adds that list as `document["vector"]`; it modifies
the existing dictionary rather than making a second document record. After
the loop, the returned list contains the original source/text plus vectors.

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

For each pass through the loop, `chunk` (here named `document`) is one record.
The expression `document["vector"]` retrieves its saved vector;
`cosine_similarity(query_vector, document["vector"])` produces one numeric
score. The result dictionary keeps that score with the text and source that
earned it. `float(score)` converts a NumPy numeric value into a regular
Python float suitable for ordinary Python/JSON handling. `len(...)` counts
characters in the source text.

The sort key is a function applied to each result record:

```text
lambda rec: rec["score"]
       ^        ^
       |        └─ select this result dictionary's score
       └─ name for the current dictionary during sorting
```

`reverse=True` orders the largest score first. `results[:top_k]` takes the
first `top_k` entries; if there are fewer than three results, the slice
returns all of them. This is top-k retrieval.

Illustrative records before sorting:

```text
policy.txt score 0.42
medical.txt score 0.81
travel.txt score 0.18
```

After descending sort, `medical.txt` comes first. The scores illustrate the
ordering only; the actual values depend on the embedding model and input.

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
