import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from .models import (
    Achievement,
    ActivityLog,
    DigitalTwinSnapshot,
    InterviewAnswer,
    InterviewSession,
    JobApplication,
    Notification,
    ProjectIdea,
    Resume,
    ResumeAnalysis,
    Roadmap,
    Skill,
    StudentProfile,
    User,
)
from .security import hash_password
from .services.roadmap_service import generate_personalized_roadmap


def seed_demo_data(db: Session):
    """Seed an optional demo student account with realistic historical progress for immediate showcase."""
    existing = db.query(User).filter(User.email == "demo@skillbridge.ai").first()
    if existing:
        return

    now = datetime.now(timezone.utc)
    demo_user = User(
        email="demo@skillbridge.ai",
        full_name="Ananya Rao",
        password_hash=hash_password("SkillBridge@2026"),
        xp_points=640,
        streak_days=5,
        last_active_date=now.strftime("%Y-%m-%d"),
    )
    db.add(demo_user)
    db.flush()

    db.add(
        StudentProfile(
            user_id=demo_user.id,
            degree="B.E. in Computer Science & Engineering",
            college="Visvesvaraya Technological University (VTU), Mysuru",
            graduation_year="2026",
            cgpa="8.65",
            experience_level="Final-Year Student",
            target_role="Software Developer",
            preferred_locations="Bengaluru, Mysuru, Remote",
            interests_json=json.dumps(["Backend Engineering", "Distributed Systems", "Applied AI"]),
            bio="Final-year CS undergraduate building Python/FastAPI microservices, React analytics dashboards, and sharpening DSA for product engineering roles in Bengaluru & Mysuru.",
            github_url="https://github.com/ananya-dev-demo",
            linkedin_url="https://linkedin.com/in/ananya-rao-demo",
            weekly_goal_hours=14,
        )
    )

    starter_skills = [
        ("Python", "Programming", 82, "resume", True),
        ("SQL", "Database", 74, "assessment", True),
        ("Data Structures & Algorithms", "DSA", 64, "manual", False),
        ("React", "Web Development", 68, "manual", False),
        ("FastAPI / Flask / Django", "Backend", 72, "resume", False),
        ("Git & GitHub", "Tools", 78, "resume", False),
        ("Object-Oriented Programming", "Core CS", 75, "manual", False),
    ]
    for name, cat, prof, src, ver in starter_skills:
        db.add(Skill(user_id=demo_user.id, name=name, category=cat, proficiency=prof, source=src, verified=ver))

    demo_resume_text = (
        "ANANYA RAO | Mysuru, Karnataka | ananya@example.edu | github.com/ananya-dev-demo\n"
        "EDUCATION\nB.E. Computer Science & Engineering, VTU Mysuru (2022-2026) - CGPA 8.65\n"
        "SKILLS\nPython, FastAPI, SQL, PostgreSQL, React, JavaScript, Git, GitHub, OOP, Data Structures\n"
        "PROJECTS\n- Campus Placement Analytics API: Built FastAPI + SQLite REST service reducing report generation time by 45%.\n"
        "- Smart Study Planner: React dashboard tracking daily DSA milestones for 120+ peers.\n"
        "EXPERIENCE\n- Software Engineering Intern (Summer 2025): Developed automated pytest suites achieving 88% coverage."
    )
    res = Resume(
        user_id=demo_user.id,
        filename="Ananya_Rao_Resume_2026.pdf",
        stored_path="demo_seed_text",
        file_type="pdf",
        extracted_text=demo_resume_text,
    )
    db.add(res)
    db.flush()

    db.add(
        ResumeAnalysis(
            resume_id=res.id,
            user_id=demo_user.id,
            target_role="Software Developer",
            estimated_ats_score=78,
            quality_score=84,
            extracted_skills_json=json.dumps([
                {"name": "Python", "category": "Programming"},
                {"name": "FastAPI / Flask / Django", "category": "Backend"},
                {"name": "SQL", "category": "Database"},
                {"name": "React", "category": "Web Development"},
                {"name": "Git & GitHub", "category": "Tools"},
            ]),
            missing_skills_json=json.dumps(["Java", "System Design", "Docker & Linux"]),
            education_json=json.dumps(["B.E. Computer Science & Engineering, VTU Mysuru (2022-2026) - CGPA 8.65"]),
            experience_json=json.dumps(["Software Engineering Intern (Summer 2025): Developed automated pytest suites achieving 88% coverage."]),
            projects_json=json.dumps([
                "Campus Placement Analytics API: Built FastAPI + SQLite REST service reducing report generation time by 45%.",
                "Smart Study Planner: React dashboard tracking daily DSA milestones for 120+ peers.",
            ]),
            suggestions_json=json.dumps([
                "Add a System Design or Docker deployment section to strengthen backend readiness.",
                "Include Java or C++ fundamentals if targeting enterprise campus drives.",
            ]),
            rewritten_bullets_json=json.dumps([
                {
                    "original": "Built FastAPI + SQLite REST service",
                    "improved": "Architected FastAPI + SQLite REST microservice reducing placement report generation latency by 45%.",
                    "rationale": "Stronger architectural action verb and explicit metric.",
                }
            ]),
            summary="Baseline analysis complete (estimated compatibility 78%).",
        )
    )

    plan = generate_personalized_roadmap("Software Developer", 30, [s[0] for s in starter_skills])
    for i in range(6):
        plan["tasks"][i]["completed"] = True
    db.add(
        Roadmap(
            user_id=demo_user.id,
            target_role="Software Developer",
            duration_days=30,
            title=plan["title"],
            tasks_json=json.dumps(plan["tasks"]),
            milestones_json=json.dumps(plan["milestones"]),
            resources_json=json.dumps(plan["resources"]),
            completion_pct=round((6 / len(plan["tasks"])) * 100, 1),
        )
    )

    sess = InterviewSession(
        user_id=demo_user.id,
        category="Python",
        difficulty="Intermediate",
        target_company="Bengaluru Product Startup",
        status="completed",
        questions_json=json.dumps(["Explain Python's GIL and how you handle CPU-bound vs I/O-bound concurrency."]),
        overall_score=81.5,
        communication_score=84.0,
        technical_score=80.0,
        summary_feedback="Strong grasp of asyncio vs multiprocessing; add concrete benchmark examples.",
        completed_at=now - timedelta(days=1),
    )
    db.add(sess)
    db.flush()
    db.add(
        InterviewAnswer(
            session_id=sess.id,
            question_index=0,
            question_text="Explain Python's GIL and how you handle CPU-bound vs I/O-bound concurrency.",
            user_answer="The GIL allows one thread to run Python bytecode at a time. For I/O-bound tasks I use asyncio or threading, and for CPU-bound tasks I use multiprocessing.",
            answer_mode="text",
            evaluation_score=81.5,
            correctness_feedback="Covered 6/8 key technical concepts (gil, thread, multiprocessing, asyncio, cpu, io).",
            communication_feedback="Well-paced and concise explanation.",
            improved_answer="Mention process pools and C-extension release of the GIL for bonus depth.",
            duration_seconds=58,
        )
    )

    db.add(
        ProjectIdea(
            user_id=demo_user.id,
            title="Explainable Resume-to-Role Semantic Matcher",
            difficulty="Intermediate",
            category="Applied NLP",
            problem_statement="Generic keyword counters fail to explain candidate fit transparently.",
            objectives_json=json.dumps(["Parse PDF/DOCX cleanly", "Compute TF-IDF similarity", "Explain gaps"]),
            tech_stack_json=json.dumps(["Python", "FastAPI", "Scikit-learn", "React"]),
            modules_json=json.dumps([{"name": "NLP Engine", "desc": "TF-IDF + skill taxonomy"}]),
            roadmap_json=json.dumps(["Week 1: Parser", "Week 2: Scoring", "Week 3: UI"]),
            expected_output="Live NLP matching service with interactive dashboard.",
            github_readme="# Explainable Resume Matcher",
            enhancements_json=json.dumps(["Add Ollama integration"]),
            is_saved_to_portfolio=True,
            github_link="https://github.com/ananya-dev-demo/resume-matcher",
            status="Completed",
        )
    )

    db.add(
        JobApplication(
            user_id=demo_user.id,
            company="Infosys Mysuru Campus Track",
            role="Systems Engineer Trainee",
            status="Applied",
            applied_date=(now - timedelta(days=3)).strftime("%Y-%m-%d"),
            follow_up_date=(now + timedelta(days=4)).strftime("%Y-%m-%d"),
            apply_url="https://www.infosys.com/careers/",
            notes="Submitted via official careers portal; preparing DSA + SQL round.",
        )
    )

    for idx, score_val in enumerate([58.0, 64.5, 70.2, 74.8]):
        db.add(
            DigitalTwinSnapshot(
                user_id=demo_user.id,
                readiness_score=score_val,
                dimensions_json=json.dumps({"Programming": 82, "DSA": 64, "SQL": 74, "Resume": 78}),
                strengths_json=json.dumps(["Programming (82%)", "Resume (78%)"]),
                weaknesses_json=json.dumps(["DSA (64%)"]),
                calculation_breakdown_json=json.dumps({"note": "Historical snapshot"}),
                created_at=now - timedelta(days=(4 - idx) * 5),
            )
        )

    for code, title, desc, cat, xp in [
        ("FIRST_LOGIN", "Neural Link Activated", "Joined SkillBridge AI Career Command Center", "Onboarding", 50),
        ("RESUME_SCANNED", "Resume Intelligence Unlocked", "Analyzed your first resume with AI extraction", "Resume", 80),
        ("INTERVIEW_READY", "Mock Interview Survivor", "Completed an AI Mock Interview session", "Interview", 100),
    ]:
        db.add(Achievement(user_id=demo_user.id, badge_code=code, title=title, description=desc, category=cat, xp_reward=xp))

    for d_ago, act_type, title, xp, sc in [
        (5, "resume", "Analyzed Resume PDF", 40, 78),
        (4, "roadmap", "Completed Day 1-3 Python & DSA tasks", 45, None),
        (1, "interview", "Completed Python Mock Interview", 65, 81.5),
    ]:
        db.add(ActivityLog(user_id=demo_user.id, activity_type=act_type, title=title, xp_earned=xp, score=sc, created_at=now - timedelta(days=d_ago)))

    db.add(
        Notification(
            user_id=demo_user.id,
            title="Welcome to SkillBridge AI Command Center",
            message="Your Digital Twin readiness is tracking upward (+16.8% over recent snapshots). Try an AI Mock Interview or Learning Roadmap next!",
            category="info",
        )
    )
    db.commit()
