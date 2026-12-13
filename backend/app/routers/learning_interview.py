import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import (
    InterviewAnswer,
    InterviewSession,
    Roadmap,
    Skill,
    User,
)
from ..security import get_current_user
from ..services.gamification import record_activity
from ..services.interview_service import QUESTION_BANK, evaluate_interview_answer, get_questions_for_session
from ..services.knowledge_base import LEARNING_RESOURCES
from ..services.roadmap_service import generate_personalized_roadmap

router = APIRouter(prefix="/api", tags=["Roadmap & Interview"])


class RoadmapGenerateReq(BaseModel):
    target_role: str = "Software Developer"
    duration_days: int = 30


class TaskToggleReq(BaseModel):
    task_id: str
    completed: bool


class InterviewStartReq(BaseModel):
    category: str = "Technical"
    difficulty: str = "Intermediate"
    target_company: str = "General Tech"


class InterviewSubmitAnswerReq(BaseModel):
    question_index: int
    user_answer: str
    answer_mode: str = "text"
    duration_seconds: int = 60


def _serialize_roadmap(r: Roadmap) -> dict:
    return {
        "id": r.id,
        "target_role": r.target_role,
        "duration_days": r.duration_days,
        "title": r.title,
        "tasks": json.loads(r.tasks_json or "[]"),
        "milestones": json.loads(r.milestones_json or "[]"),
        "resources": json.loads(r.resources_json or "[]"),
        "completion_pct": r.completion_pct,
        "created_at": r.created_at.isoformat(),
    }


@router.post("/roadmaps/generate")
def create_roadmap(
    payload: RoadmapGenerateReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    owned = [s.name for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()]
    plan = generate_personalized_roadmap(payload.target_role, payload.duration_days, owned)
    roadmap = Roadmap(
        user_id=current_user.id,
        target_role=plan["target_role"],
        duration_days=plan["duration_days"],
        title=plan["title"],
        tasks_json=json.dumps(plan["tasks"]),
        milestones_json=json.dumps(plan["milestones"]),
        resources_json=json.dumps(plan["resources"]),
        completion_pct=0.0,
    )
    db.add(roadmap)
    db.commit()
    db.refresh(roadmap)
    record_activity(
        db,
        current_user,
        "roadmap",
        f"Generated {plan['duration_days']}-Day {plan['target_role']} Roadmap",
        xp_earned=35,
        badge_code="ROADMAP_ARCHITECT",
    )
    out = _serialize_roadmap(roadmap)
    out["adaptive_note"] = plan["adaptive_note"]
    return out


@router.get("/roadmaps")
def list_roadmaps(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Roadmap)
        .filter(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.updated_at.desc())
        .all()
    )
    return [_serialize_roadmap(r) for r in rows]


