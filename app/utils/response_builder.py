from typing import List


def build_suggestions(missing_skills: List[str], match_score: int) -> List[str]:
    """
    Generate human-readable improvement suggestions based on missing skills and score.
    """
    suggestions = []

    if not missing_skills and match_score >= 80:
        suggestions.append("Your resume is an excellent match for this role. Keep it up!")
        return suggestions

    if missing_skills:
        # Group suggestions by count
        if len(missing_skills) <= 3:
            skills_str = ", ".join(missing_skills)
            suggestions.append(
                f"Add the following skills to your resume if you have experience: {skills_str}."
            )
        else:
            top_missing = missing_skills[:4]
            skills_str = ", ".join(top_missing)
            suggestions.append(
                f"Your resume is missing several key skills. Focus on adding: {skills_str}."
            )
            suggestions.append(
                f"Consider gaining experience in {missing_skills[4]} and other listed skills through projects or courses."
            )

    if match_score < 40:
        suggestions.append(
            "Your resume has a low match with this job. Consider customizing it specifically for this role."
        )
        suggestions.append(
            "Tailor your resume by using similar language and keywords from the job description."
        )
    elif match_score < 60:
        suggestions.append(
            "Your resume partially matches this role. Strengthening your listed skills section could improve your chances."
        )
    elif match_score < 80:
        suggestions.append(
            "You are a good match! Highlighting relevant project experience with the missing skills could push you to excellent match."
        )

    if not suggestions:
        suggestions.append(
            "Review the job description carefully and mirror its language in your resume where honest and applicable."
        )

    return suggestions