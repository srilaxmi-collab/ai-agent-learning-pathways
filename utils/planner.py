"""planner.py — turns a roadmap into a concrete weekly study schedule."""

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def generate_weekly_plan(roadmap: dict, days_per_week: int = 5, hours_per_session: float = 1.0):
    """
    Distribute the roadmap's milestones/courses across a weekly calendar.

    Returns a list of week dicts:
        [{"week": 1, "phase": ..., "sessions": [{"day": "Monday", "task": "...", "hours": 1.0}, ...]}, ...]
    """
    study_days = DAYS[:min(days_per_week, 7)]
    weeks_out = []

    week_counter = 1
    for milestone in roadmap["milestones"]:
        weeks_range = milestone["weeks"]
        try:
            start, end = weeks_range.split("-")
            n_weeks = int(end) - int(start) + 1
        except (ValueError, AttributeError):
            n_weeks = 1

        courses = milestone.get("courses", [])
        tasks_pool = []
        if courses:
            for c in courses:
                tasks_pool.append(f"Study: {c['title']} ({c['provider']})")
        else:
            tasks_pool.append(f"Deep work: {milestone['phase']}")
        tasks_pool.append(f"Review & practice: {milestone['phase']}")
        tasks_pool.append(f"Mini-project applying: {', '.join(milestone['topics'])}")

        for _ in range(n_weeks):
            sessions = []
            for i, day in enumerate(study_days):
                task = tasks_pool[i % len(tasks_pool)]
                sessions.append({"day": day, "task": task, "hours": hours_per_session})
            weeks_out.append({
                "week": week_counter,
                "phase": milestone["phase"],
                "outcome": milestone["outcome"],
                "sessions": sessions,
            })
            week_counter += 1

    return weeks_out
