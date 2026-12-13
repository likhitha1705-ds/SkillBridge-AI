import json
from sqlalchemy.orm import Session
from ..models import (
    DigitalTwinSnapshot,
    InterviewSession,
    ProjectIdea,
    ResumeAnalysis,
    Roadmap,
    Skill,
    User,
)
from .knowledge_base import LEARNING_RESOURCES, ROLE_PROFILES, SKILL_CATALOG, SKILL_DEPENDENCIES


def compute_career_recommendations(user_skills: list[dict], target_role: str | None = None) -> list[dict]:
    """Explainable career path recommendations grounded in the student's actual skill inventory."""
    skill_map = {s["name"]: s.get("proficiency", 60) for s in user_skills}
    owned = set(skill_map.keys())

    recommendations = []
    for role_name, meta in ROLE_PROFILES.items():
        core = meta["core_skills"]
        bonus = meta["bonus_skills"]
        matched_core = [s for s in core if s in owned]
        missing_core = [s for s in core if s not in owned]
        matched_bonus = [s for s in bonus if s in owned]

        core_score = (len(matched_core) / max(1, len(core))) * 75
        bonus_score = (len(matched_bonus) / max(1, len(bonus))) * 15
        depth_bonus = (
            sum(skill_map[s] for s in matched_core) / max(1, len(matched_core) * 100)
        ) * 10 if matched_core else 0

        fit_score = round(min(98.0, core_score + bonus_score + depth_bonus), 1)
        if target_role and role_name.lower() == target_role.lower():
            is_target = True
        else:
            is_target = False

        next_learn = []
        for ms in missing_core[:3]:
            res = LEARNING_RESOURCES.get(ms, [])
            next_learn.append({
                "skill": ms,
                "resources": res[:2],
            })

        reason = (
            f"Recommended because you already possess {len(matched_core)}/{len(core)} core skills "
            f"({', '.join(matched_core) if matched_core else 'foundational curiosity'}) for {role_name}."
        )
        if missing_core:
            reason += f" Closing {', '.join(missing_core[:2])} will unlock stronger readiness."

        recommendations.append({
            "role": role_name,
            "fit_score": fit_score,
            "is_target_role": is_target,
            "description": meta["description"],
            "avg_fresher_focus": meta["avg_fresher_focus"],
            "matched_skills": matched_core + matched_bonus,
            "missing_skills": missing_core,
            "next_to_learn": next_learn,
            "explanation": reason,
        })

    recommendations.sort(key=lambda r: (r["fit_score"], r["is_target_role"]), reverse=True)
    return recommendations


