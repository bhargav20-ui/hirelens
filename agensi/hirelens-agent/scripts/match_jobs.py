#!/usr/bin/env python3
"""Self-contained HireLens matcher: JSON stdin in, JSON stdout out."""
import json
import re
import sys
from urllib.parse import urlsplit, urlunsplit

KNOWN_SKILLS = [
    "python", "java", "c++", "javascript", "typescript", "react", "node.js",
    "fastapi", "django", "sql", "postgresql", "mongodb", "docker", "kubernetes",
    "git", "github", "rest api", "machine learning", "deep learning", "tensorflow",
    "pytorch", "langchain", "langgraph", "aws", "azure", "mysql", "sqlite", "redis",
    "flask", "spring boot", "linux", "html", "css", "pandas", "numpy",
    "scikit-learn", "graphql", "ci/cd",
]
ALIASES = {
    "scikit-learn": ["sklearn", "scikit learn"], "ci/cd": ["ci cd", "cicd"],
    "javascript": ["js"], "typescript": ["ts"], "node.js": ["nodejs", "node js"],
    "react": ["react.js", "reactjs"], "postgresql": ["postgres"],
    "rest api": ["rest apis", "restful api", "restful apis"], "kubernetes": ["k8s"],
    "aws": ["amazon web services"], "machine learning": ["ml"], "tensorflow": ["tensor flow"],
}
WEIGHTS = {"skills": 0.65, "role": 0.20, "location": 0.10, "work_mode": 0.05}
STOP_WORDS = {"and", "the", "for", "with", "of", "in", "to", "a", "an", "or", "engineer", "developer", "jobs", "job"}
PATTERNS = {}
for skill in KNOWN_SKILLS:
    names = [skill, *ALIASES.get(skill, [])]
    terms = "|".join(re.escape(name).replace(r"\ ", r"[\s-]+") for name in names)
    suffix = r"(?:11|14|17|20|23|26)?" if skill == "c++" else ""
    PATTERNS[skill] = re.compile(r"(?<!\w)(?:" + terms + ")" + suffix + r"(?!\w)", re.I)


def extract_skills(text):
    text = text if isinstance(text, str) else ""
    return [skill for skill, pattern in PATTERNS.items() if pattern.search(text)]


def as_list(value):
    if isinstance(value, str):
        return [value] if value.strip() else []
    if isinstance(value, list):
        return [x.strip() for x in value if isinstance(x, str) and x.strip()]
    return []


def tokens(value):
    if not isinstance(value, str):
        return set()
    return {t for t in re.findall(r"[a-z0-9+#.]+", value.lower()) if t not in STOP_WORDS}


def preference_score(candidates, evidence):
    wanted = set()
    for candidate in candidates:
        wanted.update(tokens(candidate))
    found = tokens(evidence)
    return len(wanted & found) / len(wanted) if wanted and found else None


def location_score(preferred, actual):
    if not preferred or not isinstance(actual, str):
        return None
    actual = actual.strip().casefold()
    if not actual or actual in {"not provided", "unknown", "n/a", "na", "-"}:
        return None
    return 1.0 if any(x.casefold() in actual or actual in x.casefold() for x in preferred) else 0.0


def work_mode_score(preferred, job):
    if not preferred:
        return None
    values = [str(job.get(k, "")) for k in ("work_mode", "location", "description", "snippet")]
    values = [v for v in values if v.strip().casefold() not in {"", "not provided", "unknown", "n/a", "na", "-"}]
    evidence = " ".join(values).casefold()
    return (1.0 if any(x.casefold() in evidence for x in preferred) else 0.0) if evidence else None


def canonical_url(value):
    if not isinstance(value, str) or not value.strip():
        return ""
    try:
        parts = urlsplit(value.strip())
        return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), "", ""))
    except ValueError:
        return value.strip().casefold()


def dedupe_key(job):
    url = canonical_url(job.get("url") or job.get("job_url") or job.get("link"))
    if url:
        return "url:" + url
    return "text:" + "|".join(str(job.get(k, "")).strip().casefold() for k in ("title", "company", "location"))


