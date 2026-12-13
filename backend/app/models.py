from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    password_hash = Column(String(255), nullable=False)
    xp_points = Column(Integer, default=120, nullable=False)
    streak_days = Column(Integer, default=1, nullable=False)
    last_active_date = Column(String(20), default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    skills = relationship("Skill", back_populates="user", cascade="all, delete-orphan")
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    roadmaps = relationship("Roadmap", back_populates="user", cascade="all, delete-orphan")
    interview_sessions = relationship("InterviewSession", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("ProjectIdea", back_populates="user", cascade="all, delete-orphan")
    applications = relationship("JobApplication", back_populates="user", cascade="all, delete-orphan")
    achievements = relationship("Achievement", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    degree = Column(String(150), default="B.E. / B.Tech in Computer Science")
    college = Column(String(200), default="")
    graduation_year = Column(String(20), default="2026")
    cgpa = Column(String(20), default="8.2")
    experience_level = Column(String(40), default="Fresher / Student")
    target_role = Column(String(100), default="Software Developer")
    preferred_locations = Column(String(250), default="Bengaluru, Mysuru, Remote")
    interests_json = Column(Text, default='["Backend Engineering", "AI/ML", "Full Stack"]')
    bio = Column(Text, default="")
    github_url = Column(String(255), default="")
    linkedin_url = Column(String(255), default="")
    portfolio_url = Column(String(255), default="")
    weekly_goal_hours = Column(Integer, default=12)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="profile")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name = Column(String(80), nullable=False)
    category = Column(String(60), default="Programming")
    proficiency = Column(Integer, default=60)  # 0-100
    source = Column(String(40), default="manual")  # manual | resume | assessment
    verified = Column(Boolean, default=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="skills")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    filename = Column(String(255), nullable=False)
    stored_path = Column(String(500), nullable=False)
    file_type = Column(String(20), nullable=False)
    extracted_text = Column(Text, default="")
    uploaded_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="resumes")
    analyses = relationship("ResumeAnalysis", back_populates="resume", cascade="all, delete-orphan")


class ResumeAnalysis(Base):
    __tablename__ = "resume_analyses"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    target_role = Column(String(100), default="Software Developer")
    estimated_ats_score = Column(Integer, default=0)
    quality_score = Column(Integer, default=0)
    extracted_skills_json = Column(Text, default="[]")
    missing_skills_json = Column(Text, default="[]")
    education_json = Column(Text, default="[]")
    experience_json = Column(Text, default="[]")
    projects_json = Column(Text, default="[]")
    suggestions_json = Column(Text, default="[]")
    rewritten_bullets_json = Column(Text, default="[]")
    summary = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    resume = relationship("Resume", back_populates="analyses")


class JobListing(Base):
    __tablename__ = "job_listings"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(200), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    company = Column(String(150), nullable=False)
    location = Column(String(150), default="Remote")
    work_mode = Column(String(40), default="Remote")  # Remote | Hybrid | On-site
    job_type = Column(String(60), default="Full-time")  # Full-time | Internship | Fresher
    source_name = Column(String(80), nullable=False)
    source_type = Column(String(40), default="live")  # live | cached | portal_reference
    apply_url = Column(String(500), nullable=False)
    description = Column(Text, default="")
    skills_json = Column(Text, default="[]")
    eligibility = Column(String(250), default="Open to graduates / early-career applicants")
    is_indian_hub = Column(Boolean, default=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow)
    freshness_status = Column(String(40), default="Fresh")


class SavedJob(Base):
    __tablename__ = "saved_jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    job_listing_id = Column(Integer, ForeignKey("job_listings.id"), nullable=False)
    saved_at = Column(DateTime(timezone=True), default=utcnow)


class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    job_listing_id = Column(Integer, ForeignKey("job_listings.id"), nullable=True)
    company = Column(String(150), nullable=False)
    role = Column(String(150), nullable=False)
    status = Column(String(40), default="Saved")  # Saved | Applied | Interview | Offer | Rejected
    applied_date = Column(String(30), default="")
    interview_date = Column(String(30), default="")
    follow_up_date = Column(String(30), default="")
    apply_url = Column(String(500), default="")
    notes = Column(Text, default="")
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="applications")


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    target_role = Column(String(100), nullable=False)
    duration_days = Column(Integer, default=30)
    title = Column(String(200), nullable=False)
    tasks_json = Column(Text, default="[]")
    milestones_json = Column(Text, default="[]")
    resources_json = Column(Text, default="[]")
    completion_pct = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="roadmaps")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    category = Column(String(60), nullable=False)
    difficulty = Column(String(30), default="Intermediate")
    target_company = Column(String(100), default="General Tech")
    status = Column(String(30), default="in_progress")
    questions_json = Column(Text, default="[]")
    overall_score = Column(Float, default=0.0)
    communication_score = Column(Float, default=0.0)
    technical_score = Column(Float, default=0.0)
    summary_feedback = Column(Text, default="")
    started_at = Column(DateTime(timezone=True), default=utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="interview_sessions")
    answers = relationship("InterviewAnswer", back_populates="session", cascade="all, delete-orphan")


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), index=True, nullable=False)
    question_index = Column(Integer, nullable=False)
    question_text = Column(Text, nullable=False)
    user_answer = Column(Text, nullable=False)
    answer_mode = Column(String(20), default="text")  # text | voice
    evaluation_score = Column(Float, default=0.0)
    correctness_feedback = Column(Text, default="")
    communication_feedback = Column(Text, default="")
    improved_answer = Column(Text, default="")
    duration_seconds = Column(Integer, default=60)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    session = relationship("InterviewSession", back_populates="answers")


