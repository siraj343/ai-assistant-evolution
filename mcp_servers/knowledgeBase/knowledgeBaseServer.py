"""Theory: an MCP server for agentic RAG.

The search_knowledge_base tool accepts a natural-language query, calls the
local RAG search function, and returns the top relevant passages. Each passage
is prefixed with its source file and chunk ID so the caller can cite evidence.
The MCP server makes the retrieval capability reusable by any compatible MCP
client, while the RAG module remains responsible for embeddings and ranking.

Example: a client asks "What is maternity leave?" and receives passages such
as "[leave_policy.txt #3] Maternity leave is 26 weeks..." with source details.
"""

from fastmcp import FastMCP
from rag import search
import logging

logger = logging.getLogger(__name__)

mcp = FastMCP("Knowledge Base Server")

@mcp.tool()
def search_knowledge_base(query):
    """Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident reports and travel expense policies. Use it for any question about company policies or documents.Returns the most relevant passages with their source."""
    results = search(query, top_k=2)

    logger.info(f"📚 Knowledge base search: {query}")
    for r in results:
        logger.info(f"   {r['score']:.2f} - {r['source']} #{r['chunk_id']}")

    blocks = []
    for r in results:
        sourceFileName = r['source']
        chunkId        = r['chunk_id']
        chunkText      = r['text']

        header = f"[{sourceFileName} #{chunkId}]"
        block  = f"{header}\n{chunkText}"
        blocks.append(block)

    return "\n\n".join(blocks)

mcp.run(show_banner=False)