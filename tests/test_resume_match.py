from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    print("✅ Health check passed")


def test_resume_match():
    payload = {
        "resume_text": (
            "Experienced Python developer with 3 years of experience. "
            "Skilled in FastAPI, MySQL, REST API, Git, Docker. "
            "Good communication and problem solving skills."
        ),
        "job_description": (
            "We are looking for a Python Backend Developer with FastAPI, PostgreSQL, "
            "Docker, REST API, Git, AWS, and strong leadership skills."
        )
    }
    response = client.post("/api/v1/resume-match", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "match_score" in data
    assert "matched_skills" in data
    assert "missing_skills" in data
    assert "suggestions" in data
    assert isinstance(data["match_score"], int)
    print(f"✅ Resume match passed | Score: {data['match_score']}% | Level: {data['match_level']}")
    print(f"   Matched: {data['matched_skills']}")
    print(f"   Missing: {data['missing_skills']}")


def test_extract_skills():
    payload = {
        "text": "Strong Python, React, PostgreSQL, Docker, and leadership skills required."
    }
    response = client.post("/api/v1/extract-skills", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "skills_found" in data
    print(f"✅ Skill extraction passed | Skills: {data['skills_found']}")


def test_extract_keywords():
    payload = {
        "text": "Senior Backend Engineer with microservices, API design, cloud infrastructure experience."
    }
    response = client.post("/api/v1/extract-keywords", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "keywords" in data
    print(f"✅ Keyword extraction passed | Keywords: {data['keywords']}")


if __name__ == "__main__":
    test_health_check()
    test_resume_match()
    test_extract_skills()
    test_extract_keywords()
    print("\n🎉 All tests passed!")