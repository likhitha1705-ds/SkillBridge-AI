from .knowledge_base import LEARNING_RESOURCES, ROLE_PROFILES


def generate_personalized_roadmap(
    target_role: str,
    duration_days: int,
    owned_skills: list[str],
) -> dict:
    """Generate a structured 30, 60, or 90-day adaptive learning roadmap."""
    if duration_days not in (30, 60, 90):
        duration_days = 30

    role_meta = ROLE_PROFILES.get(target_role, ROLE_PROFILES["Software Developer"])
    ordered_skills = role_meta["core_skills"] + role_meta["bonus_skills"]
    missing = [s for s in ordered_skills if s not in owned_skills]
    focus_queue = missing + [s for s in ordered_skills if s in owned_skills]

    total_weeks = duration_days // 7
    tasks = []
    milestones = []
    resources_collected = []
    seen_urls = set()

    for skill in focus_queue[:6]:
        for res in LEARNING_RESOURCES.get(skill, []):
            if res["url"] not in seen_urls:
                seen_urls.add(res["url"])
                resources_collected.append({**res, "skill": skill})

    for day in range(1, duration_days + 1):
        week = ((day - 1) // 7) + 1
        skill = focus_queue[(day - 1) % len(focus_queue)]
        is_missing = skill in missing

        if day % 7 == 0:
            task_title = f"Week {week} Checkpoint: Build & review mini-deliverable on {skill}"
            task_type = "milestone_review"
            est_mins = 90
        elif day % 5 == 0:
            task_title = f"Practice assessment & debugging drills in {skill}"
            task_type = "practice"
            est_mins = 60
        else:
            mode = "Learn fundamentals & syntax" if is_missing else "Deepen mastery & interview patterns"
            task_title = f"{mode}: {skill}"
            task_type = "study"
            est_mins = 50 if duration_days == 90 else 65

        skill_res = LEARNING_RESOURCES.get(skill, [])
        tasks.append({
            "id": f"day-{day}",
            "day": day,
            "week": week,
            "skill": skill,
            "priority": "Gap Fix" if is_missing else "Reinforce",
            "title": task_title,
            "task_type": task_type,
            "estimated_minutes": est_mins,
            "completed": False,
            "resource": skill_res[0] if skill_res else None,
        })

    for w in range(1, total_weeks + 1):
        w_skills = list(dict.fromkeys(t["skill"] for t in tasks if t["week"] == w))
        milestones.append({
            "week": w,
            "title": f"Week {w}: {', '.join(w_skills[:2])} Mastery",
            "deliverable": f"Complete {w_skills[0]} practice set and push 1 documented commit to GitHub.",
            "skills": w_skills,
        })

    adaptive_note = (
        f"Prioritizing {len(missing)} missing skills ({', '.join(missing[:3])}) ahead of reinforcement topics."
        if missing
        else f"You already cover the core skills for {target_role}; roadmap focuses on advanced depth, projects, and interview speed."
    )

    return {
        "title": f"{duration_days}-Day {target_role} Accelerator",
        "target_role": target_role,
        "duration_days": duration_days,
        "adaptive_note": adaptive_note,
        "tasks": tasks,
        "milestones": milestones,
        "resources": resources_collected,
    }

