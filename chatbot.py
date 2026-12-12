"""chatbot.py: Rule-based University Chatbot with role scoring, memory, and spelling tolerance."""

import string
from functools import lru_cache

from intents_data import INTENTS, FALLBACK

VALID_ROLES = ("new", "current", "graduate")
ROLE_BONUS = 0.5          # extra score for intents that belong to the user's role
FUZZY_THRESHOLD = 0.8     # minimum similarity for a misspelled word to count
FUZZY_SCORE = 0.8         # score given to a fuzzy (not exact) keyword match
MIN_FUZZY_LENGTH = 4      # short words are only matched exactly ("hi" must not match "id")


@lru_cache(maxsize=None)
def edit_distance(a, b):
    """Return the Levenshtein distance between two words, computed recursively.

    The distance is the smallest number of single-letter insertions, deletions,
    or substitutions needed to turn word a into word b. lru_cache stores every
    sub-result, so each (a, b) pair of suffixes is solved only once.
    """
    if not a:
        return len(b)
    if not b:
        return len(a)
    if a[0] == b[0]:
        return edit_distance(a[1:], b[1:])
    return 1 + min(edit_distance(a[1:], b),       # delete a letter from a
                   edit_distance(a, b[1:]),       # insert a letter into a
                   edit_distance(a[1:], b[1:]))   # substitute one letter


def similarity(a, b):
    """Return a similarity between 0.0 and 1.0 based on edit distance."""
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return 1.0 - edit_distance(a, b) / longest


class UniversityChatbot:
    """Rule-based chatbot supporting new students, current students, and graduates."""

    def __init__(self, memory_limit=5, role=None, intents=None):
        """Initialize role, memory list, memory capacity, and the intent table."""
        if not isinstance(memory_limit, int) or memory_limit < 1:
            raise ValueError("memory_limit must be a positive whole number.")
        self.intents = intents if intents is not None else INTENTS
        self.role = None
        self.memory = []
        self.memory_limit = memory_limit
        if role:
            self.set_role(role)

    def set_role(self, role):
        """Update active user role ('new', 'current', 'graduate')."""
        if not isinstance(role, str):
            raise ValueError("Invalid role. Use: new, current, or graduate.")
        role = role.strip().lower()
        if role not in VALID_ROLES:
            raise ValueError("Invalid role. Use: new, current, or graduate.")
        self.role = role
        return f"Role set to [{self.role.upper()}]."

    def clean_tokens(self, text):
        """Lowercase text, strip punctuation, and split into words."""
        if not isinstance(text, str):
            raise TypeError("Input must be a string.")
        return text.lower().translate(str.maketrans("", "", string.punctuation)).split()

    def match_score(self, token, kw):
        """1.0 for exact match, 0.8 for a close match (spelling tolerance), else 0."""
        if token == kw:
            return 1.0
        if len(token) >= MIN_FUZZY_LENGTH and similarity(token, kw) >= FUZZY_THRESHOLD:
            return FUZZY_SCORE
        return 0.0

    def find_intent(self, tokens):
        """Return (best intent name, confidence %) for a list of words, or (None, 0.0)."""
        best_intent, best_key, best_conf = None, None, 0.0
        for name, data in self.intents.items():
            hits, first_pos = 0.0, None
            for pos, token in enumerate(tokens):
                score = max(self.match_score(token, kw) for kw in data["keywords"])
                if score:
                    hits += score
                    if first_pos is None:
                        first_pos = pos
            if hits > 0:
                total = hits + (ROLE_BONUS if data["role"] == self.role else 0.0)
                # Ties are broken in favour of the intent whose keyword appears first.
                key = (total, -first_pos)
                if best_key is None or key > best_key:
                    best_key, best_intent = key, name
                    best_conf = min(100.0, round(hits / len(tokens) * 100, 1))
        return best_intent, best_conf

    def get_response(self, user_input):
        """Find best intent, update conversation memory, and return formatted reply."""
        if not isinstance(user_input, str) or not user_input.strip():
            return "Please enter a valid question."
        if user_input.strip().isdigit():
            return "Please type a question, not just numbers."

        cmd = user_input.strip().lower()
        if cmd == "history":
            return self.history_text()
        if cmd.startswith("role "):
            try:
                return self.set_role(cmd.split(" ", 1)[1])
            except ValueError as error:
                return str(error)

        tokens = self.clean_tokens(user_input)
        if not tokens:  # the message was only punctuation, e.g. "???"
            return "Please enter a valid question."

        best_intent, best_conf = self.find_intent(tokens)
        if not best_intent:
            self._save_memory(user_input, "fallback")
            return f"{FALLBACK} (Confidence: 0.0%)"

        info = self.intents[best_intent]
        prefix = (f"[For {info['role']} students] "
                  if self.role and info["role"] not in ("all", self.role) else "")
        self._save_memory(user_input, best_intent)
        return f"{prefix}{info['response']} (Confidence: {best_conf}%)"

    def history_text(self):
        """Return the remembered turns as numbered lines."""
        return "\n".join(f"{i + 1}. {m['user']} -> {m['intent']}"
                         for i, m in enumerate(self.memory)) or "Empty history."

    def save_history(self, path):
        """Write the remembered turns to a text file and return a status message."""
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(self.history_text() + "\n")
        except OSError as error:
            return f"Could not save history: {error.strerror}."
        return f"History saved to {path}."

    def _save_memory(self, user_msg, intent):
        """Keep only the last N conversation turns."""
        self.memory.append({"user": user_msg, "intent": intent})
        if len(self.memory) > self.memory_limit:
            self.memory.pop(0)


def choose_role(bot, roles):
    """Ask until the user picks a valid role."""
    while True:
        choice = input("Select status [1] New [2] Current [3] Graduate: ").strip()
        try:
            print(bot.set_role(roles.get(choice, choice)))
            return
        except ValueError as error:
            print(error)


def main():
    """Run interactive CLI loop."""
    # Imported here so the chatbot itself does not depend on the evaluation module.
    from evaluation import DEFAULT_QUESTIONS_FILE, run_evaluation

    bot = UniversityChatbot()
    print("Welcome to the FUE University!")
    try:
        choose_role(bot, {"1": "new", "2": "current", "3": "graduate"})
        print("Commands: 'history', 'save', 'role <new/current/graduate>', 'eval', 'exit'\n")
        while True:
            msg = input("You: ")
            low = msg.strip().lower()
            if low in {"exit", "quit", "bye", "goodbye"}:
                print("Bot:", bot.get_response("bye"))
                break
            if low == "eval":
                run_evaluation(DEFAULT_QUESTIONS_FILE)
                continue
            if low == "save":
                print("Bot:", bot.save_history("chat_history.txt"), "\n")
                continue
            print("Bot:", bot.get_response(msg), "\n")
    except (KeyboardInterrupt, EOFError):
        print("\nBot: Goodbye!")


if __name__ == "__main__":
    main()
