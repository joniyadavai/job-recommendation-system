"""
test_app.py
Comprehensive Automated Unit and Integration Tests for AI Job Match Pro 2.0.
"""

import json
import os
import io
import unittest

from services.skill_database import get_skill_database, SkillDatabase
from services.skill_extractor import (
    extract_skills,
    extract_skills_exact,
    extract_skills_fuzzy,
    analyze_skill_gap,
    analyze_weighted_skill_gap,
    recommend_skills_to_learn,
    fuzzy_match_skill
)
from services.resume_parser import (
    parse_resume_sections,
    parse_json_resume,
    build_weighted_resume_text
)
from services.experience_matcher import (
    extract_years_of_experience,
    detect_seniority_level,
    calculate_experience_match_score,
    calculate_seniority_match_score,
    evaluate_candidate_experience
)
from services.matcher import compute_multi_factor_match
from services.extractor import clean_extracted_text, extract_text_from_json
from services.recruiter_service import export_candidates_to_csv
from llm.groq_client import GroqClient
from llm.explanations import generate_match_explanation, generate_learning_roadmap


class TestSkillDatabase(unittest.TestCase):

    def setUp(self):
        self.db = get_skill_database()

    def test_database_loaded_canonical_skills(self):
        canonical_list = self.db.get_all_canonical_skills()
        self.assertGreater(len(canonical_list), 30)
        self.assertIn("Python", canonical_list)
        self.assertIn("Docker", canonical_list)
        self.assertIn("PyTorch", canonical_list)

    def test_alias_resolution(self):
        self.assertEqual(self.db.get_canonical("python3"), "Python")
        self.assertEqual(self.db.get_canonical("py"), "Python")
        self.assertEqual(self.db.get_canonical("k8s"), "Kubernetes")
        self.assertEqual(self.db.get_canonical("scikit learn"), "Scikit-Learn")
        self.assertEqual(self.db.get_canonical("postgres"), "PostgreSQL")

    def test_runtime_skill_registration(self):
        self.db.register_skill("QuantumComputing", aliases=["quantum computing", "qiskit"], category="Quantum")
        self.assertEqual(self.db.get_canonical("qiskit"), "QuantumComputing")
        self.assertEqual(self.db.get_category_for_skill("QuantumComputing"), "Quantum")


class TestFuzzySkillsEngine(unittest.TestCase):

    def test_exact_and_fuzzy_extraction(self):
        sample_text = """
        Experienced Software Developer with hands-on proficiency in Python programming, 
        reactjs, PostgreSQL databases, and docker containerization. 
        Developed machine learning pipelines using Scikit-Learn and PyTorch.
        """
        extracted = extract_skills(sample_text, enable_fuzzy=True)
        expected = ["Docker", "Machine Learning", "PostgreSQL", "PyTorch", "Python", "React", "Scikit-Learn"]
        for skill in expected:
            self.assertIn(skill, extracted, f"Expected '{skill}' to be extracted.")

    def test_fuzzy_matching_variations(self):
        self.assertTrue(fuzzy_match_skill("python3", "Python"))
        self.assertTrue(fuzzy_match_skill("react.js", "React"))
        self.assertTrue(fuzzy_match_skill("postgres", "PostgreSQL"))

    def test_weighted_skill_gap_analysis(self):
        resume_skills = ["Python", "SQL", "Docker"]
        required = ["Python", "SQL", "Pandas"]
        preferred = ["Docker", "Kubernetes"]
        nice_to_have = ["AWS"]

        result = analyze_weighted_skill_gap(
            resume_skills=resume_skills,
            required_skills=required,
            preferred_skills=preferred,
            nice_to_have_skills=nice_to_have
        )

        self.assertIn("Python", result["matched_required"])
        self.assertIn("SQL", result["matched_required"])
        self.assertIn("Pandas", result["missing_required"])
        self.assertIn("Docker", result["matched_preferred"])
        self.assertIn("Kubernetes", result["missing_preferred"])
        self.assertGreater(result["weighted_skill_score"], 50.0)

    def test_recommend_skills_to_learn(self):
        resume_skills = ["Python", "SQL"]
        job_results = [
            {"title": "Data Scientist", "missing_required": ["Machine Learning", "Scikit-Learn"], "missing_preferred": ["Docker"]},
            {"title": "ML Engineer", "missing_required": ["PyTorch", "Docker"], "missing_preferred": ["Machine Learning"]}
        ]
        recs = recommend_skills_to_learn(resume_skills, job_results, top_n_jobs=2)
        skills_recommended = [r["skill"] for r in recs]
        self.assertIn("Docker", skills_recommended)
        self.assertIn("Machine Learning", skills_recommended)


