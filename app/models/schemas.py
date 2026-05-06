from pydantic import BaseModel, Field, field_validator, model_validator
from pydantic import ConfigDict
from typing import List


class ResumeMatchRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "resume_text": "Experienced Python developer with 3 years of experience. Skilled in FastAPI, MySQL, REST APIs, Git, and Docker. Built multiple backend systems and microservices. Strong communication and problem solving skills.",
                "job_description": "We are looking for a Python Backend Developer with FastAPI, PostgreSQL, Docker, REST API, Git, and AWS experience. Strong communication and leadership skills required."
            }
        }
    )

    resume_text: str = Field(..., description="Full resume text content")
    job_description: str = Field(..., description="Full job description text")

    @field_validator('resume_text')
    @classmethod
    def validate_resume(cls, v):
        words = v.split()
        if len(words) < 20:
            raise ValueError('Resume text too short — minimum 20 words required')
        if len(words) > 800:
            raise ValueError('Resume text too long — maximum 800 words allowed')
        return v

    @field_validator('job_description')
    @classmethod
    def validate_jd(cls, v):
        words = v.split()
        if len(words) < 10:
            raise ValueError('Job description too short — minimum 10 words required')
        if len(words) > 500:
            raise ValueError('Job description too long — maximum 500 words allowed')
        return v


class SkillExtractRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "text": "Looking for a developer with Python, React, PostgreSQL and Docker skills."
            }
        }
    )

    text: str = Field(..., description="Text to extract skills from")

    @field_validator('text')
    @classmethod
    def validate_text(cls, v):
        if len(v.split()) < 5:
            raise ValueError('Text too short — minimum 5 words required')
        if len(v.split()) > 800:
            raise ValueError('Text too long — maximum 800 words allowed')
        return v


class KeywordExtractRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "text": "Senior Backend Engineer with experience in cloud infrastructure, microservices, and API design."
            }
        }
    )

    text: str = Field(..., description="Text to extract keywords from")

    @field_validator('text')
    @classmethod
    def validate_text(cls, v):
        if len(v.split()) < 5:
            raise ValueError('Text too short — minimum 5 words required')
        if len(v.split()) > 800:
            raise ValueError('Text too long — maximum 800 words allowed')
        return v


class ResumeMatchResponse(BaseModel):
    match_score: int
    match_level: str
    matched_skills: List[str]
    missing_skills: List[str]
    important_keywords: List[str]
    resume_keywords: List[str]
    job_keywords: List[str]
    suggestions: List[str]
    skill_match_percentage: float
    keyword_match_percentage: float
    skills_db_version: str


class SkillExtractResponse(BaseModel):
    skills_found: List[str]
    total_skills: int
    technical_skills: List[str]
    soft_skills: List[str]


class KeywordExtractResponse(BaseModel):
    keywords: List[str]
    total_keywords: int
    keyword_frequency: dict


class ATSScoreResponse(BaseModel):
    ats_score: int
    ats_level: str
    ats_checks: dict
    ats_issues: List[str]
    ats_tips: List[str]


class HealthResponse(BaseModel):
    status: str
    message: str
    version: str
    api_name: str