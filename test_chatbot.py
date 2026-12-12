"""test_chatbot.py: unit tests covering intents, roles, memory, spelling, files, and invalid input.

Run with:  python -m unittest -v test_chatbot.py
"""

import os
import tempfile
import unittest

from intents_data import INTENTS
from chatbot import UniversityChatbot, edit_distance, similarity
from evaluation import load_test_questions, evaluate_accuracy, DEFAULT_QUESTIONS_FILE


class TestIntents(unittest.TestCase):
    """Checks on the intent table itself."""

    def test_at_least_30_intents(self):
        self.assertGreaterEqual(len(INTENTS), 30)

    def test_every_intent_is_complete(self):
        for name, data in INTENTS.items():
            with self.subTest(intent=name):
                self.assertIn(data["role"], ("new", "current", "graduate", "all"))
                self.assertTrue(data["keywords"])
                self.assertTrue(data["response"])


class TestResponses(unittest.TestCase):
    """Normal questions from each kind of user."""

    def setUp(self):
        self.bot = UniversityChatbot()

    def test_new_student_intent(self):
        self.bot.set_role("new")
        self.assertIn("high school", self.bot.get_response("admission requirements"))

    def test_current_student_intent(self):
        self.bot.set_role("current")
        self.assertIn("Student Portal", self.bot.get_response("course registration"))

    def test_graduate_intent(self):
        self.bot.set_role("graduate")
        self.assertIn("Temporary certificates", self.bot.get_response("graduation certificate"))

    def test_cross_role_warning(self):
        self.bot.set_role("new")
        self.assertIn("[For graduate students]", self.bot.get_response("official transcript"))

    def test_role_bonus_breaks_ties(self):
        # "hours" is a keyword of both 'registration' (current) and 'office' (all).
        self.bot.set_role("current")
        self.bot.get_response("hours")
        self.assertEqual(self.bot.memory[-1]["intent"], "registration")

    def test_fallback(self):
        reply = self.bot.get_response("order pepperoni pizza")
        self.assertIn("Sorry, I didn't understand", reply)
        self.assertIn("Confidence: 0.0%", reply)

    def test_confidence_is_shown(self):
        self.assertIn("(Confidence: 100.0%)", self.bot.get_response("gpa"))


class TestSpelling(unittest.TestCase):
    """Spelling tolerance and the recursive edit distance."""

    def test_edit_distance_known_values(self):
        self.assertEqual(edit_distance("kitten", "sitting"), 3)
        self.assertEqual(edit_distance("", "abc"), 3)
        self.assertEqual(edit_distance("same", "same"), 0)

    def test_similarity_range(self):
        self.assertEqual(similarity("", ""), 1.0)
        self.assertAlmostEqual(similarity("abcd", "abce"), 0.75)

    def test_misspelled_keyword_still_matches(self):
        self.assertIn("Student Portal", UniversityChatbot().get_response("course regstration"))

    def test_short_words_are_not_fuzzy_matched(self):
        # "hi" must not be treated as a typo of "id" or similar short keywords.
        bot = UniversityChatbot()
        self.assertEqual(bot.match_score("hu", "hi"), 0.0)


class TestInvalidInput(unittest.TestCase):
    """Unusual and invalid input must give a clear message, never a crash."""

    def setUp(self):
        self.bot = UniversityChatbot()

    def test_empty_and_blank_input(self):
        self.assertIn("valid question", self.bot.get_response(""))
        self.assertIn("valid question", self.bot.get_response("   "))

    def test_punctuation_only(self):
        self.assertIn("valid question", self.bot.get_response("?!..."))

    def test_numbers_only(self):
        self.assertIn("not just numbers", self.bot.get_response("12345"))

    def test_non_string_input(self):
        self.assertIn("valid question", self.bot.get_response(None))
        self.assertIn("valid question", self.bot.get_response(42))

    def test_invalid_role(self):
        with self.assertRaises(ValueError):
            self.bot.set_role("admin")
        self.assertIn("Invalid role", self.bot.get_response("role teacher"))

    def test_invalid_memory_limit(self):
        with self.assertRaises(ValueError):
            UniversityChatbot(memory_limit=0)


class TestMemory(unittest.TestCase):
    """Conversation memory and saving it to a file."""

    def test_memory_keeps_last_n_turns(self):
        bot = UniversityChatbot(memory_limit=2)
        for question in ["hi", "gpa", "bye"]:
            bot.get_response(question)
        self.assertEqual([m["intent"] for m in bot.memory], ["gpa", "goodbye"])

    def test_history_command(self):
        bot = UniversityChatbot()
        self.assertEqual(bot.get_response("history"), "Empty history.")
        bot.get_response("gpa")
        self.assertIn("1. gpa -> gpa", bot.get_response("history"))

    def test_save_history_writes_file(self):
        bot = UniversityChatbot()
        bot.get_response("tuition fees")
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "history.txt")
            self.assertIn("saved", bot.save_history(path))
            with open(path, encoding="utf-8") as file:
                self.assertIn("tuition fees -> tuition", file.read())

    def test_save_history_bad_folder(self):
        bot = UniversityChatbot()
        reply = bot.save_history(os.path.join("no_such_folder", "x", "history.txt"))
        self.assertIn("Could not save history", reply)


class TestEvaluation(unittest.TestCase):
    """Loading test questions from a file and the accuracy report."""

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            load_test_questions("does_not_exist.csv")

    def test_bad_rows_are_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "q.csv")
            with open(path, "w", encoding="utf-8") as file:
                file.write("question,role,expected_intent\n"
                           "gpa,current,gpa\n"
                           ",current,gpa\n"           # empty question
                           "hello,teacher,greeting\n"  # unknown role
                           "hello,all,no_such_intent\n")
            rows, skipped = load_test_questions(path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(skipped, 3)

    def test_wrong_header(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "q.csv")
            with open(path, "w", encoding="utf-8") as file:
                file.write("a,b,c\n1,2,3\n")
            with self.assertRaises(ValueError):
                load_test_questions(path)

    def test_empty_sample_list(self):
        with self.assertRaises(ValueError):
            evaluate_accuracy([])

    def test_sample_file_accuracy(self):
        rows, skipped = load_test_questions(DEFAULT_QUESTIONS_FILE)
        self.assertEqual(skipped, 0)
        self.assertGreaterEqual(evaluate_accuracy(rows)["accuracy"], 85.0)


if __name__ == "__main__":
    unittest.main()
