# SkillBridge AI — Next-Generation Career Intelligence & Placement Platform

SkillBridge AI upgrades the original SkillBridge Career Mentor into a full-stack, dark-futuristic AI career command center built with **React + Tailwind CSS + Recharts + Framer Motion + FastAPI + SQLite + PyMuPDF + python-docx + Scikit-learn**, with optional local LLM intelligence via **Ollama** and full rule-based / NLP fallbacks when Ollama is offline.

---

## Architecture & Folder Structure

```text
SkillBridge-ChatBot-AI-Career-Mentor-main/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   └── orchestrator.py      # 6-Agent Career Mentor Orchestrator
│   │   ├── routers/
│   │   │   ├── auth_profile.py      # Auth, Student Profile, Skills, Notifications
│   │   │   ├── resume_matching.py   # Resume Intelligence & Job Match Engine
│   │   │   ├── learning_interview.py# 30/60/90 Roadmaps & Mock Interviews
│   │   │   └── jobs_projects_agents.py # Live Jobs, Tracker, Digital Twin, Analytics, Agents
│   │   ├── services/
│   │   │   ├── career_engine.py     # Digital Twin, Explainable Career Recs, Skill Graph
│   │   │   ├── gamification.py      # XP, streaks, achievement badges
│   │   │   ├── interview_service.py # 9-category interview bank + Ollama/rubric evaluator
│   │   │   ├── jobs_service.py      # Live public APIs/RSS + official Indian career portals
│   │   │   ├── knowledge_base.py    # Skill taxonomy, dependencies, YouTube & doc paths
│   │   │   ├── ollama_client.py     # Optional local Ollama connector
│   │   │   ├── project_service.py   # AI Project Blueprint Generator
│   │   │   ├── resume_analyzer.py   # PyMuPDF + python-docx + bullet rewriter
│   │   │   └── roadmap_service.py   # Adaptive 30/60/90-day timeline generator
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py                  # API + optional static SPA serving from dist/
│   │   ├── models.py
│   │   ├── security.py              # bcrypt, JWT, rate limiting, filename sanitization
│   │   └── seed.py                  # Demo student account (demo@skillbridge.ai)
│   ├── tests/
│   │   └── test_api.py              # End-to-end API verification suite
│   └── requirements.txt
├── src/
│   ├── api/client.js
│   ├── components/
│   │   ├── CyberUI.jsx
│   │   └── Layout.jsx
│   ├── context/AuthContext.jsx
│   ├── pages/                       # Connected career intelligence modules
│   ├── App.jsx
│   ├── index.css
│   └── main.jsx
├── .dockerignore
├── .env.example
├── Dockerfile
├── index.html
├── package.json
├── render.yaml
├── vercel.json
└── vite.config.js
```

---

## Windows Installation & Startup Instructions

### Prerequisites
- **Node.js** 18+ (`node -v`)
- **Python** 3.11+ (`python --version`)
- Optional: **Ollama** (`https://ollama.com`) for local LLM synthesis

### 1. Configure Environment (Optional)
Copy `.env.example` to `.env` if you want custom secrets or Ollama URLs:
```powershell
Copy-Item .env.example .env
```

### 2. Backend Setup & Startup (Windows PowerShell)
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

# Start FastAPI backend on http://127.0.0.1:8000
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```
SQLite (`backend\skillbridge.db`) initializes automatically on first startup and seeds the optional demo account:
- **Email:** `demo@skillbridge.ai`
- **Password:** `SkillBridge@2026`

### 3. Frontend Setup & Startup (New PowerShell Window)
```powershell
npm install
npm run dev
```
Open `http://localhost:5173` in Chrome or Microsoft Edge (recommended for Web Speech API voice features).

---

## Optional Ollama Local AI Setup

SkillBridge AI works **100% without paid API keys or Ollama** via its TF-IDF + NLP + rule-based engine. To enable hybrid local LLM reasoning:
1. Install Ollama from `https://ollama.com`.
2. Pull a lightweight local model:
   ```powershell
   ollama pull llama3.2
   ```
