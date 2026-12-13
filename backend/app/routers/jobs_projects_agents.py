import json
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..agents.orchestrator import orchestrator
from ..database import get_db
from ..models import (
    Achievement,
    ActivityLog,
    InterviewSession,
    JobApplication,
    JobListing,
    MentorConversation,
    MentorSession,
    ProjectIdea,
    ResumeAnalysis,
    Roadmap,
    SavedJob,
    Skill,
    User,
)
from ..security import get_current_user
from ..services.career_engine import build_skill_graph, compute_career_recommendations, compute_digital_twin
from ..services.gamification import BADGE_DEFINITIONS, record_activity
from ..services.jobs_service import fetch_live_jobs
from ..services.ollama_client import ollama_client
from ..services.project_service import generate_project_blueprint

router = APIRouter(prefix="/api", tags=["Jobs, Projects, Analytics & Agents"])


class ProjectGenerateReq(BaseModel):
    target_role: str = "Software Developer"
    difficulty: str = "Intermediate"
    preferred_tech: list[str] = []


class ProjectPortfolioReq(BaseModel):
    github_link: str = ""
    status: str = "In Progress"


class ApplicationCreateReq(BaseModel):
    job_listing_id: int | None = None
    company: str
    role: str
    status: str = "Applied"
    applied_date: str = ""
    interview_date: str = ""
    follow_up_date: str = ""
    apply_url: str = ""
    notes: str = ""


class ApplicationUpdateReq(BaseModel):
    status: str | None = None
    interview_date: str | None = None
    follow_up_date: str | None = None
    notes: str | None = None


class MentorAskReq(BaseModel):
    message: str
    session_id: int | None = None


# ---- MODULE 7 & 9: DIGITAL TWIN, CAREER RECOMMENDATIONS, SKILL GRAPH ----

