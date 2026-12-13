import json
import re
from dataclasses import dataclass, field
from sqlalchemy.orm import Session
from ..models import (
    InterviewSession,
    JobListing,
    ResumeAnalysis,
    Roadmap,
    Skill,
    User,
)
from ..services.career_engine import compute_career_recommendations, compute_digital_twin
from ..services.job_matcher import match_candidate_to_job
from ..services.knowledge_base import LEARNING_RESOURCES, ROLE_PROFILES, SKILL_CATALOG, SKILL_DEPENDENCIES
from ..services.ollama_client import ollama_client
from ..services.project_service import generate_project_blueprint
from ..services.roadmap_service import generate_personalized_roadmap


@dataclass
class AgentContext:
    user: User
    target_role: str
    skills: list[dict]
    latest_resume: ResumeAnalysis | None
    twin: dict
    interviews: list[InterviewSession]
    roadmaps: list[Roadmap]
    jobs: list[JobListing]


@dataclass
class AgentResult:
    agent_name: str
    status: str
    summary: str
    data: dict = field(default_factory=dict)


class ResumeAnalysisAgent:
    name = "Resume Analysis Agent"

    def run(self, ctx: AgentContext) -> AgentResult:
        if not ctx.latest_resume:
            return AgentResult(
                agent_name=self.name,
                status="needs_input",
                summary="No analyzed resume found yet. Upload a PDF or DOCX in Resume Intelligence to extract skills and estimated compatibility.",
                data={"has_resume": False},
            )
        missing = json.loads(ctx.latest_resume.missing_skills_json or "[]")
        extracted = json.loads(ctx.latest_resume.extracted_skills_json or "[]")
        suggestions = json.loads(ctx.latest_resume.suggestions_json or "[]")
        rewritten = json.loads(ctx.latest_resume.rewritten_bullets_json or "[]")
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=(
                f"Latest resume estimated compatibility: {ctx.latest_resume.estimated_ats_score}% "
                f"(quality {ctx.latest_resume.quality_score}%). "
                f"Detected {len(extracted)} skills; missing for {ctx.target_role}: {', '.join(missing[:4]) or 'None'}."
            ),
            data={
                "has_resume": True,
                "estimated_ats_score": ctx.latest_resume.estimated_ats_score,
                "quality_score": ctx.latest_resume.quality_score,
                "extracted_count": len(extracted),
                "missing_skills": missing,
                "suggestions": suggestions,
                "rewritten_bullets": rewritten,
            },
        )


class CareerRecommendationAgent:
    name = "Career Recommendation Agent"

    def run(self, ctx: AgentContext) -> AgentResult:
        recs = compute_career_recommendations(ctx.skills, ctx.target_role)
        top = recs[0] if recs else {}
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=(
                f"Top fit role: {top.get('role', ctx.target_role)} ({top.get('fit_score', 0)}% fit). "
                f"{top.get('explanation', '')}"
            ),
            data={"top_recommendations": recs[:3]},
        )


class JobMatchingAgent:
    name = "Job Matching Agent"

    def run(self, ctx: AgentContext) -> AgentResult:
        skill_names = [s["name"] for s in ctx.skills]
        cand_text = ctx.latest_resume.summary if ctx.latest_resume else " ".join(skill_names)
        best_matches = []
        for job in ctx.jobs[:15]:
            match = match_candidate_to_job(cand_text, skill_names, f"{job.title} {job.description}", ctx.target_role)
            best_matches.append({
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "source_name": job.source_name,
                "apply_url": job.apply_url,
                "compatibility_pct": match["compatibility_pct"],
                "missing_skills": match["missing_skills"][:3],
            })
        best_matches.sort(key=lambda x: x["compatibility_pct"], reverse=True)
        top = best_matches[:3]
        summary = (
            f"Evaluated {len(ctx.jobs[:15])} real/portal listings; top match is {top[0]['title']} at {top[0]['company']} ({top[0]['compatibility_pct']}%)."
            if top
            else "No job listings cached yet; open Live Jobs to fetch real postings."
        )
        return AgentResult(agent_name=self.name, status="ok", summary=summary, data={"matches": top})


