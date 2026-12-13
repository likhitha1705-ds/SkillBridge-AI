import json
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Notification, ProjectIdea, Skill, StudentProfile, User
from ..security import auth_limiter, create_access_token, get_current_user, hash_password, rate_limit_ip, verify_password
from ..services.gamification import record_activity
from ..services.knowledge_base import ROLE_PROFILES, SKILL_CATALOG

router = APIRouter(prefix="/api", tags=["Auth & Profile"])


class RegisterReq(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    target_role: str = "Software Developer"
    degree: str = "B.E. / B.Tech"
    college: str = ""


class LoginReq(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdateReq(BaseModel):
    full_name: str | None = None
    degree: str | None = None
    college: str | None = None
    graduation_year: str | None = None
    cgpa: str | None = None
    experience_level: str | None = None
    target_role: str | None = None
    preferred_locations: str | None = None
    interests: list[str] | None = None
    bio: str | None = None
    github_url: str | None = None
    linkedin_url: str | None = None
    portfolio_url: str | None = None
    weekly_goal_hours: int | None = None


class SkillReq(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    category: str = "Programming"
    proficiency: int = Field(default=60, ge=10, le=100)


def _serialize_user(db: Session, user: User) -> dict:
    profile = user.profile
    skills = db.query(Skill).filter(Skill.user_id == user.id).order_by(Skill.proficiency.desc()).all()
    portfolio_projects = (
        db.query(ProjectIdea)
        .filter(ProjectIdea.user_id == user.id, ProjectIdea.is_saved_to_portfolio == True)  # noqa: E712
        .all()
    )
    unread_notifs = (
        db.query(Notification)
        .filter(Notification.user_id == user.id, Notification.is_read == False)  # noqa: E712
        .count()
    )
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "xp_points": user.xp_points,
        "streak_days": user.streak_days,
        "unread_notifications": unread_notifs,
        "profile": {
            "degree": profile.degree if profile else "",
            "college": profile.college if profile else "",
            "graduation_year": profile.graduation_year if profile else "",
            "cgpa": profile.cgpa if profile else "",
            "experience_level": profile.experience_level if profile else "",
            "target_role": profile.target_role if profile else "Software Developer",
            "preferred_locations": profile.preferred_locations if profile else "Bengaluru, Mysuru, Remote",
            "interests": json.loads(profile.interests_json) if profile and profile.interests_json else [],
            "bio": profile.bio if profile else "",
            "github_url": profile.github_url if profile else "",
            "linkedin_url": profile.linkedin_url if profile else "",
            "portfolio_url": profile.portfolio_url if profile else "",
            "weekly_goal_hours": profile.weekly_goal_hours if profile else 12,
        },
        "skills": [
            {
                "id": s.id,
                "name": s.name,
                "category": s.category,
                "proficiency": s.proficiency,
                "source": s.source,
                "verified": s.verified,
            }
            for s in skills
        ],
        "portfolio_projects": [
            {
                "id": p.id,
                "title": p.title,
                "difficulty": p.difficulty,
                "category": p.category,
                "tech_stack": json.loads(p.tech_stack_json or "[]"),
                "github_link": p.github_link,
                "status": p.status,
            }
            for p in portfolio_projects
        ],
    }


@router.post("/auth/register", dependencies=[Depends(rate_limit_ip(auth_limiter))])
def register(payload: RegisterReq, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email.lower()).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        xp_points=100,
        streak_days=1,
    )
    db.add(user)
    db.flush()
    profile = StudentProfile(
        user_id=user.id,
        degree=payload.degree,
        college=payload.college,
        target_role=payload.target_role if payload.target_role in ROLE_PROFILES else "Software Developer",
    )
    db.add(profile)
    db.commit()
    record_activity(db, user, "onboarding", "Registered SkillBridge AI Profile", xp_earned=25, badge_code="FIRST_LOGIN")
    token = create_access_token(user.id, user.email)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(db, user)}


@router.post("/auth/login", dependencies=[Depends(rate_limit_ip(auth_limiter))])
def login(payload: LoginReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    record_activity(db, user, "login", "Signed into Career Command Center", xp_earned=5)
    token = create_access_token(user.id, user.email)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(db, user)}


@router.get("/auth/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _serialize_user(db, current_user)


@router.put("/profile")
def update_profile(
    payload: ProfileUpdateReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name:
        current_user.full_name = payload.full_name.strip()
    prof = current_user.profile
    if not prof:
        prof = StudentProfile(user_id=current_user.id)
        db.add(prof)
        db.flush()
    for field in [
        "degree", "college", "graduation_year", "cgpa", "experience_level",
        "target_role", "preferred_locations", "bio", "github_url", "linkedin_url",
        "portfolio_url", "weekly_goal_hours",
    ]:
        val = getattr(payload, field)
        if val is not None:
            setattr(prof, field, val)
    if payload.interests is not None:
        prof.interests_json = json.dumps(payload.interests)
    db.commit()
    return _serialize_user(db, current_user)


@router.get("/catalog/meta")
def get_catalog_meta():
    return {
        "roles": list(ROLE_PROFILES.keys()),
        "skills": [{"name": k, "category": v["category"]} for k, v in SKILL_CATALOG.items()],
    }


@router.post("/skills")
def add_or_update_skill(
    payload: SkillReq,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(Skill)
        .filter(Skill.user_id == current_user.id, Skill.name == payload.name.strip())
        .first()
    )
    cat = SKILL_CATALOG.get(payload.name.strip(), {}).get("category", payload.category)
    if existing:
        existing.proficiency = payload.proficiency
        existing.category = cat
    else:
        db.add(
            Skill(
                user_id=current_user.id,
                name=payload.name.strip(),
                category=cat,
                proficiency=payload.proficiency,
                source="manual",
            )
        )
    db.commit()
    record_activity(db, current_user, "skill", f"Updated skill {payload.name}", xp_earned=10)
    return _serialize_user(db, current_user)


@router.delete("/skills/{skill_id}")
def delete_skill(skill_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sk = db.query(Skill).filter(Skill.id == skill_id, Skill.user_id == current_user.id).first()
    if not sk:
        raise HTTPException(status_code=404, detail="Skill not found")
    db.delete(sk)
    db.commit()
    return {"deleted": True}


@router.get("/notifications")
def list_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": n.id,
            "title": n.title,
            "message": n.message,
            "category": n.category,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
        }
        for n in rows
    ]


@router.post("/notifications/read-all")
def mark_notifications_read(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(Notification).filter(Notification.user_id == current_user.id).update({"is_read": True})
    db.commit()
    return {"ok": True}

