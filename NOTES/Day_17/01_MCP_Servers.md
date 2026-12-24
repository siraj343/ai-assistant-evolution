# Publish Weather and Utility Tools

## What MCP Adds

MCP (Model Context Protocol) is a standard way for a program to discover and
call tools exposed by another program. FastMCP wraps the server-side work:
Python functions remain ordinary functions, while a decorator publishes them
to connected clients.

## Utility Server

```python
from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time in the formatted string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city where the user lives."""
    return "Bangalore"

mcp.run(show_banner=False)
```

`FastMCP("Utility Server")` creates a server named “Utility Server.”
`@mcp.tool()` decorates the function below it, publishing its name,
description and input shape. The time function returns a formatted string;
the city function returns the example `"Bangalore"`. `mcp.run` starts the
server and waits for requests.

## Weather Server

```python
import requests
from fastmcp import FastMCP

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text

mcp.run(show_banner=False)
```

FastMCP can infer that `city` is a string input from the function signature.
When a client invokes it with `"Mumbai"`, the server builds the Mumbai URL,
waits up to ten seconds, raises on an unsuccessful HTTP status, and returns
the response text.

The two servers are separate programs. A client talks to them using MCP
instead of importing these Python functions directly.
