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

The time expression runs from left to right: `datetime.now()` obtains the
current date and time; `.strftime("%Y-%m-%d %H:%M:%S")` converts it to a
string such as `"2025-04-08 14:30:05"`. That string is the value returned by
the tool. `@mcp.tool()` makes this ordinary Python function discoverable
through the MCP server; it does not change the function's return value.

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

The values in the request path are:

```text
city = "Mumbai"
  -> url = "https://wttr.in/Mumbai?format=3"
  -> requests.get(url, timeout=10)
  -> response object
  -> response.raise_for_status() checks the HTTP status
  -> response.text is returned to the MCP caller
```

`timeout=10` is the maximum wait for the HTTP request before the requests
library raises a timeout error. `raise_for_status()` turns an unsuccessful
HTTP status into an exception, so the code does not return an error page as
if it were a successful weather result.

The two servers are separate programs. A client talks to them using MCP
instead of importing these Python functions directly.
