from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="HireLens API")


class AnalyzeRequest(BaseModel):
    job_description: str
    resume: str


# Skills that HireLens can currently recognize.
KNOWN_SKILLS = [
    "python",
    "java",
    "c++",
    "javascript",
    "typescript",
    "react",
    "node.js",
    "fastapi",
    "django",
    "sql",
    "postgresql",
    "mongodb",
    "docker",
    "kubernetes",
    "git",
    "github",
    "rest api",
    "machine learning",
    "deep learning",
    "tensorflow",
    "pytorch",
    "langchain",
    "langgraph",
    "aws",
    "azure",
]


def extract_skills(text: str) -> list[str]:
    """
    Find known skills mentioned in a piece of text.
    """
    text = text.lower()

    found_skills = []

    for skill in KNOWN_SKILLS:
        if skill in text:
            found_skills.append(skill)

    return found_skills


@app.get("/")
def root():
    return {"message": "HireLens API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    jd_skills = extract_skills(request.job_description)
    resume_skills = extract_skills(request.resume)

    matched_skills = [
        skill for skill in jd_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in jd_skills
        if skill not in resume_skills
    ]

    if len(jd_skills) > 0:
        match_score = round(
            (len(matched_skills) / len(jd_skills)) * 100
        )
    else:
        match_score = 0

    recommendations = [
        f"Consider gaining experience with {skill}."
        for skill in missing_skills
    ]

    return {
        "match_score": match_score,
        "required_skills": jd_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "resume_skills": resume_skills,
        "recommendations": recommendations,
    }