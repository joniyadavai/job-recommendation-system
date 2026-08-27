"""
services/live_jobs_service.py
Live Job Listings Integration and External Feed Abstraction.
Supports curated live technology openings, search, and dynamic ingestion.
"""

import json
import urllib.request
from typing import List, Dict, Any, Optional


# Curated Live Technology Job Roles Feed
CURATED_LIVE_TECH_FEED = [
    {
        "id": "live_ai_rag_eng",
        "title": "Generative AI & RAG Solutions Architect",
        "company": "Cognitive Scale AI",
        "location": "Remote / San Francisco, CA",
        "category": "Artificial Intelligence",
        "seniority_level": "Lead",
        "min_experience_years": 5,
        "description": "Architect enterprise RAG pipelines, fine-tune LLMs using PyTorch, Hugging Face Transformers, and manage vector databases (Pinecone, ChromaDB). Lead MLOps deployment with Docker, Kubernetes, and FastAPI.",
        "required_skills": ["Python", "PyTorch", "LLMs", "Generative AI", "RAG", "LangChain", "Vector Databases", "Docker"],
        "preferred_skills": ["LlamaIndex", "Pinecone", "Hugging Face", "Kubernetes", "FastAPI", "MLOps"],
        "nice_to_have_skills": ["AWS", "CI/CD", "Redis"]
    },
    {
        "id": "live_data_snowflake_eng",
        "title": "Senior Data Platform Engineer",
        "company": "DataMesh Systems",
        "location": "Remote / New York, NY",
        "category": "Data & Analytics",
        "seniority_level": "Senior",
        "min_experience_years": 4,
        "description": "Build high-throughput streaming and batch data pipelines using Apache Spark, Kafka, Airflow, and Snowflake. Design data warehousing star schemas and automate ETL on AWS.",
        "required_skills": ["Python", "SQL", "Apache Spark", "Kafka", "Airflow", "Snowflake", "ETL"],
        "preferred_skills": ["AWS", "Docker", "Data Warehousing", "PostgreSQL", "Git"],
        "nice_to_have_skills": ["Databricks", "Kubernetes", "Redis"]
    },
    {
        "id": "live_fullstack_nextjs",
        "title": "Full Stack Cloud Application Engineer",
        "company": "Vanguard Tech Labs",
        "location": "Remote / Austin, TX",
        "category": "Software Engineering",
        "seniority_level": "Mid Level",
        "min_experience_years": 3,
        "description": "Develop full-stack web applications with React, Next.js, TypeScript, Tailwind CSS, Node.js, and FastAPI backend microservices connected to PostgreSQL and Redis.",
        "required_skills": ["TypeScript", "JavaScript", "React", "Next.js", "Python", "FastAPI", "PostgreSQL"],
        "preferred_skills": ["Tailwind CSS", "Node.js", "Docker", "REST APIs", "Git"],
        "nice_to_have_skills": ["GraphQL", "AWS", "CI/CD"]
    },
    {
        "id": "live_cloud_devops_lead",
        "title": "Cloud Infrastructure & Platform Lead",
        "company": "AeroCloud Global",
        "location": "Remote / Seattle, WA",
        "category": "Cloud & Infrastructure",
        "seniority_level": "Lead",
        "min_experience_years": 6,
        "description": "Lead multi-cloud AWS & GCP infrastructure using Terraform, Kubernetes cluster operations, GitHub Actions CI/CD pipelines, Prometheus/Grafana monitoring, and Zero Trust security.",
        "required_skills": ["AWS", "Kubernetes", "Docker", "Terraform", "CI/CD", "Linux", "Git"],
        "preferred_skills": ["GitHub Actions", "Prometheus", "Grafana", "Python", "Bash", "GCP"],
        "nice_to_have_skills": ["Ansible", "Cybersecurity", "SOC 2"]
    }
]


def fetch_live_job_listings(
    category_filter: Optional[str] = None,
    keyword_filter: Optional[str] = None,
    external_feed_url: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Fetches curated live job listings or parses an external authorized JSON job feed URL.
    """
    jobs = list(CURATED_LIVE_TECH_FEED)

    if external_feed_url:
        try:
            req = urllib.request.Request(
                external_feed_url,
                headers={"User-Agent": "AIJobMatchPro/2.0"}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                if response.status == 200:
                    external_data = json.loads(response.read().decode())
                    if isinstance(external_data, list):
                        jobs.extend(external_data)
        except Exception:
            # Fall back to curated list safely
            pass

    # Apply category filter
    if category_filter and category_filter != "All Categories":
        jobs = [j for j in jobs if j.get("category", "").lower() == category_filter.lower()]

    # Apply keyword search
    if keyword_filter and keyword_filter.strip():
        kw = keyword_filter.strip().lower()
        jobs = [
            j for j in jobs
            if kw in j.get("title", "").lower() or
               kw in j.get("description", "").lower() or
               any(kw in s.lower() for s in j.get("required_skills", []))
        ]

    return jobs
