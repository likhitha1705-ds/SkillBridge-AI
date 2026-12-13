import json
import re
from datetime import datetime, timezone
import feedparser
import httpx
from sqlalchemy.orm import Session
from ..models import JobListing
from .resume_analyzer import extract_skills_from_text

# Verified official career portals / Indian tech hubs (strictly labeled as portal_reference, never fake job postings)
OFFICIAL_INDIAN_PORTALS = [
    {
        "external_id": "portal-ncs-india",
        "title": "National Career Service (NCS) - India Fresher & IT Opportunities",
        "company": "Ministry of Labour & Employment, Govt. of India",
        "location": "Bengaluru, Mysuru, Pan-India",
        "work_mode": "On-site / Hybrid",
        "job_type": "Fresher / Internship",
        "source_name": "National Career Service (Official)",
        "source_type": "portal_reference",
        "apply_url": "https://www.ncs.gov.in/",
        "description": "Official Government of India career portal aggregating verified fresher, graduate, and IT opportunities across Bengaluru, Mysuru, and Karnataka.",
        "skills": ["Python", "Java", "SQL", "Communication & Soft Skills"],
        "eligibility": "Graduates & final-year students across India",
        "is_indian_hub": True,
    },
    {
        "external_id": "portal-aicte-internship",
        "title": "AICTE National Internship Portal (Tech & Engineering)",
        "company": "AICTE India",
        "location": "Bengaluru, Mysuru, Remote India",
        "work_mode": "Hybrid / On-site / Remote",
        "job_type": "Internship",
        "source_name": "AICTE Internship Portal (Official)",
        "source_type": "portal_reference",
        "apply_url": "https://internship.aicte-india.org/",
        "description": "Official AICTE internship portal listing verified industry and government technology internships for Indian engineering & degree students.",
        "skills": ["Python", "Web Development", "SQL", "Machine Learning"],
        "eligibility": "Indian undergraduate / postgraduate students",
        "is_indian_hub": True,
    },
    {
        "external_id": "portal-infosys-mysuru",
        "title": "Infosys Early Career & Mysuru Campus Programs",
        "company": "Infosys",
        "location": "Mysuru & Bengaluru, Karnataka",
        "work_mode": "On-site / Hybrid",
        "job_type": "Fresher",
        "source_name": "Infosys Official Careers",
        "source_type": "portal_reference",
        "apply_url": "https://www.infosys.com/careers/",
        "description": "Official Infosys careers portal featuring fresher engineering programs, InfyTQ pathways, and Mysuru/Bengaluru openings.",
        "skills": ["Java", "Python", "SQL", "Data Structures & Algorithms"],
        "eligibility": "B.E./B.Tech/MCA/B.Sc graduates",
        "is_indian_hub": True,
    },
    {
        "external_id": "portal-tcs-nextstep",
        "title": "TCS NextStep & Fresher Hiring Portal",
        "company": "Tata Consultancy Services (TCS)",
        "location": "Bengaluru, Mysuru, Pan-India",
        "work_mode": "On-site / Hybrid",
        "job_type": "Fresher",
        "source_name": "TCS Official Careers",
        "source_type": "portal_reference",
        "apply_url": "https://www.tcs.com/careers/india",
        "description": "Official TCS India fresher and early-career recruitment portal (NQT, Digital, Prime, and Ninja tracks).",
        "skills": ["Python", "Java", "SQL", "Data Structures & Algorithms"],
        "eligibility": "Graduating & recent engineering/science students",
        "is_indian_hub": True,
    },
]


def _classify_work_mode(text: str) -> str:
    low = (text or "").lower()
    if "remote" in low or "worldwide" in low or "anywhere" in low:
        return "Remote"
    if "hybrid" in low:
        return "Hybrid"
    return "On-site"


def _classify_job_type(text: str) -> str:
    low = (text or "").lower()
    if "intern" in low:
        return "Internship"
    if any(k in low for k in ["fresher", "junior", "entry", "graduate", "associate"]):
        return "Fresher"
    return "Full-time"


def _is_india_relevant(text: str) -> bool:
    low = (text or "").lower()
    return any(k in low for k in ["india", "bengaluru", "bangalore", "mysuru", "mysore", "karnataka", "hyderabad", "pune", "remote", "worldwide", "apac"])