@router.patch("/roadmaps/{roadmap_id}/task")
def toggle_roadmap_task(
    roadmap_id: int,
    payload: TaskToggleReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roadmap = db.query(Roadmap).filter(Roadmap.id == roadmap_id, Roadmap.user_id == current_user.id).first()
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found")
    tasks = json.loads(roadmap.tasks_json or "[]")
    updated = False
    for t in tasks:
        if t.get("id") == payload.task_id:
            t["completed"] = payload.completed
            updated = True
            break
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    done = sum(1 for t in tasks if t.get("completed"))
    roadmap.tasks_json = json.dumps(tasks)
    roadmap.completion_pct = round((done / max(1, len(tasks))) * 100, 1)
    db.commit()
    if payload.completed:
        record_activity(db, current_user, "roadmap_task", f"Completed {payload.task_id} in {roadmap.title}", xp_earned=15)
    return _serialize_roadmap(roadmap)


@router.get("/resources/youtube")
def get_youtube_and_docs_paths():
    """Preserves and upgrades the original SkillBridge YouTube Learning Paths discovery."""
    items = []
    for skill, entries in LEARNING_RESOURCES.items():
        for e in entries:
            items.append({"skill": skill, **e})
    return items


# ---- MODULE 5: AI MOCK INTERVIEW SIMULATOR ----

@router.get("/interviews/categories")
def list_interview_categories():
    return list(QUESTION_BANK.keys())


@router.post("/interviews/start")
def start_interview(
    payload: InterviewStartReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    questions = get_questions_for_session(payload.category, payload.target_company)
    sess = InterviewSession(
        user_id=current_user.id,
        category=payload.category,
        difficulty=payload.difficulty,
        target_company=payload.target_company,
        status="in_progress",
        questions_json=json.dumps(questions),
    )
    db.add(sess)
    db.commit()
    db.refresh(sess)
    return {
        "session_id": sess.id,
        "category": sess.category,
        "difficulty": sess.difficulty,
        "target_company": sess.target_company,
        "total_questions": len(questions),
        "questions": [
            {"index": idx, "question": q["question"], "time_limit_sec": q["time_limit_sec"]}
            for idx, q in enumerate(questions)
        ],
    }


@router.post("/interviews/{session_id}/answer")
async def submit_interview_answer(
    session_id: int,
    payload: InterviewSubmitAnswerReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = db.query(InterviewSession).filter(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Interview session not found")
    questions = json.loads(sess.questions_json or "[]")
    if payload.question_index < 0 or payload.question_index >= len(questions):
        raise HTTPException(status_code=400, detail="Invalid question index")

    q_obj = questions[payload.question_index]
    eval_res = await evaluate_interview_answer(sess.category, q_obj, payload.user_answer, payload.duration_seconds)

    ans = InterviewAnswer(
        session_id=sess.id,
        question_index=payload.question_index,
        question_text=q_obj["question"],
        user_answer=payload.user_answer,
        answer_mode=payload.answer_mode,
        evaluation_score=eval_res["evaluation_score"],
        correctness_feedback=eval_res["correctness_feedback"],
        communication_feedback=eval_res["communication_feedback"],
        improved_answer=eval_res["improved_answer"],
        duration_seconds=payload.duration_seconds,
    )
    db.add(ans)
    db.flush()

    all_answers = db.query(InterviewAnswer).filter(InterviewAnswer.session_id == sess.id).all()
    if len(all_answers) >= len(questions):
        sess.status = "completed"
        sess.completed_at = datetime.now(timezone.utc)
        sess.overall_score = round(sum(a.evaluation_score for a in all_answers) / len(all_answers), 1)
        sess.communication_score = round(eval_res["communication_score"], 1)
        sess.technical_score = round(eval_res["technical_score"], 1)
        sess.summary_feedback = f"Completed {len(all_answers)}/{len(questions)} {sess.category} questions with {sess.overall_score}% overall score."
        record_activity(
            db,
            current_user,
            "interview",
            f"Completed {sess.category} Mock Interview",
            xp_earned=65,
            score=sess.overall_score,
            badge_code="INTERVIEW_READY",
        )
    else:
        db.commit()

    return {
        "session_status": sess.status,
        "session_overall_score": sess.overall_score,
        **eval_res,
    }


@router.get("/interviews/history")
def interview_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.started_at.desc())
        .limit(15)
        .all()
    )
    out = []
    for s in sessions:
        ans_list = db.query(InterviewAnswer).filter(InterviewAnswer.session_id == s.id).all()
        out.append({
            "id": s.id,
            "category": s.category,
            "difficulty": s.difficulty,
            "target_company": s.target_company,
            "status": s.status,
            "overall_score": s.overall_score,
            "communication_score": s.communication_score,
            "technical_score": s.technical_score,
            "summary_feedback": s.summary_feedback,
            "started_at": s.started_at.isoformat(),
            "answers": [
                {
                    "question": a.question_text,
                    "user_answer": a.user_answer,
                    "answer_mode": a.answer_mode,
                    "score": a.evaluation_score,
                    "correctness_feedback": a.correctness_feedback,
                    "communication_feedback": a.communication_feedback,
                    "improved_answer": a.improved_answer,
                }
                for a in ans_list
            ],
        })
    return out

