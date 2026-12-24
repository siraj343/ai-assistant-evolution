"""Theory: centralized debug logging.

The log function provides one shared, optional debug-output path for the
assistant, local tools, MCP client, and retrieval code. DEBUG is read from the
environment so normal runs stay quiet, while setting DEBUG=True exposes
internal tool and retrieval details. ANSI escape sequences color the debug
text gray and reset the terminal afterward.

Example: log("Weather request started") prints only when DEBUG=True. The
same call produces no output in a normal run, so user-facing chat stays clean.
"""

import os

START_SEQUENCE = "\033[90m"  # ANSI escape code for gray text
END_SEQUENCE = "\033[0m"  # ANSI escape code to reset text color


def log(text):
    if os.getenv("DEBUG") == "True":
        print(f"  {START_SEQUENCE}{text}{END_SEQUENCE}")