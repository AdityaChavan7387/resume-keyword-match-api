from fastapi import APIRouter, Request, HTTPException
from app.models.schemas import (
    ResumeMatchRequest, ResumeMatchResponse,
    SkillExtractRequest, SkillExtractResponse,
    KeywordExtractRequest, KeywordExtractResponse,
    ATSScoreResponse, HealthResponse
)
from app.services.text_cleaner import clean_text
from app.services.skill_extractor import extract_skills, SKILLS_DB_VERSION
from app.services.keyword_extractor import extract_keywords
from app.services.score_calculator import calculate_match_score, get_match_level
from app.services.ats_scorer import calculate_ats_score
from app.utils.response_builder import build_suggestions
import hashlib
import os
import json
from functools import lru_cache

router = APIRouter()

RAPIDAPI_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET", "")


# ── RapidAPI verification ──

def verify_rapidapi(request: Request):
    if RAPIDAPI_SECRET:
        secret = request.headers.get("X-RapidAPI-Proxy-Secret", "")
        if secret != RAPIDAPI_SECRET:
            raise HTTPException(
                status_code=403,
                detail="Access forbidden. Use RapidAPI to access this endpoint."
            )


# ── Cached extraction (avoids re-processing same JD 100 times) ──

@lru_cache(maxsize=512)
def _cached_skills(text_hash: str, text: str) -> str:
    return json.dumps(extract_skills(text))


@lru_cache(maxsize=512)
def _cached_keywords(text_hash: str, text: str) -> str:
    return json.dumps(extract_keywords(text, top_n=15))


def get_skills(text: str) -> dict:
    h = hashlib.md5(text.encode()).hexdigest()
    return json.loads(_cached_skills(h, text))


def get_keywords(text: str) -> dict:
    h = hashlib.md5(text.encode()).hexdigest()
    return json.loads(_cached_keywords(h, text))


# ── Health ──

@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check if the Resume Keyword Match API is running."
)
async def health_check():
    return {
        "status": "ok",
        "message": "Resume Keyword Match API is running",
        "version": os.getenv("APP_VERSION", "1.0.0"),
        "api_name": os.getenv("APP_NAME", "Resume Keyword Match API")
    }


# ── Resume Match ──

@router.post(
    "/resume-match",
    response_model=ResumeMatchResponse,
    summary="Resume vs Job Description Match",
    description=(
        "Compare a resume with a job description. Returns match score, "
        "matched skills, missing skills, keywords, and improvement suggestions."
    )
)
async def resume_match(request: Request, payload: ResumeMatchRequest):
    verify_rapidapi(request)

    resume_skills_data = get_skills(payload.resume_text)
    job_skills_data = get_skills(payload.job_description)

    resume_skills = resume_skills_data["all"]
    job_skills = job_skills_data["all"]

    resume_kw_data = get_keywords(payload.resume_text)
    job_kw_data = get_keywords(payload.job_description)

    resume_keywords = resume_kw_data["keywords"]
    job_keywords = job_kw_data["keywords"]

    score_data = calculate_match_score(
        resume_skills, job_skills,
        resume_keywords, job_keywords
    )

    match_level = get_match_level(score_data["match_score"])
    suggestions = build_suggestions(score_data["missing_skills"], score_data["match_score"])
    important_keywords = [kw for kw in job_keywords if kw not in resume_keywords][:6]

    return {
        "match_score": score_data["match_score"],
        "match_level": match_level,
        "matched_skills": score_data["matched_skills"],
        "missing_skills": score_data["missing_skills"],
        "important_keywords": important_keywords,
        "resume_keywords": resume_keywords,
        "job_keywords": job_keywords,
        "suggestions": suggestions,
        "skill_match_percentage": score_data["skill_match_percentage"],
        "keyword_match_percentage": score_data["keyword_match_percentage"],
        "skills_db_version": SKILLS_DB_VERSION
    }


# ── Extract Skills ──

@router.post(
    "/extract-skills",
    response_model=SkillExtractResponse,
    summary="Extract Skills from Text",
    description="Extract technical and soft skills from any resume or job description text."
)
async def extract_skills_endpoint(request: Request, payload: SkillExtractRequest):
    verify_rapidapi(request)

    skills_data = get_skills(payload.text)

    return {
        "skills_found": skills_data["all"],
        "total_skills": len(skills_data["all"]),
        "technical_skills": skills_data["technical"],
        "soft_skills": skills_data["soft"]
    }


# ── Extract Keywords ──

@router.post(
    "/extract-keywords",
    response_model=KeywordExtractResponse,
    summary="Extract Keywords from Text",
    description="Extract the most important keywords and their frequency from any text."
)
async def extract_keywords_endpoint(request: Request, payload: KeywordExtractRequest):
    verify_rapidapi(request)

    kw_data = get_keywords(payload.text)

    return {
        "keywords": kw_data["keywords"],
        "total_keywords": len(kw_data["keywords"]),
        "keyword_frequency": kw_data["frequency"]
    }


# ── ATS Score ──

@router.post(
    "/ats-score",
    response_model=ATSScoreResponse,
    summary="ATS Compatibility Score",
    description=(
        "Analyse a resume for ATS (Applicant Tracking System) compatibility. "
        "Returns a score, detected issues, and actionable tips to improve ATS pass rate."
    )
)
async def ats_score_endpoint(request: Request, payload: SkillExtractRequest):
    verify_rapidapi(request)

    result = calculate_ats_score(payload.text)
    return result