class TestExperienceMatcher(unittest.TestCase):

    def test_extract_years_of_experience(self):
        text1 = "Senior AI Engineer with 5+ years of experience in deep learning."
        self.assertEqual(extract_years_of_experience(text1), 5.0)

        text2 = "Software Engineer at TechCorp (2020 - 2024)"
        self.assertGreaterEqual(extract_years_of_experience(text2), 4.0)

    def test_detect_seniority_level(self):
        text_sr = "Senior Machine Learning Engineer leading computer vision projects."
        self.assertEqual(detect_seniority_level(text_sr, years_of_exp=6.0), "Senior")

        text_jr = "Junior Web Developer eager to learn frontend frameworks."
        self.assertEqual(detect_seniority_level(text_jr, years_of_exp=1.0), "Junior")

    def test_seniority_and_experience_scoring(self):
        score_match = calculate_seniority_match_score("Senior", "Senior")
        self.assertEqual(score_match, 100.0)

        score_over = calculate_seniority_match_score("Senior", "Mid Level")
        self.assertGreater(score_over, 85.0)

        score_under = calculate_seniority_match_score("Junior", "Senior")
        self.assertLess(score_under, 70.0)


class TestResumeParser(unittest.TestCase):

    def test_layout_aware_sections(self):
        resume_raw = """
        Alex Chen
        alex@example.com

        SUMMARY
        Passionate AI Engineer with 4 years experience building LLM pipelines.

        TECHNICAL SKILLS
        Python, PyTorch, Transformers, Docker, FastAPI, PostgreSQL

        WORK EXPERIENCE
        Senior AI Engineer at Acme Corp (2021 - Present)
        - Designed and deployed RAG pipelines using Pinecone and LlamaIndex.
        - Built REST APIs in FastAPI with Docker.

        PROJECTS
        AI Resume Matcher
        - Built semantic matching system using SentenceTransformers.

        EDUCATION
        B.S. in Computer Science, University of Technology (2017 - 2021)
        """
        sections = parse_resume_sections(resume_raw)
        self.assertIn("Python", sections["skills"])
        self.assertIn("Acme Corp", sections["experience"])
        self.assertIn("University of Technology", sections["education"])
        self.assertIn("AI Resume Matcher", sections["projects"])
        self.assertIn("Passionate AI Engineer", sections["summary"])

    def test_json_resume_parsing(self):
        json_resume_data = {
            "basics": {
                "name": "Sarah Miller",
                "label": "Frontend Developer",
                "summary": "Experienced in React and Next.js."
            },
            "skills": [
                {"name": "Frontend", "keywords": ["React", "TypeScript", "HTML5", "CSS3"]}
            ],
            "work": [
                {
                    "company": "WebTech Inc",
                    "position": "Frontend Engineer",
                    "startDate": "2022-01-01",
                    "endDate": "Present",
                    "highlights": ["Built responsive dashboards using Next.js"]
                }
            ]
        }
        full_text, sections = parse_json_resume(json_resume_data)
        self.assertIn("Sarah Miller", full_text)
        self.assertIn("React", sections["skills"])
        self.assertIn("WebTech Inc", sections["experience"])


