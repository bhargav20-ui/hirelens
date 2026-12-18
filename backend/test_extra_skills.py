import unittest
from app.main import extract_skills, root


class Skills(unittest.TestCase):
    def test_sql_products(self):
        self.assertEqual(extract_skills("MySQL SQLite sklearn CI/CD"), ["mysql", "sqlite", "scikit-learn", "ci/cd"])
        self.assertIn("message", root())