def rank_jobs(payload):
    if not isinstance(payload, dict):
        raise ValueError("Input must be a JSON object.")
    resume = payload.get("resume", payload.get("resume_text", ""))
    if not isinstance(resume, str) or not resume.strip():
        raise ValueError("Provide non-empty résumé text in 'resume'.")
    jobs = payload.get("jobs")
    if not isinstance(jobs, list):
        raise ValueError("Provide a 'jobs' array.")
    if len(jobs) > 100:
        raise ValueError("A maximum of 100 jobs can be scored in one run.")
    prefs = payload.get("preferences", {})
    prefs = prefs if isinstance(prefs, dict) else {}
    titles = as_list(prefs.get("target_titles"))
    locations = as_list(prefs.get("locations"))
    modes = as_list(prefs.get("work_modes"))
    resume_skills = extract_skills(resume)
    resume_set = set(resume_skills)
    seen, output, duplicates = set(), [], 0

    for raw in jobs:
        if not isinstance(raw, dict):
            continue
        key = dedupe_key(raw)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        title = str(raw.get("title") or raw.get("job_title") or "Untitled role").strip()
        description = " ".join(str(raw.get(k) or "") for k in ("description", "job_description", "snippet", "summary", "title"))
        job_skills = extract_skills(description)
        matched = [s for s in job_skills if s in resume_set]
        missing = [s for s in job_skills if s not in resume_set]
        additional = [s for s in resume_skills if s not in set(job_skills)]
        scorable = bool(job_skills)
        match = round(100 * len(matched) / len(job_skills)) if scorable else None
        full = str(raw.get("description") or raw.get("job_description") or "").strip()
        partial = str(raw.get("snippet") or raw.get("summary") or "").strip()
        evidence = "full" if full else ("partial" if partial else "limited")

        components = {}
        if scorable:
            components["skills"] = match / 100
        role = preference_score(titles, title)
        if role is not None:
            components["role"] = role
        location = location_score(locations, str(raw.get("location") or ""))
        if location is not None:
            components["location"] = location
        mode = work_mode_score(modes, raw)
        if mode is not None:
            components["work_mode"] = mode
        denominator = sum(WEIGHTS[k] for k in components)
        ranking = round(100 * sum(WEIGHTS[k] * v for k, v in components.items()) / denominator) if denominator else None

        output.append({
            "title": title,
            "company": raw.get("company") or raw.get("company_name") or "Not provided",
            "location": raw.get("location") or "Not provided",
            "work_mode": raw.get("work_mode") or "Not provided",
            "employment_type": raw.get("employment_type") or raw.get("job_type") or "Not provided",
            "salary": raw.get("salary") or raw.get("salary_range") or "Not provided",
            "posted_date": raw.get("posted_date") or raw.get("date_posted") or raw.get("date") or "Not provided",
            "source": raw.get("source") or "Not provided",
            "url": raw.get("url") or raw.get("job_url") or raw.get("link") or "Not provided",
            "match_score": match,
            "scorable": scorable,
            "ranking_score": ranking,
            "score_components": {k: round(v * 100) for k, v in components.items()},
            "evidence_level": evidence,
            "job_skills": job_skills,
            "matched_skills": matched,
            "missing_skills": missing,
            "additional_resume_skills": additional,
        })

    output.sort(key=lambda x: (x["ranking_score"] is not None, x["ranking_score"] or -1, x["match_score"] or -1), reverse=True)
    for rank, item in enumerate(output, 1):
        item["rank"] = rank
    return {
        "candidate_skills": resume_skills,
        "jobs_received": len(jobs),
        "jobs_scored": len(output),
        "duplicates_removed": duplicates,
        "jobs": output,
        "limitations": [
            "Skill coverage uses only the bundled vocabulary and text returned by the source.",
            "A missing skill was not evidenced in the supplied résumé text; it does not prove the candidate lacks it.",
            "The ranking score is advisory, not an ATS score, eligibility decision or hiring probability.",
            "Unknown fields are excluded from preference scoring rather than treated as failures.",
        ],
    }


def main():
    try:
        result = rank_jobs(json.load(sys.stdin))
    except (json.JSONDecodeError, ValueError) as exc:
        json.dump({"error": str(exc)}, sys.stdout)
        sys.stdout.write("\n")
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
