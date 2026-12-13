from .ollama_client import ollama_client

PROJECT_TEMPLATES = {
    "Beginner": {
        "Software Developer": {
            "title": "Smart Expense & Budget CLI + REST Tracker",
            "category": "Backend & Database",
            "problem_statement": "Students struggle to categorize daily hostel, commute, and textbook expenses and forecast monthly balances.",
            "objectives": [
                "Design a normalized SQLite schema for transactions and categories",
                "Build CRUD REST endpoints with input validation",
                "Export monthly category spend summaries as CSV/JSON",
            ],
            "tech_stack": ["Python", "FastAPI", "SQLite", "Pytest", "Git"],
            "modules": [
                {"name": "Auth & User Ledger", "desc": "Simple token-protected personal ledger."},
                {"name": "Category & Budget Rules", "desc": "Alert thresholds when spending exceeds budget."},
                {"name": "Analytics Exporter", "desc": "Monthly breakdown by category and payment mode."},
            ],
            "roadmap": ["Day 1-2: DB Schema & Models", "Day 3-4: FastAPI CRUD", "Day 5: Reporting & Unit Tests", "Day 6: Docs & GitHub Release"],
            "expected_output": "Working FastAPI backend with Swagger UI, SQLite storage, and automated pytest coverage.",
            "enhancements": ["Add recurring subscription reminders", "Build React chart dashboard", "Containerize with Docker"],
        },
        "Data Analyst": {
            "title": "Campus Placement & Skill Trend Explorer",
            "category": "Data Analytics",
            "problem_statement": "Students lack clear visibility into which skills correlate with technical interview shortlists.",
            "objectives": [
                "Clean and normalize structured CSV placement datasets with Pandas",
                "Run SQL cohort queries across branches, CGPA bands, and skill tags",
                "Generate visual distribution charts and summary insights",
            ],
            "tech_stack": ["Python", "Pandas", "SQLite", "Matplotlib", "Jupyter"],
            "modules": [
                {"name": "ETL Cleaner", "desc": "Handle missing values, duplicate rows, and standardized skill names."},
                {"name": "SQL Insight Engine", "desc": "Window-function ranking of top skills by domain."},
                {"name": "Executive Dashboard", "desc": "Clear visual breakdown of readiness factors."},
            ],
            "roadmap": ["Day 1-2: Data Cleaning", "Day 3-4: SQL Aggregations", "Day 5: Visualization", "Day 6: Report & README"],
            "expected_output": "Reproducible analysis notebook, SQL script pack, and exportable insight report.",
            "enhancements": ["Add interactive Streamlit/React filters", "Automate weekly CSV ingestion"],
        },
    },
    "Intermediate": {
        "Full Stack Developer": {
            "title": "Real-Time Collaborative Study Room & Kanban Board",
            "category": "Full Stack Web",
            "problem_statement": "Peer study groups lose track of shared coding problems, revision notes, and accountability milestones.",
            "objectives": [
                "Build JWT-authenticated study workspaces with role permissions",
                "Implement drag-free/accessible Kanban task tracking with REST persistence",
                "Add Pomodoro focus timer and shared markdown revision notes",
            ],
            "tech_stack": ["React", "Tailwind CSS", "FastAPI", "SQLite", "WebSockets"],
            "modules": [
                {"name": "Workspace Auth", "desc": "JWT sessions and invite codes for peer cohorts."},
                {"name": "Kanban & Timer Engine", "desc": "Persistent task states + synchronized session timer."},
                {"name": "Revision Analytics", "desc": "Weekly velocity chart per topic."},
            ],
            "roadmap": ["Week 1: Schema & Auth", "Week 2: React UI & Kanban", "Week 3: Live Sync & Tests", "Week 4: Deploy & Polish"],
            "expected_output": "Deployed full-stack web app with responsive dark UI and live persistence.",
            "enhancements": ["Add WebRTC audio rooms", "Export revision sheets to PDF"],
        },
        "AI/ML Engineer": {
            "title": "Explainable Resume-to-Role Semantic Matcher",
            "category": "Applied NLP",
            "problem_statement": "Generic keyword counters fail to explain why a candidate fits a technical role and which gaps matter most.",
            "objectives": [
                "Extract clean text from PDF/DOCX resumes using PyMuPDF",
                "Compute TF-IDF + cosine similarity weighted against role skill taxonomies",
                "Surface transparent gap explanations and prioritized learning recommendations",
            ],
            "tech_stack": ["Python", "FastAPI", "Scikit-learn", "PyMuPDF", "React"],
            "modules": [
                {"name": "Document Ingestion", "desc": "Secure PDF/DOCX parser with section segmentation."},
                {"name": "NLP Scoring Engine", "desc": "TF-IDF vectorization + skill graph weighting."},
                {"name": "Explainability Layer", "desc": "Human-readable breakdown of strengths and missing skills."},
            ],
            "roadmap": ["Week 1: PDF Parser", "Week 2: TF-IDF & Evaluation", "Week 3: API & UI", "Week 4: Benchmark Tests"],
            "expected_output": "End-to-end NLP service with benchmark test suite and interactive UI.",
            "enhancements": ["Plug in local Ollama LLM for bullet rewrites", "Add sentence-transformer embeddings"],
        },
    },
    "Advanced": {
        "Software Developer": {
            "title": "Distributed Rate-Limited Webhook & Job Queue Engine",
            "category": "Systems & Backend",
            "problem_statement": "Modern SaaS platforms need reliable asynchronous job execution with retries, dead-letter queues, and backpressure.",
            "objectives": [
                "Implement persistent job queue with exponential backoff retries",
                "Enforce token-bucket rate limiting per tenant API key",
                "Expose real-time worker health metrics and dead-letter replay",
            ],
            "tech_stack": ["Python", "FastAPI", "SQLite/PostgreSQL", "AsyncIO", "Docker", "Pytest"],
            "modules": [
                {"name": "Scheduler & Worker Pool", "desc": "Concurrent async workers claiming jobs atomically."},
                {"name": "Rate Limiter Middleware", "desc": "Sliding-window / token-bucket limiter with headers."},
                {"name": "Observability Console", "desc": "Latency percentiles, retry counts, and DLQ inspector."},
            ],
            "roadmap": ["Week 1: Queue & Locking", "Week 2: Retry & DLQ", "Week 3: Rate Limiter & Load Test", "Week 4: Docker & Docs"],
            "expected_output": "Production-grade job runner handling 500+ queued tasks with deterministic retry guarantees.",
            "enhancements": ["Swap SQLite queue backend for Redis Streams", "Add Prometheus /metrics endpoint"],
        },
    },
}


