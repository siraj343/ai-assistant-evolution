# Expose RAG Search as an MCP Tool

## The Server-Side Tool

```python
from fastmcp import FastMCP
from rag import search
import logging

logger = logging.getLogger(__name__)
mcp = FastMCP("Knowledge Base Server")

@mcp.tool()
def search_knowledge_base(query):
    results = search(query, top_k=2)

    logger.info(f"Knowledge base search: {query}")
    blocks = []
    for r in results:
        source_file_name = r["source"]
        chunk_id = r["chunk_id"]
        chunk_text = r["text"]
        header = f"[{source_file_name} #{chunk_id}]"
        blocks.append(f"{header}\n{chunk_text}")

    return "\n\n".join(blocks)

mcp.run(show_banner=False)
```

`from rag import search` imports the search function from this server's local
RAG module. The `query` string arrives as an MCP tool argument. The server
asks for two results, then each result dictionary supplies a filename,
chunk number and text. The function formats and joins them into one text
result for the MCP client.

`logging.getLogger(__name__)` obtains a logger whose name is this Python
module's name. `logger.info(...)` writes a diagnostic message at the info
level; the query text appears in the log, but the log does not become part
of the function's return value. The decorated function's `query` parameter
is filled from the client's named MCP argument.

For one illustrative `results` item:

```python
{
    "source": "leave_policy.txt",
    "chunk_id": 3,
    "text": "Maternity leave is 26 weeks of paid leave."
}
```

The loop reads each key separately into `source_file_name`, `chunk_id`, and
`chunk_text`. `header` becomes `"[leave_policy.txt #3]"`; the f-string
converts the integer chunk number to display text. The `\n` adds a line break
before the passage. `blocks.append(...)` stores that one block. Finally,
`"\n\n".join(blocks)` returns one string with a blank line between passages.
That string is the value FastMCP sends to the client as the tool result.

## Retrieval Inside the Server

The server's `rag.py` is a separate copy of the project's retrieval module.
Its main search flow is:

```python
chunks = load_chunks()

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

This follows Day 14: embed the query, compare it with each stored chunk,
retain source metadata, rank by score, return the top results. The server
version logs cache creation/loading instead of printing those status messages.
Because it is a copy, future edits to the root RAG module do not automatically
change this MCP server's copy.

The data path for one search is:

```text
query text
  -> get_embedding(query) -> query_vector
  -> compare with each chunk["vector"] -> score
  -> result dict (score, source, chunk_id, text, size)
  -> sort by result["score"], descending
  -> results[:2] in search_knowledge_base
```

`chunks = load_chunks()` runs when this copied module is imported, so the
server has its searchable records before a tool request arrives. During
`search`, `chunk` is one stored dictionary; `chunk["vector"]` is compared to
the query vector and the source/text fields are copied into a result record.
The MCP-facing function requests `top_k=2`, so even though this copied
`search` defaults to three, this call returns at most two records.

## Query Path

```text
async test client
   -> calls search_knowledge_base(query="company leave policy")
   -> MCP server runs the decorated Python function
   -> local RAG module ranks chunks
   -> server returns "[leave_policy.txt #...] passage text"
   -> client joins text result items and prints them
```

The client test switches from the weather server to
`mcp_servers/knowledgeBase/knowledgeBaseServer.py` and sends a query
dictionary. Source labels travel with the text, allowing the eventual answer
to cite the originating file and chunk.

In this chain, the server does not send its Python result dictionary directly.
It turns each result into source-labelled text, returns one joined string,
and the client helper extracts text content from the MCP result object. The
assistant can then append that text as the tool result associated with the
call ID, and the model receives it on the next conversation request.