class ProjectIdea(Base):
    __tablename__ = "project_ideas"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    difficulty = Column(String(30), default="Intermediate")
    category = Column(String(80), default="Full Stack")
    problem_statement = Column(Text, default="")
    objectives_json = Column(Text, default="[]")
    tech_stack_json = Column(Text, default="[]")
    modules_json = Column(Text, default="[]")
    roadmap_json = Column(Text, default="[]")
    expected_output = Column(Text, default="")
    github_readme = Column(Text, default="")
    enhancements_json = Column(Text, default="[]")
    is_saved_to_portfolio = Column(Boolean, default=False)
    github_link = Column(String(300), default="")
    status = Column(String(40), default="Planned")  # Planned | In Progress | Completed
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="projects")


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    badge_code = Column(String(60), nullable=False)
    title = Column(String(120), nullable=False)
    description = Column(String(255), nullable=False)
    category = Column(String(60), default="Milestone")
    xp_reward = Column(Integer, default=50)
    unlocked_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="achievements")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    activity_type = Column(String(60), nullable=False)
    title = Column(String(200), nullable=False)
    xp_earned = Column(Integer, default=10)
    score = Column(Float, nullable=True)
    metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(40), default="info")
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="notifications")


class DigitalTwinSnapshot(Base):
    __tablename__ = "digital_twin_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    readiness_score = Column(Float, default=0.0)
    dimensions_json = Column(Text, default="{}")
    strengths_json = Column(Text, default="[]")
    weaknesses_json = Column(Text, default="[]")
    calculation_breakdown_json = Column(Text, default="{}")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class MentorSession(Base):
    __tablename__ = "mentor_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(160), nullable=False, default="New Career Chat")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    messages = relationship("MentorConversation", back_populates="session", cascade="all, delete-orphan")


class MentorConversation(Base):
    __tablename__ = "mentor_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    session_id = Column(Integer, ForeignKey("mentor_sessions.id"), index=True, nullable=True)
    role = Column(String(20), nullable=False)  # user | assistant
    message = Column(Text, nullable=False)
    agent_trace_json = Column(Text, default="[]")
    used_ollama = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    session = relationship("MentorSession", back_populates="messages")

