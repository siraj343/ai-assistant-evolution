# AI Engineering Learning Notes

This is the roadmap for a project-specific textbook reconstructed from the
repository's Git history. Each day links to its own folder and keeps that
day's explanation and historical code together.

## Learning Roadmap

| Day | Topics from the project history | Notes |
| --- | --- | --- |
| Day 01 | First local Ollama chat completion; OpenAI-compatible client | [Day 01](Day_01/) |
| Day 02 | Environment configuration, interactive loop, exit condition | [Day 02 - planned](Day_02/) |
| Day 03 | In-memory conversation history | [Day 03 - planned](Day_03/) |
| Day 04 | System prompts and assistant behavior | [Day 04 - planned](Day_04/) |
| Day 05 | Function/tool schemas, Python dispatch, tool results | [Day 05 - planned](Day_05/) |
| Day 06 | Weather tool, JSON arguments, multiple available tools | [Day 06 - planned](Day_06/) |
| Day 07 | Chained tool calls, user-city tool, step limits, error handling | [Day 07 - planned](Day_07/) |
| Day 08 | Tool dispatcher refactor, reusable debug logging | [Day 08 - planned](Day_08/) |
| Day 09 | Streaming response chunks and streamed tool-call reconstruction | [Day 09 - planned](Day_09/) |
| Day 10 | Streaming in the agent, interruption handling, archived experiments | [Day 10 - planned](Day_10/) |
| Day 11 | Text embeddings and cosine similarity | [Day 11 - planned](Day_11/) |
| Day 12 | Knowledge-base files, document embeddings, top-k retrieval | [Day 12 - planned](Day_12/) |
| Day 13 | Paragraph chunking, chunk metadata, JSON vector-store cache | [Day 13 - planned](Day_13/) |
| Day 14 | RAG module, knowledge search tool, grounded answers and citations | [Day 14 - planned](Day_14/) |
| Day 15 | ChromaDB persistence, collections, upsert and similarity query | [Day 15 - planned](Day_15/) |
| Day 16 | JSON chat persistence, resume and session commands | [Day 16 - planned](Day_16/) |
| Day 17 | FastMCP weather/utility servers and async client experiment | [Day 17 - planned](Day_17/) |
| Day 18 | RAG-backed knowledge-base MCP server | [Day 18 - planned](Day_18/) |
| Day 19 | MCP tool discovery, local/remote routing, connection lifecycle | [Day 19 - planned](Day_19/) |

## Progress and Reading Order

Day 01 is the initial quality-check lesson and is the only day folder created
so far. The remaining day links reserve the intended locations; their folders
and notes will be created only after approval. Cross-day revision material or
commits whose day cannot be established will be labeled as such rather than
forced into a day.

Read the notes in numeric order. Within a day, start with its `README.md`, then
follow its linked concept/code and execution/revision files. Historical source
must be read at the commit that introduced it; current source is only a
supporting reference. Outputs involving a model, embeddings or an external
service are examples unless explicitly identified as tested results.
