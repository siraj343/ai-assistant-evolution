# Connect Retrieval to the Assistant

## Format Search Results as a Tool Result

```python
def search_knowledge_base(query):
    results = search(query, top_k=2)
    log(f"📚 Knowledge base search: {query}")
    for r in results:
        log(f"   {r['score']:.2f} - {r['source']} #{r['chunk_id']}")

    blocks = []

    for r in results:
        sourceFileName = r['source']
        chunkId        = r['chunk_id']
        chunkText      = r['text']
        header = f"[{sourceFileName} #{chunkId}]"
        block  = f"{header}\n{chunkText}"
        blocks.append(block)

    return "\n\n".join(blocks)
```

The `query` parameter enters from the model's tool call. `search` returns up
to two ranked dictionaries. Each loop iteration takes one result and builds
a block with the filename and chunk number attached to the retrieved text.
`"\n\n".join(blocks)` combines all blocks into one string, which becomes the
function's returned tool result.

For a representative result:

```python
{
    "source": "leave_policy.txt",
    "chunk_id": 3,
    "text": "Maternity leave is 26 weeks of paid leave."
}
```

The loop assigns the three dictionary values to local names. `header` becomes
`"[leave_policy.txt #3]"`; `block` becomes that header, a newline, and the
passage text. `blocks.append(block)` stores that one formatted passage. With
two results, `join` inserts exactly one blank line between them:

```text
[leave_policy.txt #3]
Maternity leave is 26 weeks of paid leave.

[medical_policy.txt #1]
Childbirth hospitalization has a separate coverage limit.
```

The function returns this single string, not the original list of
dictionaries. The tool-calling loop puts the returned string in the tool
message's `"content"` field; the model sees both the evidence and its source
label on the next completion request.

The tool is advertised with a required text input named `query`. These are
the relevant fields from the model-facing schema:

```python
{
    "type": "function",
    "function": {
        "name": "search_knowledge_base",
        "description": (
            "Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident "
            "reports and travel expense policies. Use it for any question about company policies or documents. "
            "Returns the most relevant passages with their source."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The user's question, rewritten as a short, self-contained search query.",
                }
            },
            "required": ["query"]
        }
    }
}
```

`properties` tells the model which named argument it can supply;
`required` tells it that `query` cannot be omitted. The complete description
lists the company topics that should use this tool.

Read the schema from the outside in:

```text
"type": "function"
  -> "function"
      -> "name": "search_knowledge_base"
      -> "description": when to use it
      -> "parameters"
          -> "type": "object"       arguments are named fields
          -> "properties"
              -> "query": a string field
          -> "required": ["query"]  the model must provide it
```

The schema is a description for the model, not Python code that performs the
search. Python still connects the requested name to the implementation in
its function map and passes the decoded `query` argument to it.

The model-facing tool schema describes a required string named `query`; the
Python map connects `"search_knowledge_base"` to this function. The model can
therefore request retrieval, but the actual file search and formatting run in
Python.

## Tell the Model How to Use the Evidence

The system message added these instructions (short excerpt):

```text
For ANY question about Zorvex policies ... you MUST first call
search_knowledge_base.
Answer company questions ONLY from the text that search_knowledge_base returns.
After the answer, cite the source like (leave_policy.txt #3).
If the returned text does not contain the answer, say exactly:
I could not find this in the knowledge base.
```

The flow is:

```text
employee question
  -> model chooses search_knowledge_base(query=...)
  -> Python embeds query and ranks chunks
  -> formatted source + passages become a tool message
  -> model uses those passages to write its answer
```

Concretely, a tool request might contain the JSON text
`"{\"query\":\"maternity leave duration\"}"`. The dispatcher converts it to
`{"query": "maternity leave duration"}`; keyword expansion calls
`search_knowledge_base(query="maternity leave duration")`. The returned
source-labelled string is then sent as the result for that tool-call ID.

For “How long is maternity leave?”, a relevant retrieved passage says
“Maternity leave is 26 weeks of paid leave.” The assistant is instructed to
answer from that passage and cite its file/chunk. The exact retrieved ranking
depends on the configured embedding model.

The instruction is a prompt, not a code-enforced security boundary: the
program asks the model to stay grounded, but it does not independently verify
that every sentence in the final answer is supported by the passage.

## Generated Store Cleanup

The JSON vector store is generated cache data and is ignored by the project.
When it is absent, `load_chunks()` rebuilds it from source documents and
embeddings.
