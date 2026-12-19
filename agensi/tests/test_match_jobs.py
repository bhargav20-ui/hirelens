import importlib.util
import json
import pathlib
import subprocess
import sys
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "hirelens-agent" / "scripts" / "match_jobs.py"
spec = importlib.util.spec_from_file_location("hirelens_match_jobs", SCRIPT)
matcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(matcher)


class HireLensAgentTests(unittest.TestCase):
    def test_skill_aliases_and_boundaries(self):
        self.assertEqual(matcher.extract_skills("JavaScript GitHub PostgreSQL proactive NoSQL"),
                         ["javascript", "postgresql", "github"])
        self.assertEqual(matcher.extract_skills("C++17, NodeJS and RESTful APIs, REST API"),
                         ["c++", "node.js", "rest api"])

    def test_skill_coverage(self):
        result = matcher.rank_jobs({"resume": "Python Django Git", "jobs": [
            {"title": "Backend Developer", "description": "Python Django Docker"}]})["jobs"][0]
        self.assertEqual(result["match_score"], 67)
        self.assertEqual(result["matched_skills"], ["python", "django"])
        self.assertEqual(result["missing_skills"], ["docker"])
        self.assertEqual(result["evidence_level"], "full")

    def test_unknown_job_is_not_scorable(self):
        result = matcher.rank_jobs({"resume": "Python", "jobs": [
            {"title": "Gardener", "description": "Plant care"}]})["jobs"][0]
        self.assertIsNone(result["match_score"])
        self.assertIsNone(result["ranking_score"])
        self.assertFalse(result["scorable"])

    def test_preference_dimensions(self):
        result = matcher.rank_jobs({
            "resume": "Python FastAPI PostgreSQL",
            "preferences": {"target_titles": ["Backend Engineer"], "locations": ["Hyderabad"], "work_modes": ["Remote"]},
            "jobs": [{"title": "Backend Engineer", "location": "Hyderabad, Remote",
                      "work_mode": "Remote", "description": "Python FastAPI PostgreSQL"}],
        })["jobs"][0]
        self.assertEqual(result["match_score"], 100)
        self.assertEqual(result["ranking_score"], 100)
        self.assertEqual(set(result["score_components"]), {"skills", "role", "location", "work_mode"})

    def test_unknown_preference_data_is_omitted(self):
        result = matcher.rank_jobs({
            "resume": "Python", "preferences": {"locations": ["Chennai"]},
            "jobs": [{"title": "Python Developer", "description": "Python", "location": "Not provided"}],
        })["jobs"][0]
        self.assertEqual(result["ranking_score"], 100)
        self.assertEqual(result["score_components"], {"skills": 100})

    def test_deduplicate_tracking_urls(self):
        result = matcher.rank_jobs({"resume": "Python", "jobs": [
            {"title": "Python Engineer", "company": "A", "url": "https://jobs.example/1?utm_source=a", "description": "Python"},
            {"title": "Python Engineer", "company": "A", "url": "https://jobs.example/1?utm_source=b", "description": "Python"},
        ]})
        self.assertEqual(result["jobs_received"], 2)
        self.assertEqual(result["jobs_scored"], 1)
        self.assertEqual(result["duplicates_removed"], 1)

    def test_rank_order(self):
        result = matcher.rank_jobs({"resume": "Python Django FastAPI", "jobs": [
            {"title": "Role A", "description": "Python Docker Kubernetes"},
            {"title": "Role B", "description": "Python Django FastAPI"},
        ]})
        self.assertEqual(result["jobs"][0]["title"], "Role B")
        self.assertEqual(result["jobs"][0]["rank"], 1)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            matcher.rank_jobs({"resume": "", "jobs": []})
        with self.assertRaises(ValueError):
            matcher.rank_jobs({"resume": "Python", "jobs": "invalid"})

    def test_stdin_json_cli(self):
        payload = {"resume": "Python", "jobs": [{"title": "Python role", "description": "Python"}]}
        result = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(payload),
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["jobs"][0]["match_score"], 100)


if __name__ == "__main__":
    unittest.main()
