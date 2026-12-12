# Rule-Based University Help Desk Chatbot (FUE)

A rule-based Python chatbot designed to answer student inquiries across three user roles (*New, **Current, and **Graduate* students) using keyword matching, fuzzy spelling tolerance, and role-based scoring.

## Features
* *30 Structured Intents:* Covering admissions, registration, exams, GPA, graduation, and general inquiries.
* *Role-Based Context & Scoring:* Prioritizes answers matching the active student role (+0.5 score bonus) and alerts users when asking about another role's topic.
* *Spelling Tolerance (Bonus):* Uses difflib.SequenceMatcher (>= 0.8) to handle minor typos.
* *Confidence Score (Bonus):* Displays a calculated confidence percentage with every response.
* *Conversation Memory:* Retains the last 5 conversation turns (history command).
* *Accuracy Evaluation & Unit Tests (Bonus):* Includes an interactive eval command and 10 automated unittest cases.

## Project Structure
* intents_data.py: Contains the 30 intents dictionary and fallback message.
* chatbot.py: Core UniversityChatbot class, CLI loop, and accuracy evaluation function.
* test_chatbot.py: Automated test suite covering intents, roles, memory, and edge cases.

## How to Run
```bash
python chatbot.py
