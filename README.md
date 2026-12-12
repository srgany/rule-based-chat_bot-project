# Rule-Based University Chatbot

A rule-based help desk chatbot for FUE University, written in Python. It answers common questions from new students, current students and graduates using keyword matching, with role-aware scoring, spelling tolerance and short-term conversation memory. It uses no machine learning and no external libraries.

## Features

- **30 intents** grouped by user role: new students, current students, graduates and general
- **Role-aware scoring:** answers that match the user's selected role get a bonus, and answers meant for another role are labelled, for example `[For graduate students]`
- **Spelling tolerance:** fuzzy matching with `difflib` accepts small typos such as "regstration"
- **Confidence score:** every reply shows how strongly the message matched the chosen intent
- **Conversation memory:** keeps the last few turns, which you can view with the `history` command
- **Role switching** in the middle of a conversation
- **Input validation:** handles empty input, number-only input and invalid roles
- **Accuracy report:** the built-in `eval` command runs sample queries and reports accuracy
- **Unit tests** covering intents, roles, memory, fallback and error handling

## Project Structure

```
├── intents_data.py    # The 30 intents (role, keywords, response) and the fallback message
├── chatbot.py         # UniversityChatbot class, accuracy evaluation and the command-line interface
└── test_chatbot.py    # Unit tests (unittest)
```

## Requirements

- Python 3.8 or newer
- Standard library only (`string`, `difflib`, `unittest`), so nothing needs to be installed

## How to Run

Start the chatbot:

```bash
python chatbot.py
```

Run the tests:

```bash
python -m unittest test_chatbot.py
```

In Google Colab or Jupyter, run the notebook cells in order. The `%%writefile` cells create the three `.py` files, then run:

```python
!python -m unittest test_chatbot.py
!python chatbot.py
```

## Usage

When the program starts, choose your status:

```
Welcome to the FUE University!
Select status [1] New [2] Current [3] Graduate:
```

Then ask questions in plain English. Example session:

```
You: what documents do I need to submit?
Bot: Submit high school certificate, birth certificate, ID copy, and 6 photos. (Confidence: ...)

You: course regstration
Bot: Register via Student Portal after advisor approval (12-18 credit hours). (Confidence: ...)

You: official transcript
Bot: [For graduate students] Official sealed transcripts are issued by the Registrar in 3 working days. (Confidence: ...)
```

### Commands

| Command | Description |
|---|---|
| `history` | Shows the most recent questions and the intent each one matched |
| `role new` / `role current` / `role graduate` | Changes your status |
| `eval` | Runs the accuracy report |
| `exit`, `quit`, `bye`, `goodbye` | Ends the chat |

## Supported Topics

| Role | Intents |
|---|---|
| New students | admission, documents, tuition, majors, placement, housing, calendar, transfer |
| Current students | registration, add_drop, withdraw, prereq, exams, appeal, gpa, attendance, internship, lost_id, facilities |
| Graduates | clearance, grad_cert, transcript, postgrad, career |
| General | greeting, goodbye, thanks, help, office, switch_role |

## How It Works

- **Validation:** empty input and input made only of digits are rejected with a helpful message
- **Commands:** `history` and `role ...` are handled before any matching takes place
- **Cleaning:** the message is lowercased, punctuation is removed, and the text is split into words
- **Matching:** each word is compared with every intent's keywords
  - An exact match scores 1.0
  - A fuzzy match (similarity of 0.8 or more, for words of at least 4 letters) scores 0.8
- **Scoring:** an intent's score is the sum of its word matches, plus 0.5 if the intent belongs to the user's role
- **Tie-breaking:** if two intents have the same score, the one whose keyword appears earlier in the message wins
- **Confidence:** matched words divided by total words, shown as a percentage
- **Reply:** the bot returns the intent's response, labels it if it belongs to another role, and saves the turn to memory
- **Fallback:** if nothing matches, the bot suggests topics it can help with

## Adding a New Intent

Add an entry to the `INTENTS` dictionary in `intents_data.py`:

```python
"library": {
    "role": "current",
    "keywords": ["library", "books", "borrow"],
    "response": "The library is open 8 AM - 6 PM. Borrow books with your student ID."
},
```

The `role` must be one of `new`, `current`, `graduate` or `all`.

## Testing

`test_chatbot.py` contains 10 unit tests, covering:

- The number of intents (at least 30)
- Correct answers for new students, current students and graduates
- Labels on answers meant for another role
- The fallback reply for unrelated questions
- Spelling tolerance
- Empty input handling
- The memory limit
- Rejection of invalid roles, plus a minimum accuracy of 80% in the accuracy report

Current result:

```
Accuracy Report: 10/10 (100.0%)
Ran 10 tests ... OK
```

## Limitations

- Understands only the keywords defined in `intents_data.py`
- Has no understanding of grammar or context beyond single keywords
- Memory is only used for the `history` command and does not affect replies
- Supports English only

## Future Improvements

- Arabic language support
- A web or GUI interface
- Synonym lists, or loading intents from a JSON file
- Using conversation memory to answer follow-up questions