class TestMultiFactorMatcher(unittest.TestCase):

    def test_multi_factor_scoring(self):
        resume_skills = ["Python", "SQL", "Pandas", "NumPy", "Power BI", "Tableau", "Excel", "Data Visualization"]
        resume_text = "Data Analyst with 3 years of experience in Python, SQL, and Power BI."
        active_roles = [
            {
                "id": "data_analyst",
                "title": "Data Analyst",
                "category": "Data & Analytics",
                "seniority_level": "Mid Level",
                "min_experience_years": 2,
                "description": "Python, SQL, Pandas, NumPy, Power BI, Tableau, Excel, Data Visualization",
                "required_skills": ["Python", "SQL", "Pandas", "NumPy", "Power BI", "Tableau", "Excel", "Data Visualization"],
                "preferred_skills": ["Statistics", "Git"],
                "nice_to_have_skills": []
            },
            {
                "id": "mobile_dev",
                "title": "Mobile Developer",
                "category": "Software Engineering",
                "seniority_level": "Mid Level",
                "min_experience_years": 2,
                "description": "Flutter, Dart, React Native, Swift, Kotlin",
                "required_skills": ["Flutter", "Dart", "React Native", "Swift"],
                "preferred_skills": [],
                "nice_to_have_skills": []
            }
        ]

        cosine_sims = [0.88, 0.20]
        results = compute_multi_factor_match(
            resume_skills=resume_skills,
            resume_text=resume_text,
            experience_section_text=resume_text,
            cosine_sims=cosine_sims,
            active_roles=active_roles
        )

        self.assertEqual(results[0]["title"], "Data Analyst")
        self.assertGreater(results[0]["hybrid_score"], 80.0)
        self.assertLess(results[1]["hybrid_score"], 40.0)


class TestPDFGenerator(unittest.TestCase):

    def test_pdf_generation_content(self):
        from pdf_generator import generate_pdf_report
        doc_meta = {"file_type": "PDF", "page_count": 1, "ocr_used": False, "character_count": 600, "word_count": 100}
        resume_skills = ["Python", "Docker", "SQL", "FastAPI"]
        sorted_results = [{
            "title": "Software Developer",
            "category": "Software Engineering",
            "seniority_level": "Mid Level",
            "hybrid_score": 88.5,
            "semantic_score": 85.0,
            "skill_score": 92.0,
            "experience_score": 90.0,
            "matched_count": 4,
            "required_count": 5,
            "matched_required": ["Python", "Docker", "SQL", "FastAPI"],
            "missing_required": ["Kubernetes"],
            "matched_preferred": ["Git"],
            "missing_preferred": []
        }]
        recs = [{"skill": "Kubernetes", "count": 1, "roles": ["Software Developer"]}]

        pdf_bytes = generate_pdf_report(
            resume_filename="test_alex_chen.pdf",
            doc_metadata=doc_meta,
            resume_skills=resume_skills,
            sorted_results=sorted_results,
            model_name="all-MiniLM-L6-v2",
            semantic_weight=45,
            recommendations=recs
        )
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertGreater(len(pdf_bytes), 1000)


class TestRecruiterBatchAndExplanations(unittest.TestCase):

    def test_recruiter_csv_export(self):
        ranked = [
            {
                "filename": "candidate_1.pdf",
                "hybrid_score": 92.0,
                "semantic_score": 90.0,
                "skill_score": 95.0,
                "experience_score": 90.0,
                "candidate_seniority": "Senior",
                "candidate_years_exp": 5.0,
                "recommendation": "Strong Candidate",
                "matched_required": ["Python", "SQL"],
                "missing_required": [],
                "matched_preferred": ["Docker"],
                "missing_preferred": []
            }
        ]
        csv_text = export_candidates_to_csv(ranked, "Data Scientist")
        self.assertIn("candidate_1.pdf", csv_text)
        self.assertIn("Data Scientist", csv_text)
        self.assertIn("92.0", csv_text)

    def test_deterministic_explanation_fallback(self):
        job_match = {
            "title": "Data Scientist",
            "category": "Data & Analytics",
            "hybrid_score": 91.0,
            "semantic_score": 88.0,
            "skill_score": 95.0,
            "experience_score": 90.0,
            "seniority_level": "Mid Level",
            "matched_skills": ["Python", "SQL", "Machine Learning"],
            "missing_skills": ["Docker"]
        }
        explanation = generate_match_explanation(
            job_match=job_match,
            resume_skills=["Python", "SQL", "Machine Learning"],
            candidate_experience=3.5,
            candidate_seniority="Mid Level",
            groq_client=None
        )
        self.assertIn("Data Scientist", explanation)
        self.assertIn("Python", explanation)

    def test_deterministic_roadmap_fallback(self):
        roadmap = generate_learning_roadmap(
            target_roles=["Data Scientist"],
            current_skills=["Python", "SQL"],
            missing_skills=[{"skill": "Docker", "count": 2}],
            groq_client=None
        )
        self.assertIn("Week 1", roadmap)
        self.assertIn("Docker", roadmap)


if __name__ == "__main__":
    unittest.main()
