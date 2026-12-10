"""Theory: MCP client discovery and invocation.

An MCP client connects to a server process, discovers its exposed tools, and
calls one tool with a sample argument. list_tools() reveals names, descriptions,
and input schemas; call_tool() sends the chosen input. The result may contain
multiple content items, so result_to_text extracts and joins text parts.

Example: the client discovers search_knowledge_base, sees its query parameter,
calls it with {"query": "leave policy"}, and joins the returned text content.
"""

import asyncio
from pathlib import Path
from fastmcp import Client

#SERVER_FILE = "mcp_servers/weatherServer.py"
#SAMPLE_INPUT = {"get_city_weather": {"city": "Mumbai"}}

SERVER_FILE = "mcp_servers/knowledgeBase/knowledgeBaseServer.py"
SAMPLE_INPUT = {"search_knowledge_base": {"query": "What is the company's leave policy?"}}

def result_to_text(result):
        parts = []
        for item in result.content:
             if item.type == "text":
                 parts.append(item.text)
        return "\n".join(parts).strip()
            

async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tool(s)\n")

        for tool in tools:
            print("Tool       :", tool.name)
            print("Description:", tool.description)
            print("Inputs     :", tool.input_schema)

            result = await client.call_tool(tool.name, SAMPLE_INPUT.get(tool.name, {}))
            print("Result     :", result_to_text(result))
            print()

asyncio.run(main())