"""Theory: an MCP tool that calls an external HTTP API.

The tool receives a city, constructs a wttr.in URL, performs a timeout-bounded
HTTP request, and raises an exception for unsuccessful status codes.
FastMCP exposes this function as a remotely callable MCP tool. The server
boundary makes network and error handling separate from the MCP client.

Example: a client sends {"city": "Mumbai"}; the server requests
https://wttr.in/Mumbai?format=3 and returns the response text.
"""

import requests
from fastmcp import FastMCP
mcp = FastMCP("Weather Server")

@mcp.tool()
def get_city_weather(city):
    """Returns the current weather for a given city."""
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status() #This will raise HTTPError if something goes wrong
    return response.text

mcp.run(show_banner=False)