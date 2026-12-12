# Rule-Based University Chatbot

A help-desk chatbot for a university, written in Python for the *Advanced Computer Programming* course project (Idea 3: Rule-Based Chatbot). It answers questions from **new students**, **current students** and **graduates** by matching keywords in the message against 30 intents.

It covers the full minimum scope (30 intents, a fallback reply and memory of the last turns) and all three suggested extensions: spelling tolerance, a confidence score, and an accuracy report on a file of test questions.

## Quick start (under 5 minutes)

1. Install Python 3.8 or newer.
2. Get the code:
   ```bash
   git clone https://github.com/srgany/rule-based-chat_bot-project.git
   cd rule-based-chat_bot-project
   ```
3. Install matplotlib. This is only needed for the plots; the chatbot itself uses just the standard library:
   ```bash
   pip install -r requirements.txt
   ```
4. Chat with the bot:
   ```bash
   python chatbot.py
   ```
5. Run the tests:
   ```bash
   python -m unittest -v test_chatbot.py
   ```
6. Produce the accuracy report, the benchmark and the plots:
   ```bash
   python evaluation.py
   ```
   The plots are saved in the `results/` folder.

## Features

| Feature | How it works |
|---------|--------------|
| 30 intents | New students (8), current students (11), graduates (5) and general (6), in `intents_data.py` |
| Role-aware answers | Intents for your own role get +0.5. Answers meant for another role are labelled, e.g. `[For graduate students]` |
| Spelling tolerance | A recursive, memoized edit distance lets "regstration" match "registration" |
| Confidence score | The share of your words that matched, shown with every reply |
| Conversation memory | The last 5 turns are kept. `history` shows them and `save` writes them to `chat_history.txt` |
| Fallback | A helpful message when nothing matches |
| Accuracy report | `eval` (in the chat) or `python evaluation.py` runs the bot on `sample_questions.csv` |
| Benchmark | Measures reply time as the number of intents and the message length grow |
| Error handling | Empty input, numbers only, punctuation only, invalid roles, a missing or broken CSV file, and an unwritable history file all give clear messages instead of crashing |

## Commands inside the chat

| Command | What it does |
|---------|--------------|
| `history` | Shows the remembered messages and the intent each one matched |
| `save` | Saves the history to `chat_history.txt` |
| `role new` / `role current` / `role graduate` | Changes your status |
| `eval` | Runs the accuracy report |
| `exit` | Ends the chat (`quit`, `bye` and `goodbye` also work) |

### Example

```
Welcome to the FUE University!
Select status [1] New [2] Current [3] Graduate: 2
Role set to [CURRENT].
Commands: 'history', 'save', 'role <new/current/graduate>', 'eval', 'exit'

You: how do i register courses?
Bot: Register via Student Portal after advisor approval (12-18 credit hours). (Confidence: 40.0%)

You: regstration
Bot: Register via Student Portal after advisor approval (12-18 credit hours). (Confidence: 80.0%)

You: official transcript
Bot: [For graduate students] Official sealed transcripts are issued by the Registrar in 3 working days. (Confidence: 100.0%)
```

## Project files

| File | What it contains |
|------|------------------|
| `chatbot.py` | The `UniversityChatbot` class, the recursive edit distance and the command-line chat |
| `intents_data.py` | The 30 intents (role, keywords, response) and the fallback reply |
| `evaluation.py` | Loads the test questions, prints the accuracy report, runs the benchmark and saves the plots |
| `test_chatbot.py` | 28 unit tests, including unusual and invalid input |
| `sample_questions.csv` | Sample data: 65 test questions with the role and the expected intent |
| `requirements.txt` | matplotlib (only needed for the plots) |

## Results

`python evaluation.py` gives:

- **Accuracy:** 61 of 65 questions correct (**93.8%**): new students 95%, current students 88.5%, graduates 100%, general 100%.
- **Misses:** 4 deliberately hard questions with no keyword in them, such as "I misplaced my student badge". These show the main limit of keyword matching.
- **Speed:** about 0.2 ms per reply with 30 intents. Reply time grows linearly with the number of intents and the number of words in the message.

## How it works

1. The message is lowercased, punctuation is removed and it is split into words.
2. Each word is compared with every keyword of every intent. An exact match scores **1.0**. A match with similarity of at least 0.8 (for words of 4 or more letters) scores **0.8**.
3. Intents for the user's own role get **+0.5**.
4. The intent with the highest score wins. Ties go to the intent whose keyword appears first in the message. If nothing matches, the bot gives the fallback reply.

**Complexity:** for a message of *W* words and *I* intents with up to *K* keywords each, one reply does O(W × I × K) word comparisons. Each fuzzy comparison costs O(L²) for words of length *L*, and memoization stops repeated comparisons being recomputed.

## Adding a new intent

Add an entry to `INTENTS` in `intents_data.py`, and a test question for it to `sample_questions.csv`:

```python
"library_hours": {
    "role": "all",
    "keywords": ["library", "books", "borrow"],
    "response": "The library is open 8 AM - 6 PM, Sunday to Thursday."
},
```

## Limitations

- The bot only understands keywords. A question with none of them (e.g. "Where will I sleep?") gets the wrong answer or the fallback.
- It does not understand negation or context ("I don't want to drop the course").
- Answers are fixed text, so they must be updated by hand when university rules change.
