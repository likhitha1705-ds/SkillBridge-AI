import json
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..config import settings
from ..database import get_db
from ..models import Resume, ResumeAnalysis, Skill, User
from ..security import get_current_user, sanitize_filename
from ..services.gamification import record_activity
from ..services.job_matcher import match_candidate_to_job
from ..services.resume_analyzer import analyze_resume_text, extract_text_from_file

router = APIRouter(prefix="/api", tags=["Resume & Job Matching"])


class ResumeTextReq(BaseModel):
    resume_text: str
    target_role: str = "Software Developer"
    filename: str = "Pasted_Resume.txt"


class JobMatchReq(BaseModel):
    job_description: str = ""
    preferred_role: str = "Software Developer"
    resume_id: int | None = None


def _serialize_analysis(a: ResumeAnalysis, resume: Resume | None = None) -> dict:
    return {
        "id": a.id,
        "resume_id": a.resume_id,
        "filename": resume.filename if resume else "Resume",
        "target_role": a.target_role,
        "estimated_ats_score": a.estimated_ats_score,
        "quality_score": a.quality_score,
        "extracted_skills": json.loads(a.extracted_skills_json or "[]"),
        "missing_skills": json.loads(a.missing_skills_json or "[]"),
        "education": json.loads(a.education_json or "[]"),
        "experience": json.loads(a.experience_json or "[]"),
        "projects": json.loads(a.projects_json or "[]"),
        "suggestions": json.loads(a.suggestions_json or "[]"),
        "rewritten_bullets": json.loads(a.rewritten_bullets_json or "[]"),
        "summary": a.summary,
        "created_at": a.created_at.isoformat(),
    }


def _persist_resume_and_analysis(db: Session, user: User, filename: str, stored_path: str, file_type: str, text: str, result: dict) -> dict:
    resume = Resume(
        user_id=user.id,
        filename=filename,
        stored_path=stored_path,
        file_type=file_type,
        extracted_text=text,
    )
    db.add(resume)
    db.flush()

    analysis = ResumeAnalysis(
        resume_id=resume.id,
        user_id=user.id,
        target_role=result["target_role"],
        estimated_ats_score=result["estimated_ats_score"],
        quality_score=result["quality_score"],
        extracted_skills_json=json.dumps(result["extracted_skills"]),
        missing_skills_json=json.dumps(result["missing_skills"]),
        education_json=json.dumps(result["education"]),
        experience_json=json.dumps(result["experience"]),
        projects_json=json.dumps(result["projects"]),
        suggestions_json=json.dumps(result["suggestions"]),
        rewritten_bullets_json=json.dumps(result["rewritten_bullets"]),
        summary=result["summary"],
    )
    db.add(analysis)

    # Sync extracted skills into user's skill profile without overwriting higher manual proficiencies
    for sk in result["extracted_skills"]:
        existing = db.query(Skill).filter(Skill.user_id == user.id, Skill.name == sk["name"]).first()
        if not existing:
            db.add(
                Skill(
                    user_id=user.id,
                    name=sk["name"],
                    category=sk["category"],
                    proficiency=65,
                    source="resume",
                )
            )
    db.commit()
    record_activity(
        db,
        user,
        "resume",
        f"Analyzed resume ({filename}) for {result['target_role']}",
        xp_earned=45,
        score=float(result["estimated_ats_score"]),
        badge_code="RESUME_SCANNED",
    )
    return {
        **_serialize_analysis(analysis, resume),
        "extracted_text_preview": text[:1500],
        "used_ollama": result.get("used_ollama", False),
        "score_disclaimer": result.get("score_disclaimer", ""),
    }


