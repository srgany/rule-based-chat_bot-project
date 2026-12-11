# Rule-Based University Chatbot

A simple rule-based help-desk chatbot for a university, written in plain Python (no external libraries). It answers questions from **new students**, **current students** and **graduates** by matching keywords in the user's message to a set of 30 intents.

## Features

- **30 intents** grouped by role: new students (8), current students (11), graduates (5) and general (6)
- **Role-aware answers**: intents that match the user's role get a scoring boost, and answers meant for another role are labelled, e.g. `[For graduate students]`
- **Spelling tolerance**: fuzzy matching with `difflib` catches typos such as "regstration"
- **Confidence score** shown with every reply
- **Conversation memory**: keeps the last 5 messages (type `history` to see them)
- **Switch role at any time** with `role new`, `role current` or `role graduate`
- **Accuracy report**: type `eval` to test the bot against sample questions
- **Input checks**: empty input, numbers only and invalid roles are handled

## Project files

| File | What it contains |
|------|------------------|
| `intents_data.py` | The 30 intents (role, keywords, response) and the fallback reply |
| `chatbot.py` | The `UniversityChatbot` class, the accuracy report and the command-line chat |
| `test_chatbot.py` | 10 unit tests |

## Requirements

Python 3.7 or newer. Only the standard library is used (`string`, `difflib`, `unittest`).

## How to run

Clone the repo:

```bash
git clone https://github.com/srgany/rule-based-chat_bot-project.git
cd rule-based-chat_bot-project
```

Start the chatbot:

```bash
python chatbot.py
```

Pick your status (1 = New, 2 = Current, 3 = Graduate), then ask a question.

### Commands

| Command | What it does |
|---------|--------------|
| `history` | Shows your last messages and the intent each matched |
| `role new` / `role current` / `role graduate` | Changes your status |
| `eval` | Runs the accuracy report |
| `exit` | Ends the chat (`quit`, `bye` and `goodbye` also work) |

### Example

```
Welcome to the FUE University!
Select status [1] New [2] Current [3] Graduate: 2
Role set to [CURRENT].
Commands: 'history', 'role <new/current/graduate>', 'eval', 'exit'

You: how do I register courses?
Bot: Register via Student Portal after advisor approval (12-18 credit hours). (Confidence: 40.0%)
```

## Running the tests

```bash
python -m unittest test_chatbot.py
```

All 10 tests pass, and the accuracy report scores 10/10 (100%).

## How it works

1. The message is lowercased, punctuation is removed and it is split into words.
2. Each word is compared with every intent's keywords: an exact match scores 1.0 and a close match (similarity of at least 0.8) scores 0.8.
3. Intents for the user's own role get +0.5.
4. The highest-scoring intent wins (ties go to the keyword that appears first). If nothing matches, the bot gives the fallback reply.

## Adding a new intent

Add an entry to `INTENTS` in `intents_data.py`:

```python
"library_hours": {
    "role": "all",
    "keywords": ["library", "books", "borrow"],
    "response": "The library is open 8 AM - 6 PM, Sunday to Thursday."
},
```
