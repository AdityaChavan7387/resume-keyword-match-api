import re


def calculate_ats_score(resume_text: str) -> dict:
    """
    Score a resume for ATS (Applicant Tracking System) compatibility.
    Checks format signals, keyword density, structure, and content quality.
    """
    text = resume_text.lower()
    words = text.split()
    word_count = len(words)

    checks = {}
    issues = []
    tips = []

    # ── Check 1: Contact info present ──
    has_email = bool(re.search(r'\b[\w.\-]+@[\w.\-]+\.\w+\b', resume_text))
    has_phone = bool(re.search(r'(\+?\d[\d\s\-().]{7,15}\d)', resume_text))
    checks["has_contact_info"] = has_email or has_phone
    if not checks["has_contact_info"]:
        issues.append("No email or phone number detected")
        tips.append("Add your email address and phone number at the top of your resume")

    # ── Check 2: Key section headers ──
    section_headers = ["experience", "education", "skills", "summary", "objective",
                       "work history", "employment", "projects", "certifications", "achievements"]
    found_sections = [h for h in section_headers if h in text]
    checks["has_section_headers"] = len(found_sections) >= 2
    if not checks["has_section_headers"]:
        issues.append(f"Only {len(found_sections)} standard section header(s) detected — ATS expects clear sections")
        tips.append("Add clear section headers like: Summary, Experience, Skills, Education")

    # ── Check 3: Quantified achievements ──
    has_numbers = bool(re.search(r'\b\d+\s*(%|percent|users|customers|projects|years|months|times|x\b)', text))
    has_currency = bool(re.search(r'(\$|€|£|inr|usd)\s*\d+|\d+\s*(\$|€|£)', text))
    checks["has_quantified_achievements"] = has_numbers or has_currency
    if not checks["has_quantified_achievements"]:
        issues.append("No quantified achievements found (numbers, percentages, or monetary values)")
        tips.append("Add measurable impact: e.g. 'Improved API response time by 40%' or 'Managed team of 5 engineers'")

    # ── Check 4: Resume length ──
    checks["resume_length_ok"] = 150 <= word_count <= 700
    if word_count < 150:
        issues.append(f"Resume is too short ({word_count} words) — ATS may rank it lower")
        tips.append("Expand your resume with more details about your experience and projects")
    elif word_count > 700:
        issues.append(f"Resume is too long ({word_count} words) — keep it under 700 words for best ATS performance")
        tips.append("Trim older or less relevant experience to keep the resume concise")

    # ── Check 5: Action verbs ──
    action_verbs = [
        "developed", "built", "designed", "implemented", "led", "managed",
        "created", "improved", "optimized", "delivered", "deployed", "architected",
        "automated", "integrated", "maintained", "collaborated", "mentored",
        "reduced", "increased", "launched", "analysed", "migrated"
    ]
    found_verbs = [v for v in action_verbs if v in text]
    checks["has_action_verbs"] = len(found_verbs) >= 3
    if not checks["has_action_verbs"]:
        issues.append("Too few action verbs detected — ATS and recruiters look for strong action-oriented language")
        tips.append("Start bullet points with strong verbs like: Developed, Built, Led, Optimised, Delivered")

    # ── Check 6: No tables/columns heuristic ──
    # Resumes with heavy formatting often have short lines — proxy check
    lines = [l.strip() for l in resume_text.split('\n') if l.strip()]
    short_lines = [l for l in lines if len(l.split()) <= 2 and len(l) > 0]
    short_line_ratio = len(short_lines) / max(len(lines), 1)
    checks["likely_ats_parseable"] = short_line_ratio < 0.4
    if not checks["likely_ats_parseable"]:
        issues.append("Resume may contain tables or columns — these often break ATS parsing")
        tips.append("Use a simple single-column format without tables, text boxes, or heavy formatting")

    # ── Check 7: Skills section ──
    checks["has_skills_section"] = "skills" in text or "technologies" in text or "tech stack" in text
    if not checks["has_skills_section"]:
        issues.append("No dedicated skills section found")
        tips.append("Add a 'Skills' or 'Technical Skills' section listing your key technologies")

    # ── Score calculation ──
    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    raw_score = round((passed / total) * 100)

    # Determine ATS level
    if raw_score >= 85:
        ats_level = "Excellent"
    elif raw_score >= 65:
        ats_level = "Good"
    elif raw_score >= 45:
        ats_level = "Needs Improvement"
    else:
        ats_level = "Poor"

    return {
        "ats_score": raw_score,
        "ats_level": ats_level,
        "ats_checks": checks,
        "ats_issues": issues,
        "ats_tips": tips
    }