@router.post("/resumes/upload")
async def upload_and_analyze_resume(
    file: UploadFile = File(...),
    target_role: str = Form("Software Developer"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    safe_name = sanitize_filename(file.filename or "resume.pdf")
    ext = safe_name.rsplit(".", 1)[-1].lower() if "." in safe_name else ""
    if ext not in ("pdf", "docx", "txt"):
        raise HTTPException(status_code=400, detail="Only PDF, DOCX, and TXT files are supported.")

    raw_bytes = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(raw_bytes) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_MB} MB limit.")
    if len(raw_bytes) < 20:
        raise HTTPException(status_code=400, detail="Uploaded file appears empty.")

    user_dir = settings.UPLOAD_DIR / f"user_{current_user.id}"
    user_dir.mkdir(parents=True, exist_ok=True)
    stored_file = user_dir / f"{uuid.uuid4().hex[:10]}_{safe_name}"
    stored_file.write_bytes(raw_bytes)

    try:
        extracted_text = extract_text_from_file(stored_file, ext)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse document: {exc}")

    if len(extracted_text.strip()) < 20:
        raise HTTPException(status_code=400, detail="No readable text found in document (scanned image PDFs need OCR).")

    result = await analyze_resume_text(extracted_text, target_role)
    return _persist_resume_and_analysis(db, current_user, safe_name, str(stored_file), ext, extracted_text, result)


@router.post("/resumes/analyze-text")
async def analyze_pasted_resume(
    payload: ResumeTextReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if len(payload.resume_text.strip()) < 30:
        raise HTTPException(status_code=400, detail="Please paste at least 30 characters of resume content.")
    result = await analyze_resume_text(payload.resume_text, payload.target_role)
    return _persist_resume_and_analysis(
        db, current_user, sanitize_filename(payload.filename), "pasted_text", "txt", payload.resume_text, result
    )


@router.get("/resumes/history")
def resume_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    analyses = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .limit(15)
        .all()
    )
    out = []
    for a in analyses:
        r = db.query(Resume).filter(Resume.id == a.resume_id).first()
        out.append(_serialize_analysis(a, r))
    return out


@router.get("/resumes/{analysis_id}/report")
def download_resume_report(analysis_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id, ResumeAnalysis.user_id == current_user.id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Analysis report not found")
    r = db.query(Resume).filter(Resume.id == a.resume_id).first()
    data = _serialize_analysis(a, r)

    md = [
        f"# SkillBridge AI — Resume Intelligence Report",
        f"**Candidate:** {current_user.full_name} ({current_user.email})",
        f"**File:** {data['filename']} | **Target Role:** {data['target_role']}",
        f"**Estimated Compatibility Score:** {data['estimated_ats_score']}% (Heuristic Estimate — Not an official proprietary ATS score)",
        f"**Resume Quality Score:** {data['quality_score']}%",
        "",
        "## Extracted Skills",
        ", ".join(s["name"] for s in data["extracted_skills"]) or "None detected",
        "",
        "## Missing / Recommended Skills",
        ", ".join(data["missing_skills"]) or "None",
        "",
        "## Improvement Suggestions",
        *[f"- {s}" for s in data["suggestions"]],
        "",
        "## Rewritten Bullet Examples",
        *[f"- **Original:** {b['original']}\n  **Improved:** {b['improved']}" for b in data["rewritten_bullets"]],
    ]
    return PlainTextResponse(
        content="\n".join(md),
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="SkillBridge_Resume_Report_{analysis_id}.md"'},
    )


@router.post("/jobs/match")
def match_job(
    payload: JobMatchReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    skills = [s.name for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()]
    resume = None
    if payload.resume_id:
        resume = db.query(Resume).filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id).first()
    else:
        resume = (
            db.query(Resume)
            .filter(Resume.user_id == current_user.id)
            .order_by(Resume.uploaded_at.desc())
            .first()
        )
    cand_text = resume.extracted_text if resume else ""
    result = match_candidate_to_job(cand_text, skills, payload.job_description, payload.preferred_role)
    record_activity(
        db,
        current_user,
        "job_match",
        f"Ran Job Match for {payload.preferred_role}",
        xp_earned=15,
        score=result["compatibility_pct"],
    )
    return result

