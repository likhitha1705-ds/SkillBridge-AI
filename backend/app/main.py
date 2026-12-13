from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .config import settings
from .database import SessionLocal, init_db
from .routers import auth_profile, jobs_projects_agents, learning_interview, resume_matching
from .seed import seed_demo_data


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="2.0.0",
    description="Next-Generation AI Career Intelligence & Placement Platform",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS + ["http://localhost:5174", "http://127.0.0.1:5174"],
    allow_origin_regex=r"https://.*\.(vercel\.app|onrender\.com|netlify\.app|railway\.app|fly\.dev)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_profile.router)
app.include_router(resume_matching.router)
app.include_router(learning_interview.router)
app.include_router(jobs_projects_agents.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": settings.APP_NAME, "version": "2.0.0"}


DIST_DIR = Path(__file__).resolve().parents[2] / "dist"
if (DIST_DIR / "index.html").is_file():
    assets_dir = DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(status_code=404, detail="Not found")
        candidate = (DIST_DIR / full_path).resolve()
        if full_path and candidate.is_file() and candidate.is_relative_to(DIST_DIR.resolve()):
            return FileResponse(str(candidate))
        return FileResponse(str(DIST_DIR / "index.html"))
