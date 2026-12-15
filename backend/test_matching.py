import unittest
from app.main import extract_skills, AnalyzeRequest, analyze, workspace


class Matching(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(extract_skills("JavaScript GitHub PostgreSQL proactive NoSQL"), ["javascript", "postgresql", "github"])

    def test_aliases(self):
        self.assertEqual(extract_skills("C++17, NodeJS and RESTful APIs, REST API"), ["c++", "node.js", "rest api"])

    def test_score(self):
        data = analyze(AnalyzeRequest(job_description="Python, Docker", resume="Python Python Git"))
        self.assertEqual(data["match_score"], 50)
        self.assertEqual(data["additional_skills"], ["git"])
        self.assertEqual(data["missing_skills"], ["docker"])

    def test_unknown(self):
        self.assertFalse(analyze(AnalyzeRequest(job_description="gardening", resume="Java"))["scorable"])

    def test_blank(self):
        with self.assertRaises(ValueError):
            AnalyzeRequest(job_description="  ", resume="Java")

    def test_page(self):
        self.assertTrue(workspace().path.is_file())
