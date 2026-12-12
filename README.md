# University Chatbot

A simple rule-based chatbot in Python that answers common university questions for new students, current students and graduates.

## Files

- `intents_data.py`: the 30 questions and answers the bot knows
- `chatbot.py`: the chatbot
- `test_chatbot.py`: the tests

## How to Run

You only need Python. There is nothing to install.

```bash
python chatbot.py
```

To run the tests:

```bash
python -m unittest test_chatbot.py
```

## How to Use

- Choose your status: New, Current or Graduate
- Type your question, for example: `how do I register courses?`
- The bot replies with an answer and a confidence score

Commands:

- `history`: show your recent questions
- `role new`, `role current` or `role graduate`: change your status
- `eval`: test the bot's accuracy
- `exit`: close the chat

## How It Works

- The bot looks for keywords in your message
- It picks the topic with the most matching keywords
- Topics for your own status get extra points
- It can handle small spelling mistakes
- If it finds no match, it suggests topics you can ask about

## Topics

- **New students:** admission, documents, fees, majors, housing, start dates, transfer
- **Current students:** registration, add/drop, exams, GPA, attendance, internship, lost ID
- **Graduates:** clearance, certificate, transcript, postgraduate study, careers
- **General:** greetings, help, office location
