import json
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from ..models import Achievement, ActivityLog, Notification, User

BADGE_DEFINITIONS = {
    "FIRST_LOGIN": ("Neural Link Activated", "Joined SkillBridge AI Career Command Center", "Onboarding", 50),
    "RESUME_SCANNED": ("Resume Intelligence Unlocked", "Analyzed your first resume with AI extraction", "Resume", 80),
    "ROADMAP_ARCHITECT": ("Pathfinder Architect", "Generated an adaptive career learning roadmap", "Learning", 75),
    "INTERVIEW_READY": ("Mock Interview Survivor", "Completed an AI Mock Interview session", "Interview", 100),
    "PROJECT_BUILDER": ("Blueprint Creator", "Generated & saved a portfolio project blueprint", "Projects", 70),
    "JOB_HUNTER": ("Opportunity Tracker", "Tracked or saved a real placement opportunity", "Jobs", 60),
}


def record_activity(
    db: Session,
    user: User,
    activity_type: str,
    title: str,
    xp_earned: int = 15,
    score: float | None = None,
    metadata: dict | None = None,
    badge_code: str | None = None,
) -> dict:
    """Award XP, update daily streak, log activity, and unlock achievement badges if earned."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if user.last_active_date != today:
        if user.last_active_date:
            try:
                prev = datetime.strptime(user.last_active_date, "%Y-%m-%d").date()
                curr = datetime.strptime(today, "%Y-%m-%d").date()
                if (curr - prev).days == 1:
                    user.streak_days += 1
                elif (curr - prev).days > 1:
                    user.streak_days = 1
            except ValueError:
                user.streak_days = max(1, user.streak_days)
        user.last_active_date = today

    user.xp_points += xp_earned
    log = ActivityLog(
        user_id=user.id,
        activity_type=activity_type,
        title=title,
        xp_earned=xp_earned,
        score=score,
        metadata_json=json.dumps(metadata or {}),
    )
    db.add(log)

    unlocked_badge = None
    if badge_code and badge_code in BADGE_DEFINITIONS:
        existing = (
            db.query(Achievement)
            .filter(Achievement.user_id == user.id, Achievement.badge_code == badge_code)
            .first()
        )
        if not existing:
            b_title, b_desc, b_cat, b_xp = BADGE_DEFINITIONS[badge_code]
            ach = Achievement(
                user_id=user.id,
                badge_code=badge_code,
                title=b_title,
                description=b_desc,
                category=b_cat,
                xp_reward=b_xp,
            )
            user.xp_points += b_xp
            db.add(ach)
            db.add(
                Notification(
                    user_id=user.id,
                    title=f"Badge Unlocked: {b_title}",
                    message=f"{b_desc} (+{b_xp} XP bonus)",
                    category="achievement",
                )
            )
            unlocked_badge = b_title

    db.commit()
    return {"xp_points": user.xp_points, "streak_days": user.streak_days, "unlocked_badge": unlocked_badge}

