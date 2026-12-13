from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import settings

connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    future=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()


def get_db():
    """Yield a transactional database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all database tables if they do not exist and apply lightweight schema migrations."""
    from . import models  # noqa: F401
    Base.metadata.create_all(bind=engine)

    # Ensure legacy SQLite mentor_conversations tables get session_id and migrate orphan messages
    if settings.DATABASE_URL.startswith("sqlite"):
        with engine.begin() as conn:
            cols = [row[1] for row in conn.execute(text("PRAGMA table_info(mentor_conversations)")).fetchall()]
            if "session_id" not in cols:
                conn.execute(text("ALTER TABLE mentor_conversations ADD COLUMN session_id INTEGER REFERENCES mentor_sessions(id)"))

            orphan_users = conn.execute(
                text("SELECT DISTINCT user_id FROM mentor_conversations WHERE session_id IS NULL")
            ).fetchall()
            for (uid,) in orphan_users:
                first_user_msg = conn.execute(
                    text(
                        "SELECT message FROM mentor_conversations "
                        "WHERE user_id = :uid AND session_id IS NULL AND role = 'user' "
                        "ORDER BY created_at ASC, id ASC LIMIT 1"
                    ),
                    {"uid": uid},
                ).fetchone()
                raw_title = (first_user_msg[0] if first_user_msg else "Saved Career Chat").strip()
                title = (raw_title[:57] + "...") if len(raw_title) > 60 else raw_title
                res = conn.execute(
                    text(
                        "INSERT INTO mentor_sessions (user_id, title, created_at, updated_at) "
                        "VALUES (:uid, :title, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
                    ),
                    {"uid": uid, "title": title or "Saved Career Chat"},
                )
                sid = res.lastrowid
                conn.execute(
                    text("UPDATE mentor_conversations SET session_id = :sid WHERE user_id = :uid AND session_id IS NULL"),
                    {"sid": sid, "uid": uid},
                )