async def generate_project_blueprint(
    skills: list[str],
    target_role: str,
    difficulty: str,
    preferred_tech: list[str],
) -> dict:
    """Generate a comprehensive, portfolio-ready project blueprint tailored to the student."""
    diff = difficulty if difficulty in ("Beginner", "Intermediate", "Advanced") else "Intermediate"
    role_bucket = PROJECT_TEMPLATES.get(diff, PROJECT_TEMPLATES["Intermediate"])
    base = role_bucket.get(target_role) or next(iter(role_bucket.values()))

    merged_stack = list(dict.fromkeys((preferred_tech or []) + base["tech_stack"] + skills[:2]))[:7]
    title = base["title"]
    if preferred_tech:
        title = f"{base['title']} ({preferred_tech[0]} Edition)"

    readme = (
        f"# {title}\n\n"
        f"**Target Role:** {target_role} | **Level:** {diff}\n\n"
        f"## Problem Statement\n{base['problem_statement']}\n\n"
        f"## Tech Stack\n" + ", ".join(merged_stack) + "\n\n"
        f"## Key Objectives\n" + "\n".join(f"- {o}" for o in base["objectives"]) + "\n\n"
        f"## Architecture Modules\n" + "\n".join(f"- **{m['name']}**: {m['desc']}" for m in base["modules"]) + "\n\n"
        f"## Expected Outcome\n{base['expected_output']}\n"
    )

    # Optional Ollama customization
    prompt = (
        f"Tailor a 1-sentence engineering twist for a {diff} {target_role} project titled '{title}' "
        f"using {', '.join(merged_stack)}."
    )
    twist, used_ollama = await ollama_client.generate(prompt, "Be concise and technical.")
    problem = base["problem_statement"]
    if used_ollama and twist:
        problem = f"{problem} Custom focus: {twist[:220]}"

    return {
        "title": title,
        "difficulty": diff,
        "category": base["category"],
        "problem_statement": problem,
        "objectives": base["objectives"],
        "tech_stack": merged_stack,
        "modules": base["modules"],
        "roadmap": base["roadmap"],
        "expected_output": base["expected_output"],
        "github_readme": readme,
        "enhancements": base["enhancements"],
        "used_ollama": used_ollama,
    }

