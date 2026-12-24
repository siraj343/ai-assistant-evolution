# AI Engineering Learning Notes

This is the roadmap for a project-specific textbook reconstructed from the
repository's Git history. Each day links to its own folder and keeps that
day's explanation and historical code together.

## Learning Roadmap

| Day | Topics from the project history | Notes |
| --- | --- | --- |
| Day 01 | First local Ollama chat completion; OpenAI-compatible client | [Day 01](Day_01/) |
| Day 02 | Environment configuration, interactive loop, exit condition | [Day 02](Day_02/) |
| Day 03 | In-memory conversation history | [Day 03](Day_03/) |
| Day 04 | System prompts and assistant behavior | [Day 04](Day_04/) |
| Day 05 | Function/tool schemas, Python dispatch, tool results | [Day 05](Day_05/) |
| Day 06 | Weather tool, JSON arguments, multiple available tools | [Day 06](Day_06/) |
| Day 07 | Chained tool calls, user-city tool, step limits, error handling | [Day 07](Day_07/) |
| Day 08 | Tool dispatcher refactor, reusable debug logging | [Day 08](Day_08/) |
| Day 09 | Streaming response chunks and streamed tool-call reconstruction | [Day 09](Day_09/) |
| Day 10 | Streaming in the agent, interruption handling, archived experiments | [Day 10](Day_10/) |
| Day 11 | Text embeddings and cosine similarity | [Day 11](Day_11/) |
| Day 12 | Knowledge-base files, document embeddings, top-k retrieval | [Day 12](Day_12/) |
| Day 13 | Paragraph chunking, chunk metadata, JSON vector-store cache | [Day 13](Day_13/) |
| Day 14 | RAG module, knowledge search tool, grounded answers and citations | [Day 14](Day_14/) |
| Day 15 | ChromaDB persistence, collections, upsert and similarity query | [Day 15](Day_15/) |
| Day 16 | JSON chat persistence, resume and session commands | [Day 16](Day_16/) |
| Day 17 | FastMCP weather/utility servers and async client experiment | [Day 17](Day_17/) |
| Day 18 | RAG-backed knowledge-base MCP server | [Day 18](Day_18/) |
| Day 19 | MCP tool discovery, local/remote routing, connection lifecycle | [Day 19](Day_19/) |

## Progress and Reading Order

Days 01–19 now have individual lesson folders. A separate
[maintenance ledger](maintenance/commit-ledger.md) records how the historical
commits were mapped to lessons without turning the teaching notes into a Git
report. Cross-day revision material or commits whose day cannot be established
are labeled there rather than forced into a day.

Read the notes in numeric order. Within a day, start with its `README.md`, then
follow its linked concept/code and execution/revision files. Historical source
must be read at the commit that introduced it; current source is only a
supporting reference. Outputs involving a model, embeddings or an external
service are examples unless explicitly identified as tested results.
