import re
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi import Request
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="HireLens API")


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    job_description: str = Field(min_length=1, max_length=50000)
    resume: str = Field(min_length=1, max_length=50000)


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
    "mysql", "sqlite", "redis", "flask", "spring boot", "linux",
    "html", "css", "pandas", "numpy", "scikit-learn", "graphql", "ci/cd",
]


ALIASES = {
    "scikit-learn": ["sklearn", "scikit learn"], "ci/cd": ["ci cd", "cicd"],
    "javascript": ["js"], "typescript": ["ts"], "node.js": ["nodejs", "node js"],
    "react": ["react.js", "reactjs"], "postgresql": ["postgres"],
    "rest api": ["rest apis", "restful api", "restful apis"],
    "kubernetes": ["k8s"], "aws": ["amazon web services"],
    "machine learning": ["ml"], "tensorflow": ["tensor flow"],
}


def skill_pattern(skill):
    names = [skill, *ALIASES.get(skill, [])]
    terms = "|".join(re.escape(name).replace(r"\ ", r"[\s-]+") for name in names)
    suffix = r"(?:11|14|17|20|23|26)?" if skill == "c++" else ""
    return re.compile(r"(?<!\w)(?:" + terms + ")" + suffix + r"(?!\w)", re.I)


PATTERNS = {skill: skill_pattern(skill) for skill in KNOWN_SKILLS}


def extract_skills(text: str) -> list[str]:
    return [skill for skill, pattern in PATTERNS.items() if pattern.search(text)]


@app.get("/workspace", include_in_schema=False)
def workspace():
    return FileResponse(Path(__file__).with_name("workspace.html"))


@app.get("/")
def root(request: Request = None):
    if request and "text/html" in request.headers.get("accept", ""):
        return workspace()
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
        "scorable": bool(jd_skills),
        "additional_skills": [s for s in resume_skills if s not in jd_skills],
        "required_skills": jd_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "resume_skills": resume_skills,
        "recommendations": recommendations,
    }
