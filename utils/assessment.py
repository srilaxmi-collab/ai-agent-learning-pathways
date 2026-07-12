"""assessment.py — skill assessment quiz loading & scoring."""

import json
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def load_quiz_questions():
    with open(os.path.join(DATA_DIR, "quiz_questions.json"), "r") as f:
        return json.load(f)


def score_quiz(questions: list, answers: dict) -> dict:
    """
    Args:
        questions: list of question dicts (from load_quiz_questions)
        answers: dict mapping question id (int or str) -> selected option (str)

    Returns:
        dict with total, correct, percentage, and per-topic breakdown
    """
    total = len(questions)
    correct = 0
    topic_stats = {}

    for q in questions:
        qid = q["id"]
        selected = answers.get(qid) or answers.get(str(qid))
        topic = q["topic"]
        topic_stats.setdefault(topic, {"correct": 0, "total": 0})
        topic_stats[topic]["total"] += 1
        if selected == q["answer"]:
            correct += 1
            topic_stats[topic]["correct"] += 1

    pct = round((correct / total) * 100, 1) if total else 0.0

    return {
        "total": total,
        "correct": correct,
        "percentage": pct,
        "topic_breakdown": topic_stats,
    }
