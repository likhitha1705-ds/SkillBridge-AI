import io
import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_skillbridge.db"

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from docx import Document  # noqa: E402
from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402


def test_full_career_platform_flow():
    db_file = Path("test_skillbridge.db")
    if db_file.exists():
        db_file.unlink()

    with TestClient(app) as client:
        # 1. Health & Demo login
        assert client.get("/api/health").status_code == 200
        demo = client.post("/api/auth/login", json={"email": "demo@skillbridge.ai", "password": "SkillBridge@2026"})
        assert demo.status_code == 200
        assert demo.json()["user"]["full_name"] == "Ananya Rao"

        # 2. Register new student
        reg = client.post(
            "/api/auth/register",
            json={
                "full_name": "Rohan Kulkarni",
                "email": "rohan.test@example.com",
                "password": "Password123!",
                "target_role": "Python Developer",
                "degree": "B.E. CS",
                "college": "SJCE Mysuru",
            },
        )
        assert reg.status_code == 200
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Upload real DOCX resume and verify extraction + estimated score disclaimer
        doc = Document()
        doc.add_paragraph("Rohan Kulkarni | rohan@example.com | github.com/rohan")
        doc.add_paragraph("EDUCATION")
        doc.add_paragraph("B.E. Computer Science, SJCE Mysuru, CGPA 8.7")
        doc.add_paragraph("SKILLS")
        doc.add_paragraph("Python, FastAPI, SQL, Git, Docker")
        doc.add_paragraph("PROJECTS")
        doc.add_paragraph("- Built REST API reducing response latency by 35%.")
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)

        res_up = client.post(
            "/api/resumes/upload",
            headers=headers,
            files={"file": ("rohan_resume.docx", buf, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            data={"target_role": "Python Developer"},
        )
        assert res_up.status_code == 200
        data = res_up.json()
        assert data["estimated_ats_score"] > 0
        assert "estimated compatibility score" in data["score_disclaimer"].lower()
        assert any(s["name"] == "Python" for s in data["extracted_skills"])

        # 4. Job Matching Engine
        jm = client.post(
            "/api/jobs/match",
            headers=headers,
            json={
                "preferred_role": "Python Developer",
                "job_description": "Seeking Python Developer with FastAPI, SQL, Pytest, Git, and Docker skills.",
            },
        )
        assert jm.status_code == 200
        assert jm.json()["compatibility_pct"] > 40
        assert "Python" in jm.json()["matched_skills"]

        # 5. Adaptive Roadmap + Task toggle
        rm = client.post("/api/roadmaps/generate", headers=headers, json={"target_role": "Python Developer", "duration_days": 30})
        assert rm.status_code == 200
        rm_id = rm.json()["id"]
        tog = client.patch(f"/api/roadmaps/{rm_id}/task", headers=headers, json={"task_id": "day-1", "completed": True})
        assert tog.status_code == 200
        assert tog.json()["completion_pct"] > 0

        # 6. Coding Assessment removed
        assert client.get("/api/coding/challenges", headers=headers).status_code == 404

        # 7. AI Mock Interview (including voice mode)
        iv = client.post("/api/interviews/start", headers=headers, json={"category": "Python", "difficulty": "Intermediate"})
        assert iv.status_code == 200
        sid = iv.json()["session_id"]
        ans = client.post(
            f"/api/interviews/{sid}/answer",
            headers=headers,
            json={
                "question_index": 0,
                "user_answer": "The GIL allows one thread to execute Python bytecode at a time. For I/O-bound workloads I use asyncio or threads, and for CPU-bound tasks I use multiprocessing.",
                "answer_mode": "voice",
                "duration_seconds": 45,
            },
        )
        assert ans.status_code == 200
        assert ans.json()["evaluation_score"] > 50

        # 8. Digital Twin, Recommendations, Skill Graph, Project Generator, Agents, Live Jobs, Gamification
        twin = client.get("/api/career/digital-twin?snapshot=true", headers=headers)
        assert twin.status_code == 200 and twin.json()["readiness_score"] > 0

        recs = client.get("/api/career/recommendations", headers=headers)
        assert recs.status_code == 200 and len(recs.json()) >= 5

        graph = client.get("/api/career/skill-graph", headers=headers)
        assert graph.status_code == 200 and len(graph.json()["nodes"]) > 2

        proj = client.post("/api/projects/generate", headers=headers, json={"target_role": "Python Developer", "difficulty": "Intermediate"})
        assert proj.status_code == 200 and proj.json()["title"]

        jobs = client.get("/api/jobs/live", headers=headers)
        assert jobs.status_code == 200 and len(jobs.json()["jobs"]) >= 4

        app_create = client.post("/api/applications", headers=headers, json={"company": "Infosys", "role": "Systems Engineer", "status": "Applied"})
        assert app_create.status_code == 200

        assert client.get("/api/placement-challenge", headers=headers).status_code == 404

        gami = client.get("/api/gamification", headers=headers)
        assert gami.status_code == 200 and gami.json()["xp_points"] > 100

        mentor_hi = client.post("/api/mentor/ask", headers=headers, json={"message": "hi"})
        assert mentor_hi.status_code == 200 and "Hi Rohan" in mentor_hi.json()["reply"]

        mentor_skill = client.post("/api/mentor/ask", headers=headers, json={"message": "How do I learn Docker?"})
        assert mentor_skill.status_code == 200 and "Docker" in mentor_skill.json()["reply"]
        assert mentor_skill.json()["reply"] != mentor_hi.json()["reply"]

        mentor = client.post("/api/mentor/ask", headers=headers, json={"message": "What should I learn today and which skills am I missing?"})
        assert mentor.status_code == 200 and len(mentor.json()["agent_trace"]) >= 1
        assert mentor.json()["reply"] != mentor_hi.json()["reply"]
        chat_sid = mentor.json()["session_id"]

        mentor_followup = client.post(
            "/api/mentor/ask",
            headers=headers,
            json={"message": "Recommend a project", "session_id": chat_sid},
        )
        assert mentor_followup.status_code == 200
        assert mentor_followup.json()["session_id"] == chat_sid

        sessions_list = client.get("/api/mentor/sessions", headers=headers)
        assert sessions_list.status_code == 200 and len(sessions_list.json()) == 3
        assert sessions_list.json()[0]["message_count"] == 4

        session_detail = client.get(f"/api/mentor/sessions/{chat_sid}", headers=headers)
        assert session_detail.status_code == 200 and len(session_detail.json()["messages"]) == 4

        del_res = client.delete(f"/api/mentor/sessions/{chat_sid}", headers=headers)
        assert del_res.status_code == 200
        assert len(client.get("/api/mentor/sessions", headers=headers).json()) == 2

        analytics = client.get("/api/analytics/overview", headers=headers)
        assert analytics.status_code == 200 and "weekly_report" in analytics.json()

    engine.dispose()
    if db_file.exists():
        db_file.unlink()
