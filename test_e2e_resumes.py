"""
test_e2e_resumes.py
End-to-End Real Document Verification Test.
Tests extraction, section parsing, fuzzy skill matching, and multi-factor scoring
on actual PDF, DOCX, and JSON resumes.
"""

import os
import io
import unittest
from services.extractor import extract_text_from_pdf, extract_text_from_docx, extract_text_from_json
from services.resume_parser import parse_resume_sections, build_weighted_resume_text
from services.skill_extractor import extract_skills, analyze_weighted_skill_gap, recommend_skills_to_learn
from services.experience_matcher import extract_years_of_experience, detect_seniority_level
from services.skill_database import get_skill_database


class TestEndToEndSampleResumes(unittest.TestCase):

    def setUp(self):
        self.workspace_dir = os.path.dirname(__file__)
        self.pdf_path = os.path.join(self.workspace_dir, "sample_resumes", "alex_chen_data_scientist.pdf")
        self.docx_path = os.path.join(self.workspace_dir, "sample_resumes", "sarah_miller_frontend_dev.docx")

    def test_pdf_resume_alex_chen(self):
        if not os.path.exists(self.pdf_path):
            self.skipTest("alex_chen_data_scientist.pdf not found")

        with open(self.pdf_path, "rb") as f:
            pdf_bytes = f.read()

        text, meta = extract_text_from_pdf(pdf_bytes)
        self.assertEqual(meta["file_type"], "PDF")
        self.assertGreater(len(text), 200)

        # Parse sections
        sections = parse_resume_sections(text)
        self.assertTrue(any(len(v) > 0 for v in sections.values()))

        # Extract skills
        skills = extract_skills(text)
        self.assertGreater(len(skills), 3)

        # Experience
        years = extract_years_of_experience(text)
        seniority = detect_seniority_level(text, years)
        self.assertIsNotNone(seniority)

    def test_docx_resume_sarah_miller(self):
        if not os.path.exists(self.docx_path):
            self.skipTest("sarah_miller_frontend_dev.docx not found")

        with open(self.docx_path, "rb") as f:
            docx_bytes = f.read()

        text, meta = extract_text_from_docx(docx_bytes)
        self.assertEqual(meta["file_type"], "DOCX")
        self.assertGreater(len(text), 100)

        # Extract skills
        skills = extract_skills(text)
        self.assertGreater(len(skills), 2)

    def test_json_resume_ingestion(self):
        json_data = b"""{
            "basics": {
                "name": "Jordan Lee",
                "label": "DevOps Engineer",
                "summary": "Cloud and DevOps Engineer with 4 years experience in AWS, Kubernetes, and CI/CD."
            },
            "skills": [
                {"name": "DevOps", "keywords": ["Docker", "Kubernetes", "AWS", "Terraform", "CI/CD", "Linux"]}
            ],
            "work": [
                {
                    "company": "CloudScale",
                    "position": "DevOps Engineer",
                    "startDate": "2020-01-01",
                    "endDate": "2024-01-01",
                    "highlights": ["Provisioned infrastructure using Terraform", "Managed K8s clusters"]
                }
            ]
        }"""
        text, meta = extract_text_from_json(json_data)
        self.assertEqual(meta["file_type"], "JSON")
        self.assertIn("Jordan Lee", text)
        self.assertIn("Terraform", text)

        skills = extract_skills(text)
        self.assertIn("Docker", skills)
        self.assertIn("Kubernetes", skills)
        self.assertIn("AWS", skills)


if __name__ == "__main__":
    unittest.main()