class LearningRoadmapAgent:
    name = "Learning Roadmap Agent"

    def run(self, ctx: AgentContext) -> AgentResult:
        if ctx.roadmaps:
            active = ctx.roadmaps[0]
            tasks = json.loads(active.tasks_json or "[]")
            pending = [t for t in tasks if not t.get("completed")]
            next_task = pending[0]["title"] if pending else "All tasks completed!"
            return AgentResult(
                agent_name=self.name,
                status="ok",
                summary=f"Active roadmap '{active.title}' is {active.completion_pct:.0f}% complete. Next task: {next_task}.",
                data={
                    "title": active.title,
                    "next_task": pending[0] if pending else None,
                    "upcoming_tasks": pending[:3],
                    "completion_pct": active.completion_pct,
                },
            )
        plan = generate_personalized_roadmap(ctx.target_role, 30, [s["name"] for s in ctx.skills])
        first_task = plan["tasks"][0] if plan["tasks"] else None
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=f"Suggested 30-day starter focus: {first_task['title'] if first_task else ctx.target_role}. {plan['adaptive_note']}",
            data={
                "title": plan["title"],
                "next_task": first_task,
                "upcoming_tasks": plan["tasks"][:3],
                "adaptive_note": plan["adaptive_note"],
            },
        )


class InterviewPreparationAgent:
    name = "Interview Preparation Agent"

    def run(self, ctx: AgentContext) -> AgentResult:
        if not ctx.interviews:
            return AgentResult(
                agent_name=self.name,
                status="needs_practice",
                summary=f"No completed mock interviews yet. Recommended first drill: {ctx.target_role} Technical + HR 3-question round.",
                data={"completed_count": 0},
            )
        avg = round(sum(i.overall_score for i in ctx.interviews) / len(ctx.interviews), 1)
        comm = round(sum(i.communication_score for i in ctx.interviews) / len(ctx.interviews), 1)
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=(
                f"Completed {len(ctx.interviews)} mock interview(s) with avg {avg}% (communication {comm}%). "
                "Practice timed system scenarios next."
            ),
            data={"completed_count": len(ctx.interviews), "avg_score": avg, "avg_communication": comm},
        )


class ProjectRecommendationAgent:
    name = "Project Recommendation Agent"

    async def run(self, ctx: AgentContext) -> AgentResult:
        owned = [s["name"] for s in ctx.skills]
        difficulty = "Beginner" if len(owned) < 4 else "Intermediate" if len(owned) < 8 else "Advanced"
        blueprint = await generate_project_blueprint(owned, ctx.target_role, difficulty, owned[:2])
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=f"Recommended {difficulty} portfolio project: '{blueprint['title']}' using {', '.join(blueprint['tech_stack'][:4])}.",
            data={"project": blueprint},
        )


def _match_mentioned_skills(q_low: str) -> list[str]:
    """Identify specific skills from SKILL_CATALOG referenced in the user's question."""
    matched: list[str] = []
    for skill_name, meta in SKILL_CATALOG.items():
        candidates = [skill_name.lower()] + [a.lower() for a in meta.get("aliases", [])]
        for term in candidates:
            if len(term) <= 3 and term.isalpha():
                if re.search(rf"\b{re.escape(term)}\b", q_low):
                    matched.append(skill_name)
                    break
            elif term in q_low:
                matched.append(skill_name)
                break
    return list(dict.fromkeys(matched))


