"""evaluation.py: accuracy report, speed benchmark, and plots for the University Chatbot.

Run it directly to produce the full report:
    python evaluation.py
"""

import csv
import os
import time

from chatbot import UniversityChatbot, VALID_ROLES
from intents_data import INTENTS

DEFAULT_QUESTIONS_FILE = "sample_questions.csv"
RESULTS_DIR = "results"
REQUIRED_COLUMNS = ("question", "role", "expected_intent")


def load_test_questions(path):
    """Read (question, role, expected_intent) rows from a CSV file.

    Raises FileNotFoundError with a clear message if the file is missing, and
    ValueError if the header is wrong. Rows with an empty question, an unknown
    role, or an unknown intent are skipped and counted.
    Returns (rows, skipped).
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Test question file not found: {path}")

    rows, skipped = [], 0
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or any(c not in reader.fieldnames for c in REQUIRED_COLUMNS):
            raise ValueError(f"{path} must have the columns: {', '.join(REQUIRED_COLUMNS)}")
        for row in reader:
            question = (row.get("question") or "").strip()
            role = (row.get("role") or "").strip().lower()
            expected = (row.get("expected_intent") or "").strip()
            if not question or role not in VALID_ROLES + ("all",) or expected not in INTENTS:
                skipped += 1
                continue
            rows.append((question, role, expected))
    return rows, skipped


def evaluate_accuracy(samples):
    """Ask the bot every sample question and measure how many get the expected intent.

    Returns a dict with overall accuracy, accuracy per role, and the list of misses.
    """
    if not samples:
        raise ValueError("No test questions to evaluate.")

    per_role = {}   # role -> [correct, total]
    misses = []
    for question, role, expected in samples:
        # A fresh bot per question, so earlier questions cannot affect the result.
        bot = UniversityChatbot(role=role if role != "all" else None)
        bot.get_response(question)
        got = bot.memory[-1]["intent"] if bot.memory else "none"
        counts = per_role.setdefault(role, [0, 0])
        counts[1] += 1
        if got == expected:
            counts[0] += 1
        else:
            misses.append((question, expected, got))

    correct = sum(c for c, _ in per_role.values())
    return {
        "correct": correct,
        "total": len(samples),
        "accuracy": correct / len(samples) * 100,
        "per_role": {r: c / t * 100 for r, (c, t) in per_role.items()},
        "misses": misses,
    }


def make_synthetic_intents(count):
    """Build `count` intents by repeating the real ones under new names (for benchmarking)."""
    real = list(INTENTS.values())
    return {f"intent_{i}": real[i % len(real)] for i in range(count)}


def time_responses(bot, question, repeats):
    """Return the average time in milliseconds for one reply to `question`."""
    start = time.perf_counter()
    for _ in range(repeats):
        bot.get_response(question)
    return (time.perf_counter() - start) / repeats * 1000


def benchmark(intent_counts=(30, 60, 120, 240, 480), word_counts=(2, 4, 8, 16, 32), repeats=50):
    """Measure average reply time as the number of intents and the message length grow.

    Returns two lists of (size, milliseconds) pairs.
    """
    question = "how do i register my courses"
    by_intents = []
    for count in intent_counts:
        bot = UniversityChatbot(role="current", intents=make_synthetic_intents(count))
        by_intents.append((count, time_responses(bot, question, repeats)))

    words = "please tell me about registration fees exams and the library".split()
    by_words = []
    bot = UniversityChatbot(role="current")
    for count in word_counts:
        message = " ".join(words[i % len(words)] for i in range(count))
        by_words.append((count, time_responses(bot, message, repeats)))
    return by_intents, by_words


def plot_results(report, by_intents, by_words, out_dir=RESULTS_DIR):
    """Save an accuracy bar chart and a benchmark line chart as PNG files.

    Returns the list of files written, or an empty list if matplotlib is not installed.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")  # draw to files, no window needed
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed, so no plots were made (pip install matplotlib).")
        return []

    os.makedirs(out_dir, exist_ok=True)
    order = [r for r in ("new", "current", "graduate", "all") if r in report["per_role"]]
    values = [report["per_role"][r] for r in order]

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(order, values, color="#3b6ea5")
    ax.bar_label(bars, fmt="%.0f%%")
    ax.set_ylim(0, 110)
    ax.set_ylabel("Accuracy (%)")
    ax.set_title(f"Accuracy by role (overall {report['accuracy']:.1f}%)")
    fig.tight_layout()
    accuracy_file = os.path.join(out_dir, "accuracy_by_role.png")
    fig.savefig(accuracy_file, dpi=150)
    plt.close(fig)

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    left.plot(*zip(*by_intents), marker="o", color="#3b6ea5")
    left.set_xlabel("Number of intents")
    left.set_ylabel("Average reply time (ms)")
    left.set_title("Reply time vs number of intents")
    right.plot(*zip(*by_words), marker="o", color="#c0504d")
    right.set_xlabel("Words in the message")
    right.set_ylabel("Average reply time (ms)")
    right.set_title("Reply time vs message length")
    fig.tight_layout()
    benchmark_file = os.path.join(out_dir, "benchmark.png")
    fig.savefig(benchmark_file, dpi=150)
    plt.close(fig)
    return [accuracy_file, benchmark_file]


def print_report(report):
    """Print the accuracy report in a readable form."""
    print(f"Accuracy Report: {report['correct']}/{report['total']} ({report['accuracy']:.1f}%)")
    for role, acc in report["per_role"].items():
        print(f"  {role:<9} {acc:5.1f}%")
    for question, expected, got in report["misses"]:
        print(f"  MISS: '{question}' -> {got} (expected {expected})")


def run_evaluation(path=DEFAULT_QUESTIONS_FILE):
    """Load the questions, print the accuracy report, and return it (None on error)."""
    try:
        samples, skipped = load_test_questions(path)
        report = evaluate_accuracy(samples)
    except (FileNotFoundError, ValueError) as error:
        print(f"Evaluation failed: {error}")
        return None
    if skipped:
        print(f"Skipped {skipped} invalid row(s) in {path}.")
    print_report(report)
    return report


def main():
    """Run the accuracy report, the benchmark, and save the plots."""
    report = run_evaluation()
    if report is None:
        return
    print("\nBenchmark (average reply time):")
    by_intents, by_words = benchmark()
    for count, ms in by_intents:
        print(f"  {count:>4} intents: {ms:.3f} ms")
    for count, ms in by_words:
        print(f"  {count:>4} words:   {ms:.3f} ms")
    for path in plot_results(report, by_intents, by_words):
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
