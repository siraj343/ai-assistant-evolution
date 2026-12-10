"""Theory: a FastMCP utility server.

FastMCP turns ordinary Python functions into MCP tools. The @mcp.tool()
decorator publishes the function name, docstring, and input schema to MCP
clients. mcp.run() starts the server, and the client invokes tools over MCP
instead of importing the server's Python functions directly.

Example: get_current_time() is exposed as an MCP tool. A client can discover
it with list_tools(), then call it without knowing the server's Python code.
"""

from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time in the formatted string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@mcp.tool()
def get_user_city():
    """Returns the city whre users lives. use this when user says 'my city' or 'my location'"""
    return "Bangalore"


mcp.run(show_banner=False)