async def fetch_live_jobs(db: Session, force_refresh: bool = False) -> dict:
    """Fetch real listings from accessible public APIs/RSS feeds + official portal references. Never fabricates listings."""
    # Ensure official portal references exist
    now = datetime.now(timezone.utc)
    for portal in OFFICIAL_INDIAN_PORTALS:
        existing = db.query(JobListing).filter(JobListing.external_id == portal["external_id"]).first()
        if not existing:
            db.add(
                JobListing(
                    external_id=portal["external_id"],
                    title=portal["title"],
                    company=portal["company"],
                    location=portal["location"],
                    work_mode=portal["work_mode"],
                    job_type=portal["job_type"],
                    source_name=portal["source_name"],
                    source_type="portal_reference",
                    apply_url=portal["apply_url"],
                    description=portal["description"],
                    skills_json=json.dumps(portal["skills"]),
                    eligibility=portal["eligibility"],
                    is_indian_hub=True,
                    retrieved_at=now,
                    freshness_status="Official Portal",
                )
            )
    db.commit()

    # Check recent cached live entries (under 2 hours old) unless force_refresh
    existing_live = db.query(JobListing).filter(JobListing.source_type == "live").all()
    if existing_live and not force_refresh:
        newest = max((j.retrieved_at for j in existing_live if j.retrieved_at), default=None)
        if newest:
            newest_aware = newest if newest.tzinfo else newest.replace(tzinfo=timezone.utc)
            if (now - newest_aware).total_seconds() < 7200:
                return {"fetched_new": 0, "sources_checked": ["cache"], "status": "cached"}

    fetched_count = 0
    sources_ok = []
    errors = []
    seen_ext_ids: set[str] = {
        row[0] for row in db.query(JobListing.external_id).all()
    }

    async with httpx.AsyncClient(timeout=10.0, headers={"User-Agent": "SkillBridgeAI-CareerMentor/1.0"}) as client:
        # 1. Remotive Public Jobs API (Software Dev, Data, QA)
        for cat in ["software-dev", "data", "qa"]:
            try:
                resp = await client.get(f"https://remotive.com/api/remote-jobs?category={cat}&limit=10")
                if resp.status_code == 200:
                    jobs = resp.json().get("jobs", [])
                    sources_ok.append(f"Remotive ({cat})")
                    for item in jobs[:10]:
                        ext_id = f"remotive-{item.get('id')}"
                        if not item.get("url") or ext_id in seen_ext_ids:
                            if ext_id in seen_ext_ids:
                                existing = db.query(JobListing).filter(JobListing.external_id == ext_id).first()
                                if existing:
                                    existing.retrieved_at = now
                                    existing.freshness_status = "Live"
                            continue
                        seen_ext_ids.add(ext_id)
                        loc = item.get("candidate_required_location") or "Worldwide / Remote"
                        raw_desc = re.sub(r"<[^>]+>", " ", item.get("description", ""))
                        clean_desc = re.sub(r"\s+", " ", raw_desc).strip()[:500]
                        skills = [s["name"] for s in extract_skills_from_text(f"{item.get('title', '')} {clean_desc}")]
                        db.add(
                                JobListing(
                                    external_id=ext_id,
                                    title=item.get("title", "Software Role")[:190],
                                    company=item.get("company_name", "Unknown")[:140],
                                    location=loc[:140],
                                    work_mode="Remote",
                                    job_type=_classify_job_type(f"{item.get('title', '')} {item.get('job_type', '')}"),
                                    source_name="Remotive Public API",
                                    source_type="live",
                                    apply_url=item.get("url"),
                                    description=clean_desc,
                                    skills_json=json.dumps(skills),
                                    eligibility=f"Candidate location: {loc}",
                                    is_indian_hub=_is_india_relevant(loc),
                                    retrieved_at=now,
                                    freshness_status="Live",
                                )
                            )
                        fetched_count += 1
            except Exception as exc:
                errors.append(f"Remotive ({cat}): {exc}")

        # 2. Arbeitnow Public Job Board API
        try:
            resp = await client.get("https://www.arbeitnow.com/api/job-board-api")
            if resp.status_code == 200:
                items = resp.json().get("data", [])[:15]
                sources_ok.append("Arbeitnow API")
                for item in items:
                    slug = item.get("slug") or item.get("url")
                    if not slug or not item.get("url"):
                        continue
                    ext_id = f"arbeitnow-{slug[:140]}"
                    if ext_id in seen_ext_ids:
                        existing = db.query(JobListing).filter(JobListing.external_id == ext_id).first()
                        if existing:
                            existing.retrieved_at = now
                            existing.freshness_status = "Live"
                        continue
                    seen_ext_ids.add(ext_id)
                    raw_desc = re.sub(r"<[^>]+>", " ", item.get("description", ""))
                    clean_desc = re.sub(r"\s+", " ", raw_desc).strip()[:500]
                    loc = item.get("location") or ("Remote" if item.get("remote") else "Global")
                    skills = [s["name"] for s in extract_skills_from_text(f"{item.get('title', '')} {clean_desc} {' '.join(item.get('tags', []))}")]
                    db.add(
                            JobListing(
                                external_id=ext_id,
                                title=item.get("title", "Tech Role")[:190],
                                company=item.get("company_name", "Employer")[:140],
                                location=loc[:140],
                                work_mode="Remote" if item.get("remote") else _classify_work_mode(clean_desc),
                                job_type=_classify_job_type(item.get("title", "")),
                                source_name="Arbeitnow Public API",
                                source_type="live",
                                apply_url=item.get("url"),
                                description=clean_desc,
                                skills_json=json.dumps(skills),
                                eligibility="See original posting for location & visa requirements",
                                is_indian_hub=_is_india_relevant(loc),
                                retrieved_at=now,
                                freshness_status="Live",
                            )
                        )
                    fetched_count += 1
        except Exception as exc:
            errors.append(f"Arbeitnow: {exc}")

        # 3. WeWorkRemotely RSS Feed
        try:
            resp = await client.get("https://weworkremotely.com/categories/remote-programming-jobs.rss")
            if resp.status_code == 200:
                feed = feedparser.parse(resp.text)
                sources_ok.append("WeWorkRemotely RSS")
                for entry in feed.entries[:10]:
                    link = getattr(entry, "link", "")
                    if not link:
                        continue
                    ext_id = f"wwr-{abs(hash(link))}"
                    if ext_id in seen_ext_ids:
                        continue
                    seen_ext_ids.add(ext_id)
                    full_title = getattr(entry, "title", "Developer Role")
                    if ":" in full_title:
                        comp, role_title = [x.strip() for x in full_title.split(":", 1)]
                    else:
                        comp, role_title = "Remote Company", full_title
                    summary = re.sub(r"<[^>]+>", " ", getattr(entry, "summary", ""))
                    clean_desc = re.sub(r"\s+", " ", summary).strip()[:500]
                    skills = [s["name"] for s in extract_skills_from_text(f"{role_title} {clean_desc}")]
                    existing = db.query(JobListing).filter(JobListing.external_id == ext_id).first()
                    if not existing:
                        db.add(
                            JobListing(
                                external_id=ext_id,
                                title=role_title[:190],
                                company=comp[:140],
                                location="Remote (Global)",
                                work_mode="Remote",
                                job_type=_classify_job_type(role_title),
                                source_name="WeWorkRemotely RSS",
                                source_type="live",
                                apply_url=link,
                                description=clean_desc,
                                skills_json=json.dumps(skills),
                                eligibility="Remote application via WeWorkRemotely",
                                is_indian_hub=True,
                                retrieved_at=now,
                                freshness_status="Live",
                            )
                        )
                    fetched_count += 1
        except Exception as exc:
            errors.append(f"WeWorkRemotely RSS: {exc}")

    # Mark older live entries as Cached if not refreshed right now
    if sources_ok:
        for old in db.query(JobListing).filter(JobListing.source_type == "live").all():
            if old.retrieved_at:
                old_aware = old.retrieved_at if old.retrieved_at.tzinfo else old.retrieved_at.replace(tzinfo=timezone.utc)
                if (now - old_aware).total_seconds() > 300:
                    old.freshness_status = "Cached"

    db.commit()
    return {
        "fetched_new": fetched_count,
        "sources_checked": sources_ok,
        "errors": errors,
        "status": "live" if sources_ok else "cached_or_offline",
    }
