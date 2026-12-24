# Resume, Start, and Choose a Chat

## Keep Instructions Separate from Saved Turns

The assistant names its prompt and starts with it in memory:

```python
SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."
    ),
}

messages = [SYSTEM_MESSAGE]
chat_file_path = None
```

`SYSTEM_MESSAGE` is the instruction sent on every model request.
`chat_file_path` tracks the JSON file for the active conversation; `None`
means the first response has not created a file yet.

On resume, the program rebuilds the working list like this:

```python
messages = [SYSTEM_MESSAGE] + data["messages"]
chat_file_path = picked_chat["path"]
```

`data["messages"]` contains saved conversation turns. List concatenation puts
the current system instruction first, then adds those turns. The system
prompt is not duplicated in the saved chat.

## Commands

```python
command = user_input.strip().lower()

if command == "/new":
    messages = [SYSTEM_MESSAGE]
    chat_file_path = None
    print("Started a new chat. The old one is still saved.")
    continue

if command == "/chats":
    chats = list_chats()
    if chats:
        show_chats(chats)
    else:
        print("No saved chats yet.")
    continue

if command == "/resume":
    chats = list_chats()
    if not chats:
        print("No chats to resume.")
        continue
    show_chats(chats)
    choice = input("Enter the Chat number to resume (Press Enter to cancel): ")
    choice = choice.strip()
    if not choice:
        continue
    if not choice.isdigit() or not (1 <= int(choice) <= len(chats)):
        print("Cancelled. Invalid Choice.")
        continue
    picked_chat = chats[int(choice) - 1]
    data = load_chat(picked_chat["path"])
    messages = [SYSTEM_MESSAGE] + data["messages"]
    chat_file_path = picked_chat["path"]
    continue
```

`show_chats` prints each chat's title, message count and last-updated time as
a numbered list. The number is what the `/resume` prompt asks the user to
enter.

In the resume branch, `choice.strip()` removes surrounding whitespace.
`not choice` handles Enter with no text, and `continue` cancels without
changing the active conversation. `choice.isdigit()` checks that the text
contains digits; `int(choice)` converts it to an integer so the range
comparison can be performed.

`strip()` removes spaces around a command; `lower()` makes `/NEW` match
`/new`. `continue` ends this iteration of the outer chat loop and asks for
another input rather than sending the command to the model.

For example, `"  /NEW  "` becomes `"/new"` after the two string operations.
The `/new` branch replaces the active message list with just the system
instruction and clears the path. The existing chat file is not deleted; the
next answer will be saved to a new timestamped file.

The `/chats` branch first asks `list_chats()` for summary dictionaries. A
truthy list is passed to `show_chats`; an empty list follows the `else`
branch and prints the empty-state message. Both command branches `continue`
so their command text never reaches the model.

For `/resume`, `isdigit()` checks that the choice contains digits.
`1 <= int(choice) <= len(chats)` validates it is within the displayed
one-based range. Python lists are zero-based, so `chats[int(choice) - 1]`
converts the user's selection to the correct list index.

For a concrete selection, if `len(chats) == 3` and the user enters `"2"`:

```text
int("2") = 2
1 <= 2 <= 3       -> valid
2 - 1 = 1         -> Python list index
chats[1]          -> the second displayed chat summary
```

The selected summary's `"path"` locates its saved JSON file. `load_chat`
returns a Python dictionary, and `data["messages"]` is the saved turn list.
`[SYSTEM_MESSAGE] + data["messages"]` creates a new list with the current
system instructions first. `chat_file_path` remembers the selected file so
the next save updates this resumed conversation.

## Save After Each Answer

```python
messages.append({"role": "assistant", "content": full_response})
chat_file_path = save_chat(chat_file_path, messages[1:])
```

`messages[1:]` means “all entries starting at index 1,” leaving out the
system prompt at index 0. `save_chat` writes those conversation messages and
returns the file path. On the first save, `None` causes a new timestamped
file to be made. On later saves, the returned path updates that same chat.

For example, if `messages` contains `[system, user1, assistant1]`, then
`messages[1:]` is `[user1, assistant1]`. When resumed, the code adds the
current `SYSTEM_MESSAGE` back at index 0. This separation lets the saved
conversation preserve user/assistant turns without storing an old system
prompt as if it were a chat turn.

Dry run:

```text
First answer -> no path -> create timestamped JSON -> remember returned path
Second answer -> pass remembered path -> replace that chat's JSON
/new -> reset messages and path -> next answer starts another file
/resume -> load selected messages -> continue writing to selected file
```
