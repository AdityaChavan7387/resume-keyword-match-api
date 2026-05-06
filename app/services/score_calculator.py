from rapidfuzz import fuzz


def calculate_match_score(
    resume_skills: list,
    job_skills: list,
    resume_keywords: list,
    job_keywords: list
) -> dict:
    """
    Calculate resume-job match score using weighted formula:
    - Skill match: 60%
    - Keyword match: 30%
    - Role relevance bonus: 10%
    """

    # --- Skill Matching ---
    matched_skills = []
    missing_skills = []

    resume_skills_lower = [s.lower() for s in resume_skills]

    for job_skill in job_skills:
        skill_found = False
        for resume_skill in resume_skills_lower:
            if job_skill.lower() == resume_skill:
                skill_found = True
                break
            score = fuzz.ratio(job_skill.lower(), resume_skill)
            if score >= 85:
                skill_found = True
                break

        if skill_found:
            matched_skills.append(job_skill)
        else:
            missing_skills.append(job_skill)

    skill_match_pct = (len(matched_skills) / len(job_skills) * 100) if job_skills else 0

    # --- Keyword Matching ---
    matched_keywords = 0
    resume_kw_lower = [k.lower() for k in resume_keywords]

    for jk in job_keywords:
        for rk in resume_kw_lower:
            if fuzz.ratio(jk.lower(), rk) >= 80:
                matched_keywords += 1
                break

    keyword_match_pct = (matched_keywords / len(job_keywords) * 100) if job_keywords else 0

    # --- Role relevance bonus (simple presence heuristic) ---
    role_bonus = min(10, len(matched_skills) * 1.5)

    # --- Final weighted score ---
    final_score = (
        skill_match_pct * 0.60 +
        keyword_match_pct * 0.30 +
        role_bonus
    )
    final_score = min(100, round(final_score))

    return {
        "match_score": final_score,
        "skill_match_percentage": round(skill_match_pct, 2),
        "keyword_match_percentage": round(keyword_match_pct, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }


def get_match_level(score: int) -> str:
    if score <= 40:
        return "Poor Match"
    elif score <= 60:
        return "Average Match"
    elif score <= 80:
        return "Good Match"
    else:
        return "Excellent Match"