# AI Assistant 🤖

Building my own AI assistant while learning AI Engineering.

## Tech Stack
- Python
- Ollama
- Qwen3:4b

## Progress
- Day 01: Built my first basic AI assistant using Python and Ollama.

- Day 02: Added environment variables using .env to avoid hardcoding configuration values and implemented a while loop for
continuous conversation with an exit condition.

- Day 03: Added conversation memory by storing user and assistant messages in a list, allowing the AI to use
previous messages as context.

- Day 04: Added a system prompt to define my AI assistant's personality, behavior, and response constraints. Learned the five ingredients of effective prompting: role, audience, task, constraints, and output format. 

- Day 05: Implemented tool calling (function calling), connecting LLM responses to Python functions using tool schemas, function mappings, and tool results.

- Day 06: Added a weather tool that accepts city arguments, learned argument extraction through tool calling, and enabled the assistant to choose between multiple tools.

- Day 07: Improved tool calling with a multi-step execution loop, added a user-city tool, and handled chained tool calls with step limits and error handling.

- Day 08: Refactored the AI agent with centralized tool execution, tool error reporting, debug logging, and reusable utilities.

- Day 09: Learned LLM streaming, collected response chunks into complete conversation history, and explored reconstructing streamed tool calls.

- Day 10: Integrated streaming into the AI agent for live responses and tool calls, and added Ctrl+C interruption handling.

- Day 11: Started learning RAG, generated text embeddings using Ollama, and implemented cosine similarity to compare semantic meaning between text samples.

- Day 12: Built a document search system using embeddings and cosine similarity. Added a knowledge base, ranked relevant documents using top-k retrieval, and explored embedding updates and semantic search limitations.

- Day 13: Implemented document chunking for RAG, added metadata to chunks, generated embeddings, and created a persistent vector store using JSON to avoid unnecessary re-embedding.

- Day 14: Integrated RAG into my AI assistant using a custom knowledge-base search tool. Implemented document retrieval, context-based responses, and source citations using Agentic RAG.

- Day 15: Explored ChromaDB as a vector database, implemented custom embeddings with cosine similarity, and learned persistent storage, collections, upsert operations, and similarity queries.

- Day 16: Implemented persistent chat memory for my AI assistant using JSON-based chat history. Added automatic conversation saving, chat resumption, session management, and commands like `/new`, `/chats`, and `/resume`.

- Day 17: Explored the Model Context Protocol (MCP) with FastMCP. Created weather and utility MCP servers and an asynchronous client that discovers and calls server tools.

- Day 18: Built an MCP server for the company knowledge base. Added RAG-backed knowledge search, source citations, and an MCP client test that discovers and calls the new search tool.

- Day 19: Connected the utility MCP server to the assistant. The assistant discovers MCP tools, combines them with local tools, and routes each tool call to the correct executor.

## Goal
To gradually make my AI assistant more advanced as I learn new concepts.

## Detailed Learning Notes

See [NOTES/](NOTES/) for the day-wise, code-first learning notes and historical
execution walkthroughs for Days 01–19.

## Revision Theory

- **Prompting:** A system prompt defines the assistant's role, behavior,
  constraints, and answer format.
- **Memory:** Conversation history is an ordered list of role/content messages;
  JSON persistence lets a previous chat be resumed.
- **Tool calling:** The model chooses a tool from a schema, Python parses the
  arguments and routes the call to either a local function or an MCP server.
  The result returns to the model as a tool message.
- **Streaming:** The client receives deltas, prints them live, and accumulates
  them for history. Streamed tool calls must be reconstructed by index.
- **Embeddings:** Text is converted to numeric vectors whose positions encode
  semantic meaning.
- **Cosine similarity:** Similar vectors have a higher cosine score, which is
  useful for ranking text by semantic relevance.
- **RAG:** Documents are chunked, embedded, stored, and retrieved by similarity;
  the retrieved passages are supplied to the model as grounded context.
- **Vector databases:** ChromaDB persists embeddings and documents, supports
  upserts, and performs similarity queries.
- **MCP:** FastMCP servers expose Python functions as tools. The assistant's
  MCP client discovers their schemas at startup, invokes remote tools over
  stdio, and returns their results to the model.

### Small Examples

- **Tool calling:** "What is the weather in Pune?" -> choose
  `get_city_weather` -> pass `{"city": "Pune"}` -> use the returned weather.
- **RAG:** "How many maternity leave days?" -> retrieve the leave-policy chunk
  mentioning 26 weeks -> answer only from that retrieved text.
- **Streaming:** "An " + "API " + "connects systems." -> print pieces live and
  save the combined sentence in history.
- **Semantic search:** "Python is a good programming language" is closer to
  "Python is great for AI" than to "I love eating apples."