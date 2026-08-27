"""
test_pdf.py
Validates PDF Report generation with sample data.
"""

import os
from pdf_generator import generate_pdf_report

def test_pdf_generation():
    doc_meta = {
        "file_type": "PDF",
        "page_count": 1,
        "ocr_used": False,
        "character_count": 2100,
        "word_count": 289
    }
    resume_skills = ["Python", "SQL", "Scikit-Learn", "PyTorch", "Pandas", "NumPy", "Docker", "AWS", "FastAPI", "Git"]
    sorted_results = [
        {
            "title": "Data Scientist",
            "category": "Data & Analytics",
            "hybrid_score": 88.5,
            "semantic_score": 85.0,
            "skill_score": 92.0,
            "matched_count": 9,
            "required_count": 10,
            "matched_skills": ["Python", "SQL", "Scikit-Learn", "Pandas", "NumPy", "Docker", "AWS", "Git"],
            "missing_skills": ["Statistics", "Feature Engineering"]
        },
        {
            "title": "Machine Learning Engineer",
            "category": "Artificial Intelligence",
            "hybrid_score": 84.2,
            "semantic_score": 82.0,
            "skill_score": 86.4,
            "matched_count": 8,
            "required_count": 11,
            "matched_skills": ["Python", "PyTorch", "Docker", "FastAPI", "Git"],
            "missing_skills": ["Kubernetes", "MLOps", "TensorFlow"]
        }
    ]
    recs = [
        {"skill": "Kubernetes", "count": 2, "roles": ["Machine Learning Engineer", "DevOps Engineer"]},
        {"skill": "Statistics", "count": 1, "roles": ["Data Scientist"]}
    ]
    
    pdf_data = generate_pdf_report(
        resume_filename="alex_chen_resume.pdf",
        doc_metadata=doc_meta,
        resume_skills=resume_skills,
        sorted_results=sorted_results,
        model_name="all-MiniLM-L6-v2",
        semantic_weight=70,
        recommendations=recs
    )
    
    out_file = "sample_report.pdf"
    with open(out_file, "wb") as f:
        f.write(pdf_data)
        
    print(f"Generated PDF report successfully: {out_file} ({len(pdf_data)} bytes)")
    assert len(pdf_data) > 1000, "PDF should be non-empty and well-formed"

if __name__ == "__main__":
    test_pdf_generation()
