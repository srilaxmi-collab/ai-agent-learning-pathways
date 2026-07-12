"""roadmap.py — builds a personalized learning roadmap from templates + courses."""

import json
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _load_json(name):
    with open(os.path.join(DATA_DIR, name), "r") as f:
        return json.load(f)


def load_roadmap_templates():
    return _load_json("roadmap_templates.json")


def load_courses():
    return _load_json("courses.json")


def generate_roadmap(level: str, hours_per_week: int = 5, focus_topics: list | None = None):
    """
    Build a personalized roadmap.

    Args:
        level: "Beginner" | "Intermediate" | "Advanced"
        hours_per_week: used to lightly adjust estimated completion time
        focus_topics: optional list of topic names to emphasize (adds extra courses)

    Returns:
        dict roadmap with milestones, each carrying recommended courses.
    """
    templates = load_roadmap_templates()
    courses = load_courses()

    template = templates.get(level, templates["Beginner"])
    base_weeks = template["duration_weeks"]

    # Adjust duration for study intensity (baseline assumes ~6 hrs/week)
    intensity_factor = max(0.5, min(2.0, 6 / max(hours_per_week, 1)))
    adjusted_weeks = round(base_weeks * intensity_factor)

    milestones = []
    for m in template["milestones"]:
        topic_courses = []
        for topic in m["topics"]:
            topic_courses.extend(courses.get(topic, [])[:2])  # top 2 per topic
        milestones.append({
            "phase": m["phase"],
            "weeks": m["weeks"],
            "topics": m["topics"],
            "outcome": m["outcome"],
            "courses": topic_courses,
        })

    if focus_topics:
        extra = []
        for topic in focus_topics:
            extra.extend(courses.get(topic, [])[:1])
        if extra:
            milestones.append({
                "phase": "Bonus Focus Area",
                "weeks": "Ongoing",
                "topics": focus_topics,
                "outcome": "Deepen expertise in your chosen focus area(s)",
                "courses": extra,
            })

    return {
        "level": level,
        "goal": template["goal"],
        "duration_weeks": adjusted_weeks,
        "hours_per_week": hours_per_week,
        "milestones": milestones,
    }


def suggest_level_from_quiz(score: int, total: int) -> str:
    if total == 0:
        return "Beginner"
    pct = score / total
    if pct >= 0.75:
        return "Advanced"
    elif pct >= 0.4:
        return "Intermediate"
    return "Beginner"