class CareerMentorOrchestrator:
    """Coordinates specialized career agents using real student DB state and optional Ollama synthesis."""

    def __init__(self):
        self.resume_agent = ResumeAnalysisAgent()
        self.career_agent = CareerRecommendationAgent()
        self.job_agent = JobMatchingAgent()
        self.roadmap_agent = LearningRoadmapAgent()
        self.interview_agent = InterviewPreparationAgent()
        self.project_agent = ProjectRecommendationAgent()

    def _load_context(self, db: Session, user: User) -> AgentContext:
        skills_rows = db.query(Skill).filter(Skill.user_id == user.id).all()
        skills = [{"name": s.name, "category": s.category, "proficiency": s.proficiency} for s in skills_rows]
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
        roadmaps = (
            db.query(Roadmap)
            .filter(Roadmap.user_id == user.id)
            .order_by(Roadmap.updated_at.desc())
            .all()
        )
        jobs = db.query(JobListing).order_by(JobListing.retrieved_at.desc()).limit(25).all()
        twin = compute_digital_twin(db, user, save_snapshot=False)
        target_role = user.profile.target_role if user.profile else "Software Developer"
        return AgentContext(
            user=user,
            target_role=target_role,
            skills=skills,
            latest_resume=latest_resume,
            twin=twin,
            interviews=interviews,
            roadmaps=roadmaps,
            jobs=jobs,
        )

    def _build_tailored_fallback(
        self,
        ctx: AgentContext,
        query: str,
        intents: set[str],
        mentioned_skills: list[str],
        results_by_agent: dict[str, AgentResult],
    ) -> str:
        first_name = (ctx.user.full_name or "there").split()[0]
        owned_map = {s["name"]: s["proficiency"] for s in ctx.skills}

        if "greeting" in intents:
            return (
                f"Hi {first_name}! I'm your **SkillBridge AI Career Mentor**, currently tuned for your **{ctx.target_role}** goal "
                f"(Digital Twin readiness: **{ctx.twin['readiness_score']}%**).\n\n"
                "Ask me anything specific — for example:\n"
                "- *\"What should I learn today?\"* (your next roadmap tasks)\n"
                "- *\"Which skills am I missing?\"* (gap analysis & resources)\n"
                "- *\"Which jobs match my resume?\"* (live role compatibility)\n"
                "- *\"How can I improve my resume?\"* (ATS & bullet feedback)\n"
                "- *\"How do I learn Docker / SQL / Machine Learning?\"* (step-by-step resources)\n"
                "- *\"Recommend a project\"* (tailored portfolio blueprint)"
            )

        if "identity" in intents:
            return (
                f"Hi {first_name}! I'm **SkillBridge AI**, a 6-agent career mentor connected to your live profile, resume, roadmap, "
                "mock interviews, and job tracker.\n\n"
                "I can help you with:\n"
                "- **Skill Gap & Resource Guidance** (e.g., Python, SQL, ML, React, Docker)\n"
                "- **Daily Learning Roadmaps** based on your current progress\n"
                "- **Resume Compatibility & Bullet Rewrites**\n"
                "- **Job Matching & Career Path Fit**\n"
                "- **Mock Interview Prep & Portfolio Project Blueprints**"
            )

        if "thanks" in intents:
            next_tip = ctx.twin["suggestions"][0] if ctx.twin.get("suggestions") else "Keep building momentum on your learning roadmap!"
            return f"You're welcome, {first_name}! Whenever you're ready, your top next step is: {next_tip}"

        sections: list[str] = []

        # Specific skill/topic guidance
        if mentioned_skills:
            skill_lines = ["**Skill & Learning Resource Guidance:**"]
            for sk in mentioned_skills[:3]:
                if sk in owned_map:
                    status_str = f"Already in your profile ({owned_map[sk]}% proficiency)"
                elif sk in ctx.twin.get("missing_skills", []):
                    status_str = f"Missing core skill for **{ctx.target_role}** (high priority)"
                else:
                    status_str = "Not yet tracked in your profile"
                deps = SKILL_DEPENDENCIES.get(sk, [])
                dep_txt = f" | Prerequisites: {', '.join(deps)}" if deps else ""
                skill_lines.append(f"- **{sk}:** {status_str}{dep_txt}")
                for res in LEARNING_RESOURCES.get(sk, [])[:2]:
                    skill_lines.append(f"  - [{res['type']}] {res['title']} ({res['provider']}) — {res['url']}")
            sections.append("\n".join(skill_lines))

        # Resume tips / ATS
        if "resume" in intents:
            r_res = results_by_agent.get(self.resume_agent.name)
            if r_res and r_res.data.get("has_resume"):
                d = r_res.data
                lines = [
                    f"**Resume Analysis ({d['estimated_ats_score']}% Est. Compatibility | {d['quality_score']}% Quality):**",
                    f"- Detected **{d['extracted_count']}** skills; missing for {ctx.target_role}: {', '.join(d['missing_skills'][:4]) or 'None'}.",
                ]
                for sug in d.get("suggestions", [])[:3]:
                    lines.append(f"- Tip: {sug}")
                if d.get("rewritten_bullets"):
                    b = d["rewritten_bullets"][0]
                    lines.append(f"- Stronger bullet example: *\"{b.get('improved', '')}\"*")
                sections.append("\n".join(lines))
            else:
                sections.append(
                    "**Resume Analysis:** You haven't uploaded a resume yet. Go to **Resume Intelligence** and upload a PDF/DOCX "
                    "to unlock compatibility scoring, missing-skill detection, and bullet rewrites."
                )

        # Roadmap / Today's learning plan
        if "roadmap" in intents:
            rm_res = results_by_agent.get(self.roadmap_agent.name)
            if rm_res:
                upcoming = rm_res.data.get("upcoming_tasks", [])
                lines = [f"**Learning Plan ({rm_res.data.get('title', ctx.target_role)}):** {rm_res.summary}"]
                for t in upcoming[:3]:
                    lines.append(f"- Day {t.get('day', '?')}: {t.get('title', '')} ({t.get('skill', '')})")
                sections.append("\n".join(lines))

        # Jobs & Career Paths
        if "jobs" in intents:
            j_res = results_by_agent.get(self.job_agent.name)
            if j_res and j_res.data.get("matches"):
                lines = ["**Top Job Matches Based on Your Profile:**"]
                for m in j_res.data["matches"]:
                    miss = f" | Missing: {', '.join(m['missing_skills'])}" if m.get("missing_skills") else ""
                    lines.append(f"- **{m['title']}** at {m['company']} ({m['location']}) — **{m['compatibility_pct']}% match**{miss}")
                sections.append("\n".join(lines))
            else:
                sections.append("**Job Matching:** Open **Live Jobs & Tracker** to fetch current postings matched against your skills.")

        if "career" in intents and "jobs" not in intents:
            c_res = results_by_agent.get(self.career_agent.name)
            if c_res and c_res.data.get("top_recommendations"):
                lines = ["**Best-Fit Career Paths for Your Skills:**"]
                for rec in c_res.data["top_recommendations"]:
                    lines.append(f"- **{rec['role']} ({rec['fit_score']}% fit):** {rec['explanation']}")
                sections.append("\n".join(lines))

        # Interview Prep
        if "interview" in intents:
            iv_res = results_by_agent.get(self.interview_agent.name)
            role_focus = ROLE_PROFILES.get(ctx.target_role, ROLE_PROFILES["Software Developer"])["avg_fresher_focus"]
            if iv_res:
                lines = [
                    f"**Interview Preparation ({ctx.target_role}):** {iv_res.summary}",
                    f"- Core interviewer focus for {ctx.target_role}: {role_focus}",
                    "- Recommended next step: Open **AI Mock Interview** and practice a timed Technical or Company-Specific round.",
                ]
                sections.append("\n".join(lines))

        # Project Idea
        if "project" in intents:
            p_res = results_by_agent.get(self.project_agent.name)
            if p_res and p_res.data.get("project"):
                bp = p_res.data["project"]
                lines = [
                    f"**Recommended Portfolio Project — {bp['title']} ({bp['difficulty']}):**",
                    f"- Problem: {bp['problem_statement']}",
                    f"- Tech Stack: {', '.join(bp.get('tech_stack', []))}",
                ]
                if bp.get("roadmap"):
                    lines.append(f"- Build Plan: {' -> '.join(bp['roadmap'][:3])}")
                sections.append("\n".join(lines))

        # Readiness / Score / Gaps
        if "readiness" in intents or "gaps" in intents:
            lines = [f"**Digital Twin Readiness ({ctx.target_role}): {ctx.twin['readiness_score']}%**"]
            if ctx.twin.get("strengths"):
                lines.append(f"- Top Strengths: {', '.join(ctx.twin['strengths'])}")
            if ctx.twin.get("weaknesses"):
                lines.append(f"- Growth Areas: {', '.join(ctx.twin['weaknesses'])}")
            if ctx.twin.get("missing_skills"):
                lines.append(f"- Missing Core Skills for {ctx.target_role}: {', '.join(ctx.twin['missing_skills'])}")
            if ctx.twin.get("suggestions"):
                lines.append(f"- Next Best Action: {ctx.twin['suggestions'][0]}")
            sections.append("\n".join(lines))

        if sections:
            return "\n\n".join(sections)

        # General question fallback grounded in the student's question + role profile
        role_meta = ROLE_PROFILES.get(ctx.target_role, ROLE_PROFILES["Software Developer"])
        missing_txt = ", ".join(ctx.twin.get("missing_skills", [])[:3]) or "none"
        next_step = ctx.twin["suggestions"][0] if ctx.twin.get("suggestions") else "Continue your active learning roadmap."
        return (
            f"Regarding *\"{query}\"*, here is how it connects to your **{ctx.target_role}** goal:\n\n"
            f"- **Role Focus:** {role_meta['avg_fresher_focus']}\n"
            f"- **Your Current Readiness:** {ctx.twin['readiness_score']}% (priority missing skills: {missing_txt})\n"
            f"- **Recommended Next Step:** {next_step}\n\n"
            "If you want deeper details, try asking about a specific skill (e.g., *Python, SQL, ML, Docker*), "
            "*resume feedback*, *matching jobs*, *interview prep*, or a *project idea*."
        )

    async def handle_query(self, db: Session, user: User, query: str) -> dict:
        ctx = self._load_context(db, user)
        q_clean = re.sub(r"\s+", " ", (query or "").strip())
        q_low = q_clean.lower()
        tokens = set(re.findall(r"[a-z0-9+#./-]+", q_low))

        mentioned_skills = _match_mentioned_skills(q_low)

        domain_keywords = {
            "learn", "today", "roadmap", "study", "plan", "task", "tasks", "day", "schedule",
            "missing", "skill", "skills", "gap", "gaps", "ready", "readiness", "score", "strength", "strengths", "weak", "weakness", "twin", "progress",
            "resume", "ats", "cv", "bullet",
            "job", "jobs", "intern", "internship", "match", "apply", "company", "companies", "career", "path", "role", "roles",
            "interview", "improve", "prepare", "prep", "hr", "mock",
            "project", "projects", "build", "portfolio", "github", "idea",
        }
        has_domain = bool(tokens & domain_keywords) or bool(mentioned_skills)

        intents: set[str] = set()
        greeting_phrases = ("hi", "hello", "hey", "hii", "hlo", "helo", "namaste", "good morning", "good afternoon", "good evening", "how are you", "whats up", "what's up")
        identity_phrases = ("who are you", "what can you do", "help me", "what do you do")
        thanks_phrases = ("thanks", "thank you", "thx", "ty", "ok", "okay", "got it", "cool", "great", "nice", "awesome")

        if not has_domain and (
            any(re.search(rf"\b{re.escape(p)}\b", q_low) for p in greeting_phrases) or q_low in {"hi", "hey", "hello", "hii", "hy"}
        ):
            intents.add("greeting")
        elif not has_domain and (any(p in q_low for p in identity_phrases) or q_low == "help"):
            intents.add("identity")
        elif not has_domain and len(tokens) <= 4 and any(re.search(rf"\b{re.escape(p)}\b", q_low) for p in thanks_phrases):
            intents.add("thanks")

        if any(k in q_low for k in ["learn", "today", "roadmap", "study", "plan", "task", "schedule"]):
            intents.add("roadmap")
        if any(k in q_low for k in ["missing", "gap", "skill"]):
            intents.add("gaps")
        if any(k in q_low for k in ["ready", "readiness", "score", "strength", "weakness", "twin", "progress"]):
            intents.add("readiness")
        if any(k in q_low for k in ["resume", "ats", "cv", "bullet"]):
            intents.add("resume")
        if any(k in q_low for k in ["job", "intern", "match", "apply", "company", "hiring"]):
            intents.add("jobs")
        if any(k in q_low for k in ["career", "path", "role"]):
            intents.add("career")
        if any(k in q_low for k in ["interview", "improve", "prepare", "prep", "hr", "mock"]):
            intents.add("interview")
        if any(k in q_low for k in ["project", "build", "portfolio", "github", "idea"]):
            intents.add("project")

        selected_agents: list[AgentResult] = []
        if "greeting" in intents or "identity" in intents or "thanks" in intents:
            selected_agents.append(self.roadmap_agent.run(ctx))
        else:
            if "roadmap" in intents or mentioned_skills:
                selected_agents.append(self.roadmap_agent.run(ctx))
            if "gaps" in intents or "readiness" in intents or "career" in intents:
                selected_agents.append(self.career_agent.run(ctx))
            if "resume" in intents or "gaps" in intents:
                selected_agents.append(self.resume_agent.run(ctx))
            if "jobs" in intents:
                selected_agents.append(self.job_agent.run(ctx))
            if "interview" in intents:
                selected_agents.append(self.interview_agent.run(ctx))
            if "project" in intents:
                selected_agents.append(await self.project_agent.run(ctx))

            if not selected_agents:
                selected_agents = [
                    self.career_agent.run(ctx),
                    self.roadmap_agent.run(ctx),
                ]

        # Deduplicate agents by name while preserving order
        seen = set()
        trace = []
        results_by_agent: dict[str, AgentResult] = {}
        for res in selected_agents:
            results_by_agent[res.agent_name] = res
            if res.agent_name not in seen:
                seen.add(res.agent_name)
                trace.append({"agent": res.agent_name, "status": res.status, "summary": res.summary, "data": res.data})

        fallback_reply = self._build_tailored_fallback(ctx, q_clean, intents, mentioned_skills, results_by_agent)

        # Try optional Ollama synthesis grounded strictly in verified agent outputs
        context_blob = "\n".join(f"[{t['agent']}] {t['summary']}" for t in trace)
        ollama_prompt = (
            f"Student Name: {user.full_name}\n"
            f"Target Role: {ctx.target_role}\n"
            f"Digital Twin Readiness: {ctx.twin['readiness_score']}%\n"
            f"Agent Findings:\n{context_blob}\n\n"
            f"Student Question: {query}\n"
            f"Answer the student's exact message directly and naturally (greet briefly if they greeted, otherwise answer in 3-6 concise points grounded in the findings). Never invent jobs or scores."
        )
        ai_reply, used_ollama = await ollama_client.generate(
            ollama_prompt,
            "You are SkillBridge AI Career Mentor. Be accurate, conversational, actionable, and encouraging.",
        )

        final_reply = ai_reply if (used_ollama and ai_reply) else fallback_reply
        return {
            "reply": final_reply,
            "used_ollama": used_ollama,
            "readiness_score": ctx.twin["readiness_score"],
            "agent_trace": trace,
        }


orchestrator = CareerMentorOrchestrator()
