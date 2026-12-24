# Save a Conversation as JSON

The module calls `load_dotenv()` and reads `CHAT_FOLDER` from the environment.
That setting names the local folder where chat files belong.

## What JSON Stores

JSON is a text format for values such as dictionaries, lists, strings and
numbers. It can represent the ordered message list so Python can recreate it
later.

```python
def save_chat(path, messages):
    os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None:
        fileName = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{fileName}.json")

    data = {
        "title": messages[0]["content"][:40],
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": messages,
    }

    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp_path, path)
    return path
```

`path` is either the current chat file or `None` for a new chat.
`os.makedirs(..., exist_ok=True)` creates the history folder but does not fail
if it already exists. A new filename uses the current time, and
`os.path.join` combines folder and filename using the operating system's path
separator.

`messages[0]["content"][:40]` takes the first message's text and keeps at most
40 characters for a title. `data` groups that title, a refreshed timestamp
and the complete messages list into one dictionary.

The program writes to a temporary `.tmp` file first. After `json.dump` has
finished writing, `os.replace` swaps the temporary file into the final
location. This reduces the chance that a partially written file is mistaken
for a completed chat if the program stops during a write.

The function returns `path`, so the caller remembers which file to update on
the next turn.

## Read and List Chats

```python
def load_chat(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []

    chats = []
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        path = os.path.join(CHAT_FOLDER, chat_file_name)
        data = load_chat(path)
        if data is None:
            print(f"Skipped unreadable chat file: {chat_file_name}")
            continue

        chats.append({
            "path": path,
            "title": data.get("title", "(untitled)"),
            "updated": data.get("updated", ""),
            "count": len(data["messages"]),
        })
    chats.sort(key=lambda c: c["updated"], reverse=True)
    return chats
```

`load_chat` opens one saved file and `json.load` converts its JSON text back
into Python values. `list_chats` returns an empty list if the history folder
does not exist; otherwise it visits `.json` files, creates a compact summary
for each, and sorts newest timestamps first.

Historical limitation: the original comment claimed broken files return
`None`, but `open` and `json.load` can raise exceptions. The check for `data
is None` in the original listing code does not catch those exceptions. This
version does not silently recover from corrupted JSON.

## Local-Only Data

The `chats_history/` folder was added to `.gitignore`. Chat text may be
personal and the JSON files are local session data, not source code.
