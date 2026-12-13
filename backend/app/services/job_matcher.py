from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .knowledge_base import ROLE_PROFILES
from .resume_analyzer import extract_skills_from_text


def match_candidate_to_job(
    candidate_text: str,
    candidate_skills: list[str],
    job_description: str,
    preferred_role: str = "Software Developer",
) -> dict:
    """Compute explainable resume/profile vs job-description compatibility using TF-IDF + skill overlap."""
    jd_text = (job_description or "").strip()
    if not jd_text:
        role_meta = ROLE_PROFILES.get(preferred_role, ROLE_PROFILES["Software Developer"])
        jd_text = (
            f"Role: {preferred_role}. Required skills: {', '.join(role_meta['core_skills'])}. "
            f"Preferred skills: {', '.join(role_meta['bonus_skills'])}. {role_meta['description']}"
        )

    jd_skills_objs = extract_skills_from_text(jd_text)
    jd_skills = [s["name"] for s in jd_skills_objs]
    if not jd_skills:
        role_meta = ROLE_PROFILES.get(preferred_role, ROLE_PROFILES["Software Developer"])
        jd_skills = role_meta["core_skills"]

    cand_from_text = [s["name"] for s in extract_skills_from_text(candidate_text or "")]
    cand_skill_set = set(candidate_skills) | set(cand_from_text)

    matched_skills = [s for s in jd_skills if s in cand_skill_set]
    missing_skills = [s for s in jd_skills if s not in cand_skill_set]

    skill_ratio = len(matched_skills) / max(1, len(jd_skills))

    # TF-IDF textual similarity
    doc_a = (candidate_text or "") + " " + " ".join(cand_skill_set)
    doc_b = jd_text + " " + " ".join(jd_skills)
    tfidf_sim = 0.0
    if doc_a.strip() and doc_b.strip():
        try:
            vec = TfidfVectorizer(stop_words="english")
            mat = vec.fit_transform([doc_a, doc_b])
            tfidf_sim = float(cosine_similarity(mat[0:1], mat[1:2])[0][0])
        except Exception:
            tfidf_sim = skill_ratio * 0.6

    compatibility_pct = round(min(98.0, max(12.0, (skill_ratio * 0.72 + tfidf_sim * 0.28) * 100)), 1)

    observations = []
    if compatibility_pct >= 75:
        observations.append("Strong alignment with core technical requirements — ready to tailor resume and apply.")
    elif compatibility_pct >= 50:
        observations.append("Moderate match — closing 1–2 key missing skills will significantly boost interview callbacks.")
    else:
        observations.append("Early-stage fit — build foundational projects covering the missing core technologies first.")

    if "SQL" in missing_skills:
        observations.append("SQL is explicitly valued in this requirement; add a database-backed project or practice joins/CTEs.")
    if "Git & GitHub" in missing_skills:
        observations.append("Highlight Git version control and public GitHub repositories in your application.")

    suggestions = [
        f"Prioritize learning {', '.join(missing_skills[:3])}." if missing_skills else "All key JD skills are covered — emphasize measurable project metrics.",
        f"Mirror exact terminology from the JD ({', '.join(matched_skills[:4])}) in your resume bullet points." if matched_skills else "Update your profile skills and upload an updated resume.",
        f"Complete a targeted mini-project for {preferred_role} demonstrating end-to-end problem solving.",
    ]

    explanation = (
        f"Compatibility ({compatibility_pct}%) combines 72% skill-overlap ({len(matched_skills)}/{len(jd_skills)} required skills matched) "
        f"and 28% TF-IDF semantic keyword similarity ({round(tfidf_sim * 100, 1)}%)."
    )

    return {
        "preferred_role": preferred_role,
        "compatibility_pct": compatibility_pct,
        "skill_overlap_pct": round(skill_ratio * 100, 1),
        "tfidf_similarity_pct": round(tfidf_sim * 100, 1),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "eligibility_observations": observations,
        "improvement_suggestions": suggestions,
        "explanation": explanation,
    }