3. Ensure Ollama is running (`http://localhost:11434`). The top navigation bar badge automatically switches from `NLP + Rule Engine Active` to `Ollama (llama3.2)`.

---

## Testing Instructions

### Backend Integration & Sandbox Tests
```powershell
backend\.venv\Scripts\pytest.exe backend\tests\test_api.py -v
```

### Frontend Production Build Check
```powershell
npm run build
```

---

## Implemented Feature Checklist

- [x] **Module 1:** Student Profile, JWT Auth, Skills Inventory, Saved Portfolio Projects
- [x] **Module 2:** AI Resume Intelligence (PyMuPDF PDF + python-docx DOCX upload, text paste, section extraction, estimated compatibility score with clear disclaimer, bullet rewriting, downloadable `.md` report)
- [x] **Module 3:** Smart Job Matching Engine (TF-IDF + skill overlap, matched/missing skills, eligibility observations)
- [x] **Module 4:** Adaptive Learning Roadmap (30/60/90-day visual timeline, milestones, task completion tracking, YouTube Learning Paths & official docs)
- [x] **Module 5:** AI Mock Interview Simulator (9 categories, timed 1-question-at-a-time flow, TTS question reader, structured feedback, improved answer suggestions)
- [x] **Module 6:** Career Readiness Digital Twin (8-axis radar, maturity levels, transparent formula breakdown, progression snapshots)
- [x] **Module 7:** AI Project Generator (Beginner/Intermediate/Advanced blueprints, modules, roadmap, GitHub README, save to portfolio)
- [x] **Module 8:** Explainable Career Recommendation Engine (7 tech roles with transparent skill gaps)
- [x] **Module 9:** Live Job & Internship Intelligence (Remotive API, Arbeitnow API, WeWorkRemotely RSS, plus Official Indian/Bengaluru/Mysuru portals, source/freshness labels, never fabricated)
- [x] **Module 10:** Voice-Enabled AI Career Mentor (Saved Chats sidebar, fresh workspace on refresh, Web Speech STT/TTS + text fallback)
- [x] **Module 11:** Career Growth Gamification (XP, streaks, achievement badges, leaderboard)
- [x] **Module 12:** Advanced Analytics (readiness, resume, mock interview performance, application funnel, weekly XP charts)
- [x] **Module 13:** Agentic AI Career Mentor (6 specialized agents + intent-aware orchestrator)
- [x] **Innovations:** Interactive Skill Graph, AI Career Command Center, Smart Application Tracker, Personalized Weekly Career Report

---

## Known Limitations

- **ATS Compatibility Score:** Heuristic estimate computed from role skill coverage, section presence, and impact metrics — not an official proprietary ATS score.
- **Voice Recognition:** Browser `SpeechRecognition` (used in AI Career Mentor) works best in Chrome/Edge on `localhost` or HTTPS; Firefox/unsupported browsers automatically use text fallback.
- **Live Job APIs:** Public job feeds depend on internet connectivity and upstream rate limits; when offline, cached entries and verified official portal references remain accessible.

---

## Deployment Guide (Deploy Anywhere)

### Option A: Single-Service Docker / Render / Railway / Fly.io (Recommended)
A multi-stage `Dockerfile` and `render.yaml` are included. They build the React/Vite frontend into `dist/` and serve both the API (`/api/*`) and SPA from FastAPI on `$PORT`:
```bash
docker build -t skillbridge-ai .
docker run -p 8000:8000 -e SECRET_KEY="your-random-secret" -e OLLAMA_ENABLED="false" skillbridge-ai
```

### Option B: Split Frontend (Vercel) + Backend (Render)
- **Frontend (Vercel):** Root directory `.`, build command `npm run build`, output directory `dist`, environment variable `VITE_API_BASE_URL=https://your-backend-url.onrender.com/api` (`vercel.json` handles SPA routing).
- **Backend (Render):** Root directory `backend`, build command `pip install -r requirements.txt`, start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, and configure `SECRET_KEY`, `OLLAMA_ENABLED=false`, and `CORS_ORIGINS`.