@router.get("/career/digital-twin")
def get_digital_twin(
    snapshot: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return compute_digital_twin(db, current_user, save_snapshot=snapshot)


@router.get("/career/recommendations")
def get_career_recommendations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    skills = [
        {"name": s.name, "category": s.category, "proficiency": s.proficiency}
        for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()
    ]
    target_role = current_user.profile.target_role if current_user.profile else "Software Developer"
    return compute_career_recommendations(skills, target_role)


@router.get("/career/skill-graph")
def get_skill_graph(
    target_role: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    skills = [
        {"name": s.name, "category": s.category, "proficiency": s.proficiency}
        for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()
    ]
    role = target_role or (current_user.profile.target_role if current_user.profile else "Software Developer")
    return build_skill_graph(skills, role)


# ---- MODULE 8: AI PROJECT GENERATOR ----

@router.post("/projects/generate")
async def create_project_idea(
    payload: ProjectGenerateReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    skills = [s.name for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()]
    bp = await generate_project_blueprint(skills, payload.target_role, payload.difficulty, payload.preferred_tech)
    proj = ProjectIdea(
        user_id=current_user.id,
        title=bp["title"],
        difficulty=bp["difficulty"],
        category=bp["category"],
        problem_statement=bp["problem_statement"],
        objectives_json=json.dumps(bp["objectives"]),
        tech_stack_json=json.dumps(bp["tech_stack"]),
        modules_json=json.dumps(bp["modules"]),
        roadmap_json=json.dumps(bp["roadmap"]),
        expected_output=bp["expected_output"],
        github_readme=bp["github_readme"],
        enhancements_json=json.dumps(bp["enhancements"]),
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)
    record_activity(db, current_user, "project", f"Generated Project Blueprint: {proj.title}", xp_earned=30, badge_code="PROJECT_BUILDER")
    return {"id": proj.id, **bp, "is_saved_to_portfolio": proj.is_saved_to_portfolio, "status": proj.status}


@router.get("/projects")
def list_projects(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(ProjectIdea).filter(ProjectIdea.user_id == current_user.id).order_by(ProjectIdea.created_at.desc()).all()
    return [
        {
            "id": p.id,
            "title": p.title,
            "difficulty": p.difficulty,
            "category": p.category,
            "problem_statement": p.problem_statement,
            "objectives": json.loads(p.objectives_json or "[]"),
            "tech_stack": json.loads(p.tech_stack_json or "[]"),
            "modules": json.loads(p.modules_json or "[]"),
            "roadmap": json.loads(p.roadmap_json or "[]"),
            "expected_output": p.expected_output,
            "github_readme": p.github_readme,
            "enhancements": json.loads(p.enhancements_json or "[]"),
            "is_saved_to_portfolio": p.is_saved_to_portfolio,
            "github_link": p.github_link,
            "status": p.status,
        }
        for p in rows
    ]


@router.patch("/projects/{project_id}/portfolio")
def save_project_to_portfolio(
    project_id: int,
    payload: ProjectPortfolioReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = db.query(ProjectIdea).filter(ProjectIdea.id == project_id, ProjectIdea.user_id == current_user.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    proj.is_saved_to_portfolio = True
    proj.github_link = payload.github_link
    proj.status = payload.status
    db.commit()
    return {"saved": True, "id": proj.id}


# ---- MODULE 10 & SMART APPLICATION TRACKER ----

@router.get("/jobs/live")
async def get_live_jobs(
    refresh: bool = Query(False),
    location: str = Query(""),
    work_mode: str = Query(""),
    job_type: str = Query(""),
    search: str = Query(""),
    india_priority: bool = Query(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    meta = await fetch_live_jobs(db, force_refresh=refresh)
    rows = db.query(JobListing).order_by(JobListing.is_indian_hub.desc(), JobListing.retrieved_at.desc()).all()
    saved_ids = {s.job_listing_id for s in db.query(SavedJob).filter(SavedJob.user_id == current_user.id).all()}

    results = []
    for j in rows:
        if location and location.lower() not in j.location.lower():
            continue
        if work_mode and work_mode.lower() not in j.work_mode.lower():
            continue
        if job_type and job_type.lower() not in j.job_type.lower():
            continue
        if search:
            hay = f"{j.title} {j.company} {j.description} {j.skills_json}".lower()
            if search.lower() not in hay:
                continue
        results.append({
            "id": j.id,
            "title": j.title,
            "company": j.company,
            "location": j.location,
            "work_mode": j.work_mode,
            "job_type": j.job_type,
            "source_name": j.source_name,
            "source_type": j.source_type,
            "apply_url": j.apply_url,
            "description": j.description,
            "skills": json.loads(j.skills_json or "[]"),
            "eligibility": j.eligibility,
            "is_indian_hub": j.is_indian_hub,
            "retrieved_at": j.retrieved_at.isoformat() if j.retrieved_at else "",
            "freshness_status": j.freshness_status,
            "is_saved": j.id in saved_ids,
        })
    if india_priority:
        results.sort(key=lambda x: (1 if x["is_indian_hub"] else 0, 1 if x["source_type"] == "live" else 0), reverse=True)
    return {"meta": meta, "jobs": results[:50]}


@router.post("/jobs/{job_id}/save")
def toggle_save_job(job_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = db.query(JobListing).filter(JobListing.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    existing = db.query(SavedJob).filter(SavedJob.user_id == current_user.id, SavedJob.job_listing_id == job_id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False}
    db.add(SavedJob(user_id=current_user.id, job_listing_id=job_id))
    db.commit()
    record_activity(db, current_user, "job_save", f"Saved opportunity: {job.title}", xp_earned=10, badge_code="JOB_HUNTER")
    return {"saved": True}


@router.get("/applications")
def list_applications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(JobApplication).filter(JobApplication.user_id == current_user.id).order_by(JobApplication.updated_at.desc()).all()
    return [
        {
            "id": a.id,
            "company": a.company,
            "role": a.role,
            "status": a.status,
            "applied_date": a.applied_date,
            "interview_date": a.interview_date,
            "follow_up_date": a.follow_up_date,
            "apply_url": a.apply_url,
            "notes": a.notes,
        }
        for a in rows
    ]


@router.post("/applications")
def create_application(
    payload: ApplicationCreateReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_row = JobApplication(
        user_id=current_user.id,
        job_listing_id=payload.job_listing_id,
        company=payload.company,
        role=payload.role,
        status=payload.status,
        applied_date=payload.applied_date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        interview_date=payload.interview_date,
        follow_up_date=payload.follow_up_date,
        apply_url=payload.apply_url,
        notes=payload.notes,
    )
    db.add(app_row)
    db.commit()
    db.refresh(app_row)
    record_activity(db, current_user, "application", f"Tracked application: {payload.role} @ {payload.company}", xp_earned=20, badge_code="JOB_HUNTER")
    return {"id": app_row.id, "status": app_row.status}


@router.patch("/applications/{app_id}")
def update_application(
    app_id: int,
    payload: ApplicationUpdateReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = db.query(JobApplication).filter(JobApplication.id == app_id, JobApplication.user_id == current_user.id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
    for k in ["status", "interview_date", "follow_up_date", "notes"]:
        val = getattr(payload, k)
        if val is not None:
            setattr(row, k, val)
    db.commit()
    return {"updated": True}


@router.delete("/applications/{app_id}")
def delete_application(app_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.query(JobApplication).filter(JobApplication.id == app_id, JobApplication.user_id == current_user.id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(row)
    db.commit()
    return {"deleted": True}


# ---- MODULE 12 & 13: GAMIFICATION, ANALYTICS, WEEKLY REPORT ----

@router.get("/gamification")
def get_gamification(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    unlocked = db.query(Achievement).filter(Achievement.user_id == current_user.id).all()
    unlocked_codes = {a.badge_code for a in unlocked}
    all_badges = [
        {
            "badge_code": code,
            "title": meta[0],
            "description": meta[1],
            "category": meta[2],
            "xp_reward": meta[3],
            "unlocked": code in unlocked_codes,
        }
        for code, meta in BADGE_DEFINITIONS.items()
    ]
    leaders = db.query(User).order_by(User.xp_points.desc()).limit(10).all()
    level = (current_user.xp_points // 250) + 1
    return {
        "xp_points": current_user.xp_points,
        "level": level,
        "next_level_xp": level * 250,
        "streak_days": current_user.streak_days,
        "badges": all_badges,
        "leaderboard": [
            {
                "rank": idx + 1,
                "name": u.full_name,
                "xp_points": u.xp_points,
                "streak_days": u.streak_days,
                "is_current_user": u.id == current_user.id,
            }
            for idx, u in enumerate(leaders)
        ],
    }


@router.get("/analytics/overview")
def get_analytics_overview(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    twin = compute_digital_twin(db, current_user, save_snapshot=False)
    resumes = db.query(ResumeAnalysis).filter(ResumeAnalysis.user_id == current_user.id).order_by(ResumeAnalysis.created_at.asc()).all()
    interviews = db.query(InterviewSession).filter(InterviewSession.user_id == current_user.id, InterviewSession.status == "completed").order_by(InterviewSession.started_at.asc()).all()
    roadmaps = db.query(Roadmap).filter(Roadmap.user_id == current_user.id).all()
    apps = db.query(JobApplication).filter(JobApplication.user_id == current_user.id).all()
    logs = db.query(ActivityLog).filter(ActivityLog.user_id == current_user.id).order_by(ActivityLog.created_at.desc()).limit(35).all()

    # 7-day learning activity heatmap/bar
    now = datetime.now(timezone.utc).date()
    daily_activity = []
    for d in range(6, -1, -1):
        day_date = now - timedelta(days=d)
        day_str = day_date.strftime("%Y-%m-%d")
        day_logs = [l for l in logs if l.created_at.strftime("%Y-%m-%d") == day_str]
        daily_activity.append({
            "day": day_date.strftime("%a"),
            "date": day_str,
            "xp": sum(l.xp_earned for l in day_logs),
            "actions": len(day_logs),
        })

    app_funnel: dict[str, int] = {"Saved": 0, "Applied": 0, "Interview": 0, "Offer": 0}
    for a in apps:
        app_funnel[a.status] = app_funnel.get(a.status, 0) + 1

    weekly_report = {
        "period": f"{(now - timedelta(days=6)).strftime('%b %d')} – {now.strftime('%b %d, %Y')}",
        "total_xp_week": sum(d["xp"] for d in daily_activity),
        "actions_completed": sum(d["actions"] for d in daily_activity),
        "avg_interview_score": round(sum(i.overall_score for i in interviews) / len(interviews), 1) if interviews else 0.0,
        "roadmap_completion_pct": round(sum(r.completion_pct for r in roadmaps) / len(roadmaps), 1) if roadmaps else 0.0,
        "strengths": twin["strengths"],
        "remaining_weaknesses": twin["weaknesses"],
        "next_action": twin["suggestions"][0] if twin["suggestions"] else "Keep executing your daily roadmap tasks.",
    }

    return {
        "digital_twin": twin,
        "resume_trends": [{"date": r.created_at.strftime("%b %d"), "ats": r.estimated_ats_score, "quality": r.quality_score} for r in resumes],
        "interview_trends": [{"date": i.started_at.strftime("%b %d"), "overall": i.overall_score, "comm": i.communication_score} for i in interviews],
        "daily_activity": daily_activity,
        "application_funnel": [{"stage": k, "count": v} for k, v in app_funnel.items()],
        "weekly_report": weekly_report,
        "recent_logs": [
            {"id": l.id, "type": l.activity_type, "title": l.title, "xp": l.xp_earned, "date": l.created_at.strftime("%b %d, %H:%M")}
            for l in logs[:12]
        ],
    }


# ---- MODULE 14: AGENTIC AI CAREER MENTOR & OLLAMA STATUS ----

@router.get("/ai/status")
async def ai_engine_status():
    return await ollama_client.get_status()


def _serialize_mentor_msg(m: MentorConversation) -> dict:
    return {
        "id": m.id,
        "session_id": m.session_id,
        "role": m.role,
        "message": m.message,
        "agent_trace": json.loads(m.agent_trace_json or "[]"),
        "used_ollama": m.used_ollama,
        "created_at": m.created_at.isoformat(),
    }


@router.get("/mentor/sessions")
def list_mentor_sessions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = (
        db.query(MentorSession)
        .filter(MentorSession.user_id == current_user.id)
        .order_by(MentorSession.updated_at.desc(), MentorSession.id.desc())
        .limit(40)
        .all()
    )
    out = []
    for s in sessions:
        msgs = (
            db.query(MentorConversation)
            .filter(MentorConversation.session_id == s.id)
            .order_by(MentorConversation.created_at.asc(), MentorConversation.id.asc())
            .all()
        )
        last_msg = msgs[-1].message if msgs else ""
        out.append({
            "id": s.id,
            "title": s.title,
            "preview": (last_msg[:75] + "...") if len(last_msg) > 78 else last_msg,
            "message_count": len(msgs),
            "created_at": s.created_at.isoformat() if s.created_at else "",
            "updated_at": s.updated_at.isoformat() if s.updated_at else "",
        })
    return out


@router.get("/mentor/sessions/{session_id}")
def get_mentor_session(session_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sess = db.query(MentorSession).filter(MentorSession.id == session_id, MentorSession.user_id == current_user.id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Chat session not found")
    msgs = (
        db.query(MentorConversation)
        .filter(MentorConversation.session_id == sess.id)
        .order_by(MentorConversation.created_at.asc(), MentorConversation.id.asc())
        .all()
    )
    return {
        "id": sess.id,
        "title": sess.title,
        "updated_at": sess.updated_at.isoformat() if sess.updated_at else "",
        "messages": [_serialize_mentor_msg(m) for m in msgs],
    }


@router.delete("/mentor/sessions/{session_id}")
def delete_mentor_session(session_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sess = db.query(MentorSession).filter(MentorSession.id == session_id, MentorSession.user_id == current_user.id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Chat session not found")
    db.delete(sess)
    db.commit()
    return {"deleted": True, "id": session_id}


@router.get("/mentor/history")
def mentor_history(
    session_id: int | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(MentorConversation).filter(MentorConversation.user_id == current_user.id)
    if session_id is not None:
        q = q.filter(MentorConversation.session_id == session_id)
    msgs = q.order_by(MentorConversation.created_at.asc(), MentorConversation.id.asc()).limit(40).all()
    return [_serialize_mentor_msg(m) for m in msgs]


@router.post("/mentor/ask")
async def ask_agentic_mentor(
    payload: MentorAskReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    clean_msg = payload.message.strip()
    if not clean_msg:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    if payload.session_id is not None:
        sess = db.query(MentorSession).filter(MentorSession.id == payload.session_id, MentorSession.user_id == current_user.id).first()
        if not sess:
            raise HTTPException(status_code=404, detail="Chat session not found")
        sess.updated_at = datetime.now(timezone.utc)
    else:
        title = (clean_msg[:57] + "...") if len(clean_msg) > 60 else clean_msg
        sess = MentorSession(user_id=current_user.id, title=title)
        db.add(sess)
        db.flush()

    db.add(MentorConversation(user_id=current_user.id, session_id=sess.id, role="user", message=clean_msg))
    db.commit()

    result = await orchestrator.handle_query(db, current_user, clean_msg)

    db.add(
        MentorConversation(
            user_id=current_user.id,
            session_id=sess.id,
            role="assistant",
            message=result["reply"],
            agent_trace_json=json.dumps(result["agent_trace"]),
            used_ollama=result["used_ollama"],
        )
    )
    sess.updated_at = datetime.now(timezone.utc)
    db.commit()
    record_activity(db, current_user, "mentor", "Consulted Agentic AI Career Mentor", xp_earned=10)
    return {**result, "session_id": sess.id, "session_title": sess.title}

