# Ask for Weather in a City

## A Function with a Parameter

```python
import requests

def get_city_weather(city):
    url = f"http://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    return response.text
```

- `import requests` loads the library used to make an HTTP request.
- `city` is a **parameter**: a name for the value the function receives.
  Calling `get_city_weather("Pune")` makes `city` equal to `"Pune"`.
- The f-string substitutes the value of `city` into the URL. For `"Pune"`,
  `url` becomes `"http://wttr.in/Pune?format=3"`.
- `requests.get(url, timeout=10)` asks that web address for a response. The
  timeout limits how long the program waits for this request.
- `response.text` is the response body as text; `return` hands it back to the
  caller, which later puts it into the tool result.

This historical version used `http` and did not call `raise_for_status()`.
The following tool-fix checkpoint switched to HTTPS and checked for an HTTP
failure before returning the text.

## The First Tool Schema Mistake

The city schema was inserted into the existing dictionary like this:

```python
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time in the format YYYY-MM-DD HH:MM:SS.",
            "parameters": {"type": "object", "properties": {}},
        },

        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the weather information for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city to get the weather for.",
                    }
                },
            },
        }
    }
]
```

Both `"type"` keys and both `"function"` keys appear in the same Python
dictionary. A dictionary can have only one final value per key; the later
value replaces the earlier one. So after Python builds it, this list has one
function description: `get_city_weather`. It is not a two-tool list.

The intended schema shape is nested data, not an executable function call:

```text
tool entry
  -> "function"
      -> "name": which Python tool the model may request
      -> "parameters"
          -> "type": "object"       arguments are named values
          -> "properties"
              -> "city"
                  -> "type": "string"
```

`properties` describes the named inputs the model may provide; the `city`
property says that its value should be text. This schema is sent to the model
so it can form a request such as `get_city_weather(city="Pune")`. Python
still has to dispatch that request to the actual `get_city_weather`
function. The mistake is that the two outer entries were accidentally
combined into one dictionary, so the second `"function"` replaced the first.

The next lesson fixes the structure by giving each function its own dictionary
in the list, makes `city` required, switches the URL to HTTPS, and adds a
`get_user_city` function. See [the corrected definitions](../Day_07/01_Chained_Tool_Calls.md).
