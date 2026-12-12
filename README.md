# FUE University Help Desk Chatbot

A rule-based Python chatbot built to handle student inquiries for *New, **Current, and **Graduate* students using keyword matching, fuzzy spelling tolerance, and role-based scoring.

---

## Key Capabilities
* *30 Structured Intents:* Covers admissions, registration, exams, GPA, graduation, and general campus inquiries across 4 categories (new, current, graduate, all).
* *Role-Based Context & Scoring:* Boosts responses matching the user's active role (+0.5 score bonus) and flags cross-role questions with [For <role> students].
* *Spelling Tolerance & Confidence Score:* Uses difflib.SequenceMatcher (>= 0.8) to tolerate typos and displays a calculated confidence percentage for every answer.
* *Smart Tie-Breaking:* Resolves equal scores by prioritizing the intent whose keyword appears earliest in the user's sentence (-first_pos).
* *Rolling Conversation Memory:* Stores the last 5 interactions, accessible anytime via the history command.
* *Built-in Accuracy Evaluation:* Includes an interactive eval command and 10 automated unittest cases.

---

## Repository Structure
* *intents_data.py* — The knowledge base containing 30 intents and the fallback response.
* *chatbot.py* — The UniversityChatbot class, interactive CLI interface, and accuracy evaluation report.
* *test_chatbot.py* — Automated unit test suite validating intents, roles, memory limits, spelling tolerance, and error handling.

---

## Quick Start

*1. Clone the repository*
```bash
git clone [https://github.com/amrkaram00/Rule-based-chatbot.git](https://github.com/amrkaram00/Rule-based-chatbot.git)
cd Rule-based-chatbot