def compute_digital_twin(db: Session, user: User, save_snapshot: bool = False) -> dict:
    """Compute a transparent, multi-dimensional Career Readiness Digital Twin from live DB records."""
    skills = db.query(Skill).filter(Skill.user_id == user.id).all()
    latest_resume = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
    )
    interviews = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == user.id, InterviewSession.status == "completed")
        .all()
    )
    projects = db.query(ProjectIdea).filter(ProjectIdea.user_id == user.id).all()
    roadmaps = db.query(Roadmap).filter(Roadmap.user_id == user.id).all()

    skill_by_cat: dict[str, list[int]] = {}
    skill_names = set()
    for sk in skills:
        skill_by_cat.setdefault(sk.category, []).append(sk.proficiency)
        skill_names.add(sk.name)

    def avg_cat(cats: list[str], default: float = 20.0) -> float:
        vals = []
        for c in cats:
            vals.extend(skill_by_cat.get(c, []))
        return round(sum(vals) / len(vals), 1) if vals else default

    programming_score = avg_cat(["Programming", "Core CS"], 25.0)
    dsa_score = avg_cat(["DSA"], 20.0)
    sql_score = avg_cat(["Database", "Data"], 20.0)
    web_score = avg_cat(["Web Development", "Backend"], 20.0)

    interview_avg = (
        round(sum(i.overall_score for i in interviews) / len(interviews), 1)
        if interviews
        else 30.0
    )
    comm_avg = (
        round(sum(i.communication_score for i in interviews) / len(interviews), 1)
        if interviews
        else avg_cat(["Communication"], 45.0)
    )
    resume_score = float(latest_resume.estimated_ats_score) if latest_resume else 25.0
    projects_score = min(100.0, 20.0 + len(projects) * 18.0 + sum(8 for p in projects if p.is_saved_to_portfolio))
    roadmap_avg = round(sum(r.completion_pct for r in roadmaps) / len(roadmaps), 1) if roadmaps else 15.0

    dimensions = {
        "Programming": programming_score,
        "DSA": dsa_score,
        "SQL": sql_score,
        "Web Development": web_score,
        "Communication": comm_avg,
        "Resume": resume_score,
        "Projects": projects_score,
        "Interview Performance": interview_avg,
    }

    weights = {
        "Programming": 0.16,
        "DSA": 0.15,
        "SQL": 0.10,
        "Web Development": 0.10,
        "Communication": 0.10,
        "Resume": 0.13,
        "Projects": 0.12,
        "Interview Performance": 0.14,
    }
    readiness_score = round(sum(dimensions[k] * weights[k] for k in dimensions), 1)

    maturity_levels = {
        k: ("Advanced" if v >= 75 else "Intermediate" if v >= 50 else "Developing" if v >= 30 else "Beginner")
        for k, v in dimensions.items()
    }

    sorted_dims = sorted(dimensions.items(), key=lambda x: x[1], reverse=True)
    strengths = [f"{k} ({v}%)" for k, v in sorted_dims[:3] if v >= 45]
    weaknesses = [f"{k} ({v}%)" for k, v in sorted_dims[-3:] if v < 65]

    target_role = user.profile.target_role if user.profile else "Software Developer"
    role_core = ROLE_PROFILES.get(target_role, ROLE_PROFILES["Software Developer"])["core_skills"]
    missing_skills = [s for s in role_core if s not in skill_names]

    suggestions = []
    if not latest_resume:
        suggestions.append("Upload and analyze your resume in Resume Intelligence to establish your baseline score.")
    if not interviews:
        suggestions.append("Run a 3-question AI Mock Interview to measure technical & communication readiness.")
    if missing_skills:
        suggestions.append(f"Build missing {target_role} skills: {', '.join(missing_skills[:3])}.")
    if roadmap_avg < 40:
        suggestions.append("Follow your Adaptive Learning Roadmap daily tasks to increase consistency.")

    calculation_breakdown = {
        "formula": "Weighted sum of 8 verified career signals (Programming 16%, DSA 15%, Interview 14%, Resume 13%, Projects 12%, SQL/Web/Comm 10% each).",
        "weights": weights,
        "data_points": {
            "skills_tracked": len(skills),
            "resume_analyses": 1 if latest_resume else 0,
            "completed_interviews": len(interviews),
            "projects_count": len(projects),
            "avg_roadmap_completion": roadmap_avg,
        },
    }

    if save_snapshot:
        snap = DigitalTwinSnapshot(
            user_id=user.id,
            readiness_score=readiness_score,
            dimensions_json=json.dumps(dimensions),
            strengths_json=json.dumps(strengths),
            weaknesses_json=json.dumps(weaknesses),
            calculation_breakdown_json=json.dumps(calculation_breakdown),
        )
        db.add(snap)
        db.commit()

    history = (
        db.query(DigitalTwinSnapshot)
        .filter(DigitalTwinSnapshot.user_id == user.id)
        .order_by(DigitalTwinSnapshot.created_at.asc())
        .limit(12)
        .all()
    )

    return {
        "target_role": target_role,
        "readiness_score": readiness_score,
        "dimensions": dimensions,
        "maturity_levels": maturity_levels,
        "strengths": strengths or ["Complete initial assessments to surface top strengths"],
        "weaknesses": weaknesses,
        "missing_skills": missing_skills,
        "suggestions": suggestions,
        "calculation_breakdown": calculation_breakdown,
        "history": [
            {
                "date": h.created_at.strftime("%b %d"),
                "readiness_score": h.readiness_score,
            }
            for h in history
        ],
    }


def build_skill_graph(user_skills: list[dict], target_role: str = "Software Developer") -> dict:
    """Create nodes and edges connecting current skills, missing required skills, resources, roles, and projects."""
    owned = {s["name"]: s.get("proficiency", 60) for s in user_skills}
    role_meta = ROLE_PROFILES.get(target_role, ROLE_PROFILES["Software Developer"])
    required = role_meta["core_skills"] + role_meta["bonus_skills"][:2]

    nodes = [
        {"id": f"role:{target_role}", "label": target_role, "type": "role", "status": "target", "proficiency": 100}
    ]
    edges = []

    seen_skills = set(required) | set(owned.keys())
    for sk in sorted(seen_skills):
        status = "mastered" if owned.get(sk, 0) >= 70 else "learning" if sk in owned else "missing"
        nodes.append({
            "id": f"skill:{sk}",
            "label": sk,
            "type": "skill",
            "status": status,
            "proficiency": owned.get(sk, 0),
            "category": SKILL_CATALOG.get(sk, {}).get("category", "Technical"),
            "resources": LEARNING_RESOURCES.get(sk, [])[:2],
        })
        if sk in required:
            edges.append({"source": f"skill:{sk}", "target": f"role:{target_role}", "relation": "required_for"})
        for dep in SKILL_DEPENDENCIES.get(sk, []):
            if dep in seen_skills:
                edges.append({"source": f"skill:{dep}", "target": f"skill:{sk}", "relation": "prerequisite"})

    return {"target_role": target_role, "nodes": nodes, "edges": edges}

