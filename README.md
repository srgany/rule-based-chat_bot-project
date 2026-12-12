Rule-Based University Chatbot

A simple rule-based chatbot that answers common questions from students and visitors about the university: admissions, courses, fees, timetables, campus facilities and contact details.

The bot matches user messages against predefined patterns and keywords, then replies with a prepared answer. It does not use machine learning, so its behaviour is predictable and easy to edit.

Features
Answers frequently asked questions about the university
Keyword and pattern matching to detect the user's intent
Greeting, farewell and fallback replies
Rules and responses stored separately from the code, so they are easy to update
Command-line interface for quick testing
Easy to extend with new topics
Project Structure
university-chatbot/
├── chatbot.py          # Main program and chat loop
├── rules.py            # Pattern matching and intent detection
├── responses.json      # Intents, keywords and replies
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
Requirements
Python 3.8 or newer
pip
Installation

Clone the repository:

bash
git clone https://github.com/your-username/university-chatbot.git
cd university-chatbot

Install the dependencies:

bash
pip install -r requirements.txt
Usage

Run the chatbot:

bash
python chatbot.py

Example conversation:

Bot: Hello! I'm the University Assistant. How can I help you?
You: What are the admission requirements?
Bot: Applicants need a high school certificate and must submit the online application form before the deadline.
You: bye
Bot: Goodbye! Good luck with your studies.
How It Works
The user's message is converted to lowercase and cleaned of punctuation
The bot compares the message with the keywords and patterns of each intent
The intent with the best match is selected
The bot returns one of the replies linked to that intent
If nothing matches, the bot gives a fallback reply and suggests topics it can help with
Adding New Rules

Open responses.json and add a new intent:

json
{
  "intent": "library",
  "keywords": ["library", "books", "borrow", "study room"],
  "responses": [
    "The library is open from 8 AM to 8 PM, Sunday to Thursday.",
    "You can borrow books using your student ID at the library desk."
  ]
}

Restart the chatbot and the new topic is ready to use.

Limitations
Understands only the questions covered by its rules
Cannot handle spelling mistakes or very different wording well
Does not remember earlier messages in the conversation
Future Improvements
Add a web interface
Support Arabic and English
Add spelling correction and synonym matching
Connect to a database for live data such as timetables and results
Contributing

Contributions are welcome. Fork the repository, create a new branch, make your changes and open a pull request.

License

This project is licensed under the MIT License.
