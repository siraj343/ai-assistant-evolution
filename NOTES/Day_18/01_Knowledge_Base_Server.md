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

`logging.getLogger(__name__)` creates a logger named after this module.
`logger.info` records search diagnostics; it does not alter the returned
passages.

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
