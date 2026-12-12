# Rule-Based University Chatbot
2
3 A simple rule-based help-desk chatbot for a university, written in plain Python (no external libraries).
4 ↪ It answers questions from **new students**, **current students** and **graduates** by matching ke
5 ↪ ywords in the user's message to a set of 30 intents.
6
7 ## Features
8
9 - **30 intents** grouped by role: new students (8), current students (11), graduates (5) and general (6)
10 - **Role-aware answers**: intents that match the user's role get a scoring boost, and answers meant for
11 ↪ another role are labelled, e.g. `[For graduate students]`
12 - **Spelling tolerance**: fuzzy matching with `difflib` catches typos such as "regstration"
13 - **Confidence score** shown with every reply
14 - **Conversation memory**: keeps the last 5 messages (type `history` to see them)
15 - **Switch role at any time** with `role new`, `role current` or `role graduate`
16 - **Accuracy report**: type `eval` to test the bot against sample questions
17 - **Input checks**: empty input, numbers only and invalid roles are handled
18
19 ## Project files
20
21 | File | What it contains |
22 |------|------------------|
23 | `intents_data.py` | The 30 intents (role, keywords, response) and the fallback reply |
24 | `chatbot.py` | The `UniversityChatbot` class, the accuracy report and the command-line chat |
25 | `test_chatbot.py` | 10 unit tests |
26
27 ## Requirements
28
29 Python 3.7 or newer. Only the standard library is used (`string`, `difflib`, `unittest`).
30
31 ## How to run
32
33 Clone the repo:
34
35 ```bash
36 git clone https://github.com/srgany/rule-based-chat_bot-project.git
37 cd rule-based-chat_bot-project
38 ```
39
40 Start the chatbot:
41
42 ```bash
43 python chatbot.py
44 ```
45
46 Pick your status (1 = New, 2 = Current, 3 = Graduate), then ask a question.
47
48 ### Commands
49
50 | Command | What it does |
51 |---------|--------------|
52 | `history` | Shows your last messages and the intent each matched |
53 | `role new` / `role current` / `role graduate` | Changes your status |
54 | `eval` | Runs the accuracy report |
55 | `exit` | Ends the chat (`quit`, `bye` and `goodbye` also work) |
56
57 ### Example
58
59 ```
60 Welcome to the FUE University!
61 Select status [1] New [2] Current [3] Graduate: 2
62 Role set to [CURRENT].
63 Commands: 'history', 'role <new/current/graduate>', 'eval', 'exit'
64
65 You: how do I register courses?
66 Bot: Register via Student Portal after advisor approval (12-18 credit hours). (Confidence: 40.0%)
67 ```
srgany/rule-based-chat_bot-project · BEFORE · commit 8aadf65 Page 9
68
69 ## Running the tests
70
71 ```bash
72 python -m unittest test_chatbot.py
73 ```
74
75 All 10 tests pass, and the accuracy report scores 10/10 (100%).
76
77 ## How it works
78
79 1. The message is lowercased, punctuation is removed and it is split into words.
80 2. Each word is compared with every intent's keywords: an exact match scores 1.0 and a close match (simi
81 ↪ larity of at least 0.8) scores 0.8.
82 3. Intents for the user's own role get +0.5.
83 4. The highest-scoring intent wins (ties go to the keyword that appears first). If nothing matches, the
84 ↪ bot gives the fallback reply.
85
86 ## Adding a new intent

Add an entry to `INTENTS` in `intents_data.py`:

 ```python
91 "library_hours": {
92 "role": "all",
93 "keywords": ["library", "books", "borrow"],
94 "response": "The library is open 8 AM - 6 PM, Sunday to Thursday."
95 },
96 ```
