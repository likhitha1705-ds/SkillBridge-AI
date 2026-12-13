import re
from pathlib import Path
import pymupdf
from docx import Document
from .knowledge_base import ROLE_PROFILES, SKILL_CATALOG
from .ollama_client import ollama_client

ACTION_VERBS = {
    "worked on": "Engineered",
    "helped": "Collaborated to deliver",
    "made": "Architected and built",
    "did": "Executed",
    "created": "Designed and implemented",
    "responsible for": "Owned end-to-end delivery of",
    "used": "Leveraged",
    "built": "Developed and deployed",
    "tested": "Validated and automated",
}

WEAK_PHRASES = ["worked on", "helped with", "responsible for", "good knowledge of", "hardworking", "team player"]


def extract_text_from_file(file_path: Path, file_type: str) -> str:
    """Extract clean text from PDF (PyMuPDF) or DOCX (python-docx)."""
    ext = file_type.lower().lstrip(".")
    if ext == "pdf":
        parts = []
        with pymupdf.open(str(file_path)) as doc:
            for page in doc:
                parts.append(page.get_text("text"))
        return "\n".join(parts).strip()
    if ext == "docx":
        doc = Document(str(file_path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)
        return "\n".join(paragraphs).strip()
    if ext == "txt":
        return file_path.read_text(encoding="utf-8", errors="ignore").strip()
    raise ValueError(f"Unsupported file format: {file_type}")


def extract_skills_from_text(text: str) -> list[dict]:
    """Identify technical and soft skills from text using canonical catalog and aliases."""
    lower = f" {text.lower()} "
    found = []
    for canonical, meta in SKILL_CATALOG.items():
        matched = False
        for alias in meta["aliases"]:
            pattern = r"(?<![a-z0-9])" + re.escape(alias.lower()) + r"(?![a-z0-9])"
            if re.search(pattern, lower):
                matched = True
                break
        if matched:
            found.append({"name": canonical, "category": meta["category"]})
    return found


def _extract_section_lines(lines: list[str], keywords: list[str], stop_keywords: list[str]) -> list[str]:
    captured = []
    active = False
    for line in lines:
        clean = line.strip()
        if not clean:
            continue
        low = clean.lower().rstrip(":")
        if any(low == k or (len(clean) < 40 and k in low) for k in keywords):
            active = True
            continue
        if active and any(low == s or (len(clean) < 35 and s in low) for s in stop_keywords):
            active = False
            continue
        if active:
            captured.append(clean)
        if len(captured) >= 12:
            break
    return captured


def rewrite_bullets_rule_based(bullets: list[str], target_role: str) -> list[dict]:
    """Upgrade weak resume bullets using strong action verbs and measurable impact prompts."""
    rewrites = []
    for b in bullets[:5]:
        cleaned = b.strip("•-* \t")
        if len(cleaned) < 10:
            continue
        improved = cleaned
        low = cleaned.lower()
        for weak, strong in ACTION_VERBS.items():
            if low.startswith(weak):
                improved = strong + cleaned[len(weak):]
                break
        else:
            if not re.match(r"^(Engineered|Designed|Developed|Implemented|Architected|Optimized|Automated|Built|Led)", improved, re.I):
                improved = f"Engineered {improved[0].lower() + improved[1:]}" if len(improved) > 1 else improved
        if not re.search(r"\d+%|\d+x|\d+\+|\d+ms|\d+ users", improved, re.I):
            improved = improved.rstrip(".") + f", improving workflow reliability and alignment with {target_role} standards."
        rewrites.append({
            "original": cleaned,
            "improved": improved,
            "rationale": "Added strong engineering action verb and impact-oriented framing.",
        })
    return rewrites


async def analyze_resume_text(text: str, target_role: str = "Software Developer") -> dict:
    """Perform full structured resume intelligence analysis with optional Ollama enrichment."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    all_headers = [
        "education", "experience", "work experience", "internship", "internships",
        "projects", "personal projects", "skills", "technical skills",
        "certifications", "achievements", "summary", "objective",
    ]
    education = _extract_section_lines(lines, ["education", "academic"], [h for h in all_headers if h not in ("education", "academic")])
    experience = _extract_section_lines(lines, ["experience", "work experience", "internship", "internships"], [h for h in all_headers if "experience" not in h and "intern" not in h])
    projects = _extract_section_lines(lines, ["projects", "personal projects", "academic projects"], [h for h in all_headers if "project" not in h])

    if not education:
        education = [l for l in lines if re.search(r"(b\.tech|b\.e\.|bachelor|master|m\.tech|bca|mca|university|college|cgpa|gpa)", l, re.I)][:5]
    if not projects:
        projects = [l for l in lines if re.search(r"(project|built|developed|github\.com|platform|application)", l, re.I)][:5]

    extracted_skills = extract_skills_from_text(text)
    extracted_names = {s["name"] for s in extracted_skills}

    role_meta = ROLE_PROFILES.get(target_role, ROLE_PROFILES["Software Developer"])
    core_skills = role_meta["core_skills"]
    bonus_skills = role_meta["bonus_skills"]

    matched_core = [s for s in core_skills if s in extracted_names]
    missing_core = [s for s in core_skills if s not in extracted_names]
    matched_bonus = [s for s in bonus_skills if s in extracted_names]
    missing_bonus = [s for s in bonus_skills if s not in extracted_names]

    # Estimated compatibility score calculation (transparent heuristic, NOT an official proprietary ATS)
    core_ratio = len(matched_core) / max(1, len(core_skills))
    bonus_ratio = len(matched_bonus) / max(1, len(bonus_skills))
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))
    has_links = bool(re.search(r"(github\.com|linkedin\.com|portfolio)", text, re.I))
    has_metrics = bool(re.findall(r"\d+%|\d+\+|\d+x", text))
    word_count = len(text.split())

    section_score = (
        (15 if education else 0)
        + (15 if projects else 0)
        + (10 if experience else 4)
        + (10 if has_email else 0)
        + (10 if has_links else 0)
    )
    quality_raw = section_score + (20 if has_metrics else 8) + (20 if 180 <= word_count <= 950 else 10)
    quality_score = max(25, min(98, int(quality_raw)))

    estimated_ats_score = max(
        20,
        min(
            96,
            int(core_ratio * 60 + bonus_ratio * 15 + (quality_score / 100) * 25),
        ),
    )

    suggestions = []
    if missing_core:
        suggestions.append(f"Add verifiable projects or coursework demonstrating core {target_role} skills: {', '.join(missing_core[:4])}.")
    if not has_metrics:
        suggestions.append("Quantify impact in bullet points (e.g., latency reduced by 30%, 500+ test records, 95% test coverage).")
    if not has_links:
        suggestions.append("Include clickable GitHub and LinkedIn profile URLs in your header.")
    if not experience:
        suggestions.append("Highlight internships, hackathons, or open-source contributions under an Experience section.")
    if word_count < 180:
        suggestions.append("Your resume is quite brief; expand project architecture details and technical outcomes.")
    elif word_count > 950:
        suggestions.append("Condense descriptions to keep your fresher resume crisp (ideally 1 page, 350–650 words).")
    if any(w in text.lower() for w in WEAK_PHRASES):
        suggestions.append("Replace passive phrases ('worked on', 'responsible for') with active engineering verbs.")

    bullet_candidates = [l for l in lines if l.startswith(("•", "-", "*")) or len(l.split()) >= 7]
    rewritten_bullets = rewrite_bullets_rule_based(bullet_candidates[:5], target_role)

    disclaimer = (
        "Note: This is an estimated compatibility score computed from role skill coverage, "
        "section completeness, and measurable-impact signals — not an official proprietary ATS score."
    )
    summary = (
        f"Detected {len(extracted_skills)} verified skills, {len(education)} education signals, "
        f"and {len(projects)} project references for {target_role}. {disclaimer}"
    )

    # Optional Ollama enhancement for deeper bullet rewriting & summary
    ollama_prompt = (
        f"You are a technical career mentor reviewing a resume for {target_role}.\n"
        f"Detected skills: {', '.join(sorted(extracted_names)) or 'None'}.\n"
        f"Missing core skills: {', '.join(missing_core) or 'None'}.\n"
        f"Provide 2 concise, high-impact resume improvement tips in plain sentences.\n"
        f"Resume excerpt:\n{text[:1800]}"
    )
    ai_note, used_ollama = await ollama_client.generate(ollama_prompt, "Be concise, practical, and honest.")
    if used_ollama and ai_note:
        suggestions.insert(0, f"AI Mentor Insight: {ai_note[:320]}")

    return {
        "target_role": target_role,
        "estimated_ats_score": estimated_ats_score,
        "quality_score": quality_score,
        "word_count": word_count,
        "extracted_skills": extracted_skills,
        "missing_skills": missing_core + missing_bonus[:3],
        "missing_core_skills": missing_core,
        "education": education,
        "experience": experience,
        "projects": projects,
        "suggestions": suggestions,
        "rewritten_bullets": rewritten_bullets,
        "summary": summary,
        "used_ollama": used_ollama,
        "score_disclaimer": disclaimer,
    }
