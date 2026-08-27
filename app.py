"""
AI-Based Job Recommendation & Skill Gap Analysis Platform (AI Match Pro 2.0)
===========================================================================
Enterprise-grade Career Intelligence Platform featuring:
- Fuzzy & Exact Skill Matching with RapidFuzz
- Multi-Tier Weighted Skill Importance (Required, Preferred, Nice-to-Have)
- Experience (Years) & Seniority Compatibility Matching
- Optional Cross-Encoder & Groq LLM Re-ranking Layers
- Explainable Match Reasoning, 4-Week Learning Roadmaps & ATS Audit
- Cover Letter, Outreach Message Generator & Interactive Resume Q&A Chat
- Recruiter Batch Ranking Mode & Live Tech Job Feeds
- Modern Micro-Animated Glassmorphic UI & Executive PDF Reporting
"""

import json
import os
import io
import re
from typing import List, Dict, Any, Tuple

import streamlit as st
import pandas as pd
from sentence_transformers import SentenceTransformer, util

# Services & Logic Imports
from services.skill_database import get_skill_database
from services.skill_extractor import extract_skills, analyze_weighted_skill_gap, recommend_skills_to_learn
from services.resume_parser import parse_resume_sections, build_weighted_resume_text
from services.extractor import extract_resume_text, validate_file
from services.experience_matcher import extract_years_of_experience, detect_seniority_level
from services.matcher import compute_multi_factor_match
from services.cross_encoder import rerank_with_cross_encoder
from services.recruiter_service import batch_rank_candidates, export_candidates_to_csv
from services.live_jobs_service import fetch_live_job_listings
from services.history_service import record_analysis_event, get_analysis_history, clear_analysis_history

# LLM Intelligence Imports
from llm.groq_client import GroqClient, get_groq_api_key
from llm.resume_ai import extract_skills_with_llm, parse_resume_with_llm, audit_resume_improvements
from llm.explanations import (
    generate_match_explanation,
    generate_learning_roadmap,
    generate_cover_letter,
    generate_outreach_messages
)
from llm.llm_reranker import rerank_top_jobs_with_llm
from llm.chat_assistant import answer_resume_question

# UI & Visualization Components
from components.ui import apply_custom_theme, render_hero_banner, render_footer
from components.cards import render_top_match_hero_html, render_job_card_html
from components.charts import (
    create_horizontal_match_bar_chart,
    create_radar_score_breakdown_chart,
    create_skills_gap_distribution_chart
)
from utils.helpers import generate_results_csv
from pdf_generator import generate_pdf_report


# -----------------------------------------------------------------------------
# 1. Streamlit Page Configuration & Design System
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Job Match Pro 2.0 | Smart Career Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_theme()


# -----------------------------------------------------------------------------
# 2. Dynamic Job Roles Loading & State Initialization
# -----------------------------------------------------------------------------
DEFAULT_ROLES_FILE = os.path.join(os.path.dirname(__file__), "data", "job_roles.json")
if not os.path.exists(DEFAULT_ROLES_FILE):
    DEFAULT_ROLES_FILE = os.path.join(os.path.dirname(__file__), "job_roles.json")


def load_default_job_roles() -> List[Dict[str, Any]]:
    """Loads default job roles from JSON data assets."""
    if os.path.exists(DEFAULT_ROLES_FILE):
        try:
            with open(DEFAULT_ROLES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass

    return [
        {
            "id": "data_analyst",
            "title": "Data Analyst",
            "category": "Data & Analytics",
            "seniority_level": "Mid Level",
            "min_experience_years": 2,
            "description": "Hands-on experience in Python, Pandas, NumPy, SQL, Power BI, Tableau, Excel, and exploratory data analysis.",
            "required_skills": ["Python", "SQL", "Pandas", "NumPy", "Power BI", "Tableau", "Excel", "Data Visualization"],
            "preferred_skills": ["Matplotlib", "Seaborn", "Exploratory Data Analysis", "Statistics", "Git"],
            "nice_to_have_skills": ["Jupyter Notebook", "Scikit-Learn"]
        },
        {
            "id": "data_scientist",
            "title": "Data Scientist",
            "category": "Data & Analytics",
            "seniority_level": "Mid Level",
            "min_experience_years": 3,
            "description": "Extracts insights, builds predictive models using Scikit-Learn, PyTorch, SQL, Statistics, and cloud deployments.",
            "required_skills": ["Python", "Machine Learning", "Scikit-Learn", "Pandas", "SQL", "Statistics"],
            "preferred_skills": ["Docker", "AWS", "Git", "FastAPI"],
            "nice_to_have_skills": ["Deep Learning", "PyTorch"]
        }
    ]


if "job_roles" not in st.session_state:
    st.session_state["job_roles"] = load_default_job_roles()

if "custom_roles" not in st.session_state:
    st.session_state["custom_roles"] = []

if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = []

# UI state for smart buttons / confirm dialogs
if "confirm_reset_roles" not in st.session_state:
    st.session_state["confirm_reset_roles"] = False

if "confirm_clear_history" not in st.session_state:
    st.session_state["confirm_clear_history"] = False


# -----------------------------------------------------------------------------
# 3. Model Loading & Embedding Computation with Caching
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def load_embedding_model(model_name: str) -> SentenceTransformer:
    """Loads and caches the selected SentenceTransformer model locally."""
    return SentenceTransformer(f"sentence-transformers/{model_name}")


@st.cache_data(show_spinner=False)
def get_cached_job_embeddings(
    model_name: str,
    job_ids: Tuple[str, ...],
    job_descriptions: Tuple[str, ...]
):
    """Precomputes and caches job description embeddings."""
    model = load_embedding_model(model_name)
    return model.encode(list(job_descriptions), convert_to_tensor=True)


# -----------------------------------------------------------------------------
# 4. Sidebar Controls & Settings
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
        <span style="font-size: 2rem;">🎯</span>
        <div>
            <h2 style="margin: 0; font-size: 1.35rem; font-weight: 800; color: #38bdf8;">AI Job Match Pro</h2>
            <p style="margin: 0; font-size: 0.78rem; color: #94a3b8;">Multi-Factor Intelligence 2.0</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Mode Selector
    app_mode = st.radio(
        "Navigation Mode",
        options=["🎯 Job Seeker Mode", "👥 Recruiter Batch Mode", "🌐 Live Tech Jobs", "📈 History & Growth"],
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("---")

    # ---------------- Groq API Settings ----------------
    with st.expander("🤖 Groq LLM Intelligence", expanded=False):
        user_groq_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_...",
            help="Enter your Groq API Key for explainable reasoning, ATS audit, cover letter & chat Q&A. Optional: system works 100% offline with local models without it."
        )
        selected_llm_model = st.selectbox(
            "LLM Model",
            options=["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
            index=0
        )

        active_groq_key = get_groq_api_key(user_groq_key)
        groq_client = GroqClient(api_key=active_groq_key, model=selected_llm_model)

        if groq_client.is_available():
            st.success("🟢 Groq LLM Connected", icon="✅")
        else:
            st.info("ℹ️ Local Mode Active (No API Key)")

    # ---------------- Neural Embedding Model ----------------
    model_option = st.selectbox(
        "🧠 Embedding Model",
        options=[
            "all-MiniLM-L6-v2 (⚡ Fast, Lightweight)",
            "all-mpnet-base-v2 (🎯 Accurate, In-Depth)"
        ],
        index=0,
        help="MiniLM is ultra-fast with high semantic quality; MPNet offers maximum accuracy with slightly higher compute cost."
    )
    selected_model_name = "all-MiniLM-L6-v2" if "MiniLM" in model_option else "all-mpnet-base-v2"

    # ---------------- Multi-Factor Scoring Weights ----------------
    with st.expander("⚖️ Multi-Factor Scoring Weights", expanded=False):
        st.caption("Customize the importance percentage for each matching dimension:")
        w_semantic = st.slider("Neural Semantic Similarity (%)", 10, 80, 45, 5)
        w_skills = st.slider("Weighted Skill Importance (%)", 10, 80, 35, 5)
        w_experience = st.slider("Years of Experience (%)", 0, 40, 10, 5)
        w_seniority = st.slider("Seniority Level Match (%)", 0, 40, 10, 5)

        total_weight_sum = w_semantic + w_skills + w_experience + w_seniority
        st.caption(f"📊 **Weight Balance:** {w_semantic}% Sem • {w_skills}% Skills • {w_experience}% Exp • {w_seniority}% Sen")

    # ---------------- Advanced Reranking Toggles ----------------
    with st.expander("🔬 Advanced Re-ranking Layers", expanded=False):
        enable_cross_encoder = st.checkbox(
            "Enable Cross-Encoder Re-ranking",
            value=False,
            help="Applies a 2nd-stage ms-marco Cross-Encoder to refine top matches."
        )
        enable_llm_rerank = st.checkbox(
            "Enable Groq LLM Re-ranking",
            value=False,
            help="Uses Groq LLM to verify top shortlist candidate order."
        )

    st.markdown("---")

    # ---------------- Dynamic Job Roles Manager ----------------
    with st.expander("➕ Dynamic Job Roles Manager", expanded=False):
        st.markdown("<p style='font-size:0.82rem; color:#94a3b8;'>Add custom roles for current session.</p>", unsafe_allow_html=True)
        with st.form("custom_job_role_form", clear_on_submit=True):
            new_title = st.text_input("Job Title *", placeholder="e.g. Lead Cloud Architect")
            new_category = st.selectbox("Category", ["Software Engineering", "Data & Analytics", "Artificial Intelligence", "Cloud & Infrastructure", "Security & Systems", "Product & IT"])
            new_sen = st.selectbox("Seniority Level", ["Junior", "Mid Level", "Senior", "Lead", "Principal"])
            new_min_exp = st.number_input("Min Experience (Years)", min_value=0, max_value=20, value=3)
            new_desc = st.text_area("Job Description *", placeholder="Responsibilities, tech stack, workflows...", height=90)
            new_req_skills = st.text_input("Required Skills (comma-separated)", placeholder="e.g. Python, Docker, Kubernetes")
            new_pref_skills = st.text_input("Preferred Skills (optional)", placeholder="e.g. Terraform, AWS, Prometheus")

            if st.form_submit_button("➕ Add Custom Role", use_container_width=True):
                if new_title.strip() and new_desc.strip():
                    req_list = [s.strip() for s in new_req_skills.split(",") if s.strip()] or extract_skills(new_desc)
                    pref_list = [s.strip() for s in new_pref_skills.split(",") if s.strip()]
                    custom_role = {
                        "id": f"custom_{len(st.session_state['job_roles']) + 1}",
                        "title": new_title.strip(),
                        "category": new_category,
                        "seniority_level": new_sen,
                        "min_experience_years": int(new_min_exp),
                        "description": new_desc.strip(),
                        "required_skills": req_list,
                        "preferred_skills": pref_list,
                        "nice_to_have_skills": []
                    }
                    st.session_state["job_roles"].append(custom_role)
                    st.session_state["custom_roles"].append(custom_role)
                    st.success(f"✅ Added **{new_title}** successfully!")
                else:
                    st.warning("⚠️ Please fill in Job Title and Description.")

        st.markdown(f"**Total Active Roles:** `{len(st.session_state['job_roles'])}`")

        # Smart reset button with confirmation
        if st.session_state["custom_roles"]:
            if not st.session_state["confirm_reset_roles"]:
                if st.button("🔄 Reset to Default Roles", use_container_width=True):
                    st.session_state["confirm_reset_roles"] = True
                    st.rerun()
            else:
                st.warning("⚠️ This will remove all custom roles. Are you sure?")
                col_yes, col_no = st.columns(2)
                with col_yes:
                    if st.button("✅ Yes, Reset", use_container_width=True, type="primary"):
                        st.session_state["job_roles"] = load_default_job_roles()
                        st.session_state["custom_roles"] = []
                        st.session_state["confirm_reset_roles"] = False
                        st.rerun()
                with col_no:
                    if st.button("❌ Cancel", use_container_width=True):
                        st.session_state["confirm_reset_roles"] = False
                        st.rerun()

    # Privacy Guarantee Badge
    st.markdown("""
    <div style="background: rgba(16, 185, 129, 0.08); border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 10px; padding: 10px; margin-top: 15px;">
        <div style="font-size: 0.78rem; font-weight: 700; color: #10b981;">🔒 100% LOCAL & SECURE</div>
        <div style="font-size: 0.72rem; color: #94a3b8; margin-top: 2px;">Document parsing, OCR, and embedding computations run strictly on your machine.</div>
    </div>
    """, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 5. Main View Controller Based on Mode
# -----------------------------------------------------------------------------

# =============================================================================
# MODE 1: 🎯 JOB SEEKER MODE
# =============================================================================
if app_mode == "🎯 Job Seeker Mode":
    render_hero_banner()

    # Professional File Uploader
    st.markdown("""
    <div style="margin-bottom: 4px;">
        <span style="font-size: 1rem; font-weight: 700; color: #f8fafc;">📄 Upload Your Resume</span>
        <span style="font-size: 0.78rem; color: #94a3b8; margin-left: 10px;">PDF, DOCX, or JSON Resume format · Max 5 MB</span>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload Resume",
        type=["pdf", "docx", "json"],
        help="Upload your latest resume to discover multi-factor matches, skill gaps, roadmaps, and career tools.",
        label_visibility="collapsed"
    )

    if uploaded_file is not None:
        # Success state banner
        st.markdown(f"""
        <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.35);
                    border-radius: 12px; padding: 12px 18px; margin-bottom: 16px; display: flex; align-items: center; gap: 12px;">
            <span style="font-size: 1.5rem;">✅</span>
            <div>
                <div style="font-weight: 700; color: #10b981; font-size: 0.9rem;">Resume Uploaded Successfully</div>
                <div style="color: #94a3b8; font-size: 0.78rem;">{uploaded_file.name} · Ready for multi-factor analysis</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        is_valid, validation_err = validate_file(uploaded_file, max_size_mb=5.0)
        if not is_valid:
            st.error(f"❌ {validation_err}")
        else:
            try:
                # Execution Pipeline with Progress Bar
                with st.status("🔍 Analyzing Resume & Computing Multi-Factor Matches...", expanded=True) as status:

                    # Step 1: Text & OCR Extraction
                    st.write("📄 **Step 1/4:** Ingesting document & evaluating OCR requirements...")
                    resume_text, doc_metadata = extract_resume_text(uploaded_file)

                    if len(resume_text.strip()) < 40:
                        status.update(label="❌ Insufficient readable text extracted", state="error", expanded=True)
                        st.error("Could not extract readable text (< 40 characters). If this is an image-only PDF, ensure Tesseract OCR is installed or upload a digital PDF/DOCX/JSON.")
                        st.stop()

                    # Step 2: Section Parsing & Skill Extraction
                    st.write("🧩 **Step 2/4:** Parsing layout-aware sections & extracting skills with fuzzy RapidFuzz engine...")
                    parsed_sections = parse_resume_sections(resume_text)
                    resume_skills = extract_skills(resume_text, enable_fuzzy=True, fuzzy_threshold=88.0)
                    weighted_resume_text = build_weighted_resume_text(parsed_sections, resume_text)

                    # Optional LLM-assisted Skill Enrichment
                    if groq_client.is_available():
                        st.write("🤖 **Step 2b:** Enriching implicit & domain skills with Groq LLM...")
                        enriched_skills, _ = extract_skills_with_llm(resume_text, groq_client)
                        resume_skills = sorted(list(set(resume_skills).union(enriched_skills)))

                    # Step 3: Embeddings Generation
                    st.write(f"🧠 **Step 3/4:** Generating neural embeddings with `{selected_model_name}`...")
                    model = load_embedding_model(selected_model_name)
                    resume_embedding = model.encode(weighted_resume_text, convert_to_tensor=True)

                    active_roles = st.session_state["job_roles"]
                    job_ids = tuple(job.get("id", str(i)) for i, job in enumerate(active_roles))
                    job_descriptions = tuple(job["description"] for job in active_roles)
                    job_embeddings = get_cached_job_embeddings(selected_model_name, job_ids, job_descriptions)

                    # Step 4: Multi-Factor Hybrid Similarity
                    st.write("⚖️ **Step 4/4:** Computing multi-factor scores (Semantic + Weighted Skills + Experience + Seniority)...")
                    cosine_sims = util.cos_sim(resume_embedding, job_embeddings)[0].tolist()

                    scoring_weights = {
                        "semantic": w_semantic / 100.0,
                        "skills": w_skills / 100.0,
                        "experience": w_experience / 100.0,
                        "seniority": w_seniority / 100.0
                    }

                    sorted_results = compute_multi_factor_match(
                        resume_skills=resume_skills,
                        resume_text=resume_text,
                        experience_section_text=parsed_sections.get("experience", ""),
                        cosine_sims=cosine_sims,
                        active_roles=active_roles,
                        weights=scoring_weights,
                        fuzzy_threshold=85.0
                    )

                    # Step 5: Optional Second-Stage Re-ranking
                    if enable_cross_encoder:
                        st.write("🔬 **Step 5a:** Applying Cross-Encoder re-ranking on top candidates...")
                        sorted_results = rerank_with_cross_encoder(resume_text, sorted_results)

                    if enable_llm_rerank and groq_client.is_available():
                        st.write("🤖 **Step 5b:** Applying Groq LLM re-ranking on shortlist...")
                        sorted_results = rerank_top_jobs_with_llm(
                            resume_summary=f"{parsed_sections.get('summary', '')} Skills: {', '.join(resume_skills[:15])}",
                            top_candidates=sorted_results,
                            groq_client=groq_client
                        )

                    status.update(label="✅ Analysis & Multi-Factor Matching Complete!", state="complete", expanded=False)

                top_match = sorted_results[0]
                if top_match["hybrid_score"] >= 80.0:
                    st.balloons()
                    st.toast(f"🎉 Strong Match Found! {top_match['title']} ({top_match['hybrid_score']}% Compatibility)", icon="🎯")

                # Record in History Tracker
                record_analysis_event(
                    filename=uploaded_file.name,
                    top_match_title=top_match["title"],
                    top_match_score=top_match["hybrid_score"],
                    extracted_skills_count=len(resume_skills),
                    top_missing_skills=top_match.get("missing_required", [])
                )

                # Skill Recommendations
                recommendations = recommend_skills_to_learn(resume_skills, sorted_results, top_n_jobs=6)

                # Export Data Formats
                pdf_data = generate_pdf_report(
                    resume_filename=uploaded_file.name,
                    doc_metadata=doc_metadata,
                    resume_skills=resume_skills,
                    sorted_results=sorted_results,
                    model_name=selected_model_name,
                    semantic_weight=w_semantic,
                    recommendations=recommendations,
                    weights_summary=f"{w_semantic}% Sem • {w_skills}% Skills • {w_experience}% Exp • {w_seniority}% Sen"
                )
                csv_data = generate_results_csv(sorted_results)

                # Top Match Hero Box + Download Actions
                col_hero, col_action = st.columns([3.4, 1.3])
                with col_hero:
                    st.markdown(render_top_match_hero_html(top_match), unsafe_allow_html=True)

                with col_action:
                    st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
                    clean_fname = re.sub(r'[^a-zA-Z0-9_\-]', '_', uploaded_file.name)
                    st.download_button(
                        label="📄 Download PDF Report",
                        data=pdf_data,
                        file_name=f"job_recommendation_{clean_fname}.pdf",
                        mime="application/pdf",
                        type="primary",
                        use_container_width=True,
                        help="Executive PDF Report with multi-factor charts, gap matrices, and roadmap."
                    )
                    st.download_button(
                        label="📊 Export Results (CSV)",
                        data=csv_data,
                        file_name=f"job_recommendation_{clean_fname}.csv",
                        mime="text/csv",
                        use_container_width=True,
                        help="Export ranked roles, detailed component scores, and skill gaps."
                    )
                    st.markdown(f"""
                    <div style="background: rgba(56, 189, 248, 0.08); border: 1px solid rgba(56, 189, 248, 0.2);
                                border-radius: 10px; padding: 10px; margin-top: 8px; text-align: center;">
                        <div style="font-size: 1.3rem; font-weight: 800; color: #38bdf8;">{len(sorted_results)}</div>
                        <div style="font-size: 0.72rem; color: #94a3b8;">roles ranked</div>
                        <div style="font-size: 1.3rem; font-weight: 800; color: #818cf8; margin-top: 6px;">{len(resume_skills)}</div>
                        <div style="font-size: 0.72rem; color: #94a3b8;">skills found</div>
                    </div>
                    """, unsafe_allow_html=True)

                # -------------------------------------------------------------
                # 6. Interactive Feature Tabs
                # -------------------------------------------------------------
                tab_results, tab_ai_roadmap, tab_ats, tab_tools, tab_chat, tab_gap, tab_preview = st.tabs([
                    "📊 Match Results",
                    "💡 Explainable AI & Roadmap",
                    "📝 ATS Resume Improvement",
                    "✉️ Cover Letter & Outreach",
                    "💬 Interactive Q&A Chat",
                    "🧩 Skill Gap Matrix",
                    "📄 Resume Preview & Sections"
                ])

                # ---------------- TAB 1: Match Results ----------------
                with tab_results:
                    st.markdown("### 📈 Visual Match Comparison")
                    chart_fig = create_horizontal_match_bar_chart(sorted_results)
                    st.plotly_chart(chart_fig, use_container_width=True)

                    st.markdown("---")
                    st.markdown("### 🗂️ All Ranked Job Roles")

                    cols = st.columns(2)
                    for idx, job in enumerate(sorted_results):
                        with cols[idx % 2]:
                            st.markdown(render_job_card_html(job, idx), unsafe_allow_html=True)
                            with st.expander(f"🔍 Factor Radar & Full Specs ({job['title']})"):
                                radar_fig = create_radar_score_breakdown_chart(job)
                                st.plotly_chart(radar_fig, use_container_width=True)
                                st.write(f"**Responsibilities & Scope:**\n{job['description']}")

                # ---------------- TAB 2: Explainable AI & Roadmap ----------------
                with tab_ai_roadmap:
                    st.markdown("### 💡 Why Your Top Job Matches You")

                    explanation_md = generate_match_explanation(
                        job_match=top_match,
                        resume_skills=resume_skills,
                        candidate_experience=top_match.get("candidate_years_of_exp", 0.0),
                        candidate_seniority=top_match.get("candidate_seniority", "Mid Level"),
                        groq_client=groq_client
                    )
                    st.markdown(f"""
                    <div class="section-box">
                        {explanation_md}
                    </div>
                    """, unsafe_allow_html=True)

                    # Copy to clipboard via text_area (Streamlit-native, no JS)
                    with st.expander("📋 Copy Explanation Text"):
                        st.text_area("Match Explanation", explanation_md, height=150, label_visibility="collapsed")

                    st.markdown("---")
                    st.markdown("### 🗺️ Personalized 4-Week Career Learning Roadmap")
                    st.caption("Strategic weekly plan to bridge skill gaps across your target roles:")

                    roadmap_md = generate_learning_roadmap(
                        target_roles=[r["title"] for r in sorted_results[:3]],
                        current_skills=resume_skills,
                        missing_skills=recommendations,
                        groq_client=groq_client
                    )
                    st.markdown(f"""
                    <div class="section-box">
                        {roadmap_md}
                    </div>
                    """, unsafe_allow_html=True)

                    # Download roadmap as .txt
                    st.download_button(
                        label="📚 Download Learning Roadmap (.txt)",
                        data=roadmap_md,
                        file_name=f"learning_roadmap_{clean_fname}.txt",
                        mime="text/plain",
                        use_container_width=False,
                        help="Save your 4-week personalized roadmap."
                    )

                # ---------------- TAB 3: ATS Resume Improvement ----------------
                with tab_ats:
                    st.markdown("### ✨ Resume Improvement Assistant & ATS Optimization")
                    st.caption("Actionable recommendations, STAR-method bullet points, and keyword density audit:")

                    target_field = st.selectbox(
                        "Target Role Focus for Resume Optimization",
                        options=[r["title"] for r in sorted_results[:6]],
                        index=0
                    )

                    # Context-aware: disable if no Groq but show offline fallback note
                    llm_note = "" if groq_client.is_available() else " (Local Fallback — Add Groq Key for AI-powered audit)"
                    if st.button(f"✨ Improve Resume for {target_field}{llm_note}", type="primary", use_container_width=True):
                        with st.spinner(f"Auditing resume for {target_field}..."):
                            audit_md = audit_resume_improvements(
                                resume_text=resume_text,
                                target_career=target_field,
                                groq_client=groq_client
                            )
                            st.markdown(f"""
                            <div class="section-box">
                                {audit_md}
                            </div>
                            """, unsafe_allow_html=True)

                            # Copy / Download options
                            dl_col1, dl_col2 = st.columns(2)
                            with dl_col1:
                                st.download_button(
                                    "📥 Download ATS Report (.txt)",
                                    data=audit_md,
                                    file_name=f"ats_audit_{clean_fname}.txt",
                                    mime="text/plain",
                                    use_container_width=True
                                )
                            with dl_col2:
                                with st.expander("📋 Copy Report Text"):
                                    st.text_area("ATS Audit", audit_md, height=120, label_visibility="collapsed")

                # ---------------- TAB 4: Cover Letter & Outreach ----------------
                with tab_tools:
                    st.markdown("### ✉️ Customized Career Collateral Generator")
                    st.caption("Generate professional cover letters and recruiter outreach messages grounded in your real background:")

                    selected_tool_role = st.selectbox(
                        "Select Target Role for Outreach",
                        options=[r["title"] for r in sorted_results],
                        index=0
                    )
                    selected_job_obj = next(j for j in sorted_results if j["title"] == selected_tool_role)

                    tool_col1, tool_col2 = st.columns(2)
                    with tool_col1:
                        target_company = st.text_input("🏢 Target Company Name", placeholder="e.g. Google, Stripe, Acme Corp")
                    with tool_col2:
                        candidate_name_input = st.text_input("👤 Your Full Name", placeholder="e.g. Alex Chen")

                    sub_tab1, sub_tab2 = st.tabs(["✉️ Cover Letter", "💼 Recruiter Message"])

                    with sub_tab1:
                        if st.button("✉️ Generate Tailored Cover Letter", type="primary", use_container_width=True):
                            with st.spinner("Drafting your cover letter..."):
                                cover_md = generate_cover_letter(
                                    job_title=selected_job_obj["title"],
                                    company=target_company or "the Hiring Team",
                                    job_description=selected_job_obj["description"],
                                    resume_summary=parsed_sections.get("summary", ""),
                                    candidate_skills=resume_skills,
                                    groq_client=groq_client
                                )
                                st.text_area("✏️ Editable Cover Letter", cover_md, height=350)
                                dl_col1, dl_col2 = st.columns(2)
                                with dl_col1:
                                    st.download_button(
                                        "📥 Download Cover Letter (.txt)",
                                        data=cover_md,
                                        file_name=f"cover_letter_{selected_tool_role.lower().replace(' ', '_')}.txt",
                                        mime="text/plain",
                                        use_container_width=True
                                    )

                    with sub_tab2:
                        if st.button("💼 Generate Recruiter Outreach Messages", type="primary", use_container_width=True):
                            with st.spinner("Creating outreach message templates..."):
                                outreach_md = generate_outreach_messages(
                                    job_title=selected_job_obj["title"],
                                    company=target_company or "Target Company",
                                    candidate_name=candidate_name_input or "Candidate",
                                    candidate_background=parsed_sections.get("summary", ""),
                                    key_skills=selected_job_obj.get("matched_required", resume_skills[:4]),
                                    groq_client=groq_client
                                )
                                st.markdown(f"""
                                <div class="section-box">
                                    {outreach_md}
                                </div>
                                """, unsafe_allow_html=True)

                                dl_col1, dl_col2 = st.columns(2)
                                with dl_col1:
                                    st.download_button(
                                        "📥 Download Outreach Messages (.txt)",
                                        data=outreach_md,
                                        file_name=f"outreach_{selected_tool_role.lower().replace(' ', '_')}.txt",
                                        mime="text/plain",
                                        use_container_width=True
                                    )
                                with dl_col2:
                                    with st.expander("📋 Copy Outreach Text"):
                                        st.text_area("Outreach", outreach_md, height=100, label_visibility="collapsed")

                # ---------------- TAB 5: Interactive Q&A Chat ----------------
                with tab_chat:
                    st.markdown("### 💬 Ask Questions About Your Resume & Career Path")
                    st.caption("Chat with an AI advisor who understands your uploaded resume and target job matches.")

                    for msg in st.session_state["chat_messages"]:
                        with st.chat_message(msg["role"]):
                            st.write(msg["content"])

                    if user_query := st.chat_input("Ask a question (e.g. 'What are my top strengths for Data Scientist?')"):
                        st.session_state["chat_messages"].append({"role": "user", "content": user_query})
                        with st.chat_message("user"):
                            st.write(user_query)

                        with st.chat_message("assistant"):
                            with st.spinner("Thinking..."):
                                answer = answer_resume_question(
                                    question=user_query,
                                    resume_text=resume_text,
                                    resume_skills=resume_skills,
                                    top_matches=sorted_results,
                                    chat_history=st.session_state["chat_messages"],
                                    groq_client=groq_client
                                )
                                st.write(answer)
                                st.session_state["chat_messages"].append({"role": "assistant", "content": answer})

                    # Clear chat button
                    if st.session_state["chat_messages"]:
                        if st.button("🗑️ Clear Chat History", use_container_width=False):
                            st.session_state["chat_messages"] = []
                            st.rerun()

                # ---------------- TAB 6: Skill Gap Matrix ----------------
                with tab_gap:
                    st.markdown("### 🧩 Candidate Skill Inventory")
                    if resume_skills:
                        chips_html = "".join([f'<span class="skill-chip resume" title="{s}">• {s}</span>' for s in resume_skills])
                        st.markdown(f"""
                        <div class="section-box">
                            <div class="section-box-title">📋 Extracted Technical Competencies ({len(resume_skills)} Identified)</div>
                            <div style="margin-top: 8px; line-height: 2;">{chips_html}</div>
                        </div>
                        """, unsafe_allow_html=True)

                    st.markdown("### 💡 High-Impact Missing Skills Across Top Roles")
                    if recommendations:
                        gap_fig = create_skills_gap_distribution_chart(recommendations)
                        st.plotly_chart(gap_fig, use_container_width=True)

                    st.markdown("### 📊 Comprehensive Skill Gap Matrix Table")
                    matrix_df = pd.DataFrame([
                        {
                            "Job Role": r["title"],
                            "Category": r["category"],
                            "Match (%)": r["hybrid_score"],
                            "Skill Score (%)": r["skill_score"],
                            "Req. Coverage": f"{len(r.get('matched_required', []))} / {r.get('required_count', 0)}",
                            "Matched Required": ", ".join(r.get("matched_required", [])),
                            "Missing Required": ", ".join(r.get("missing_required", []))
                        }
                        for r in sorted_results
                    ])
                    st.dataframe(matrix_df, use_container_width=True, hide_index=True)

                    st.download_button(
                        "📥 Download Skill Gap Matrix (CSV)",
                        data=matrix_df.to_csv(index=False),
                        file_name=f"skill_gap_matrix_{clean_fname}.csv",
                        mime="text/csv",
                        use_container_width=False
                    )

                # ---------------- TAB 7: Resume Preview & Sections ----------------
                with tab_preview:
                    st.markdown("### 📑 Document Summary & Metadata")
                    m1, m2, m3, m4 = st.columns(4)
                    with m1:
                        st.metric("File Type", doc_metadata.get("file_type", "Unknown"))
                    with m2:
                        st.metric("Word Count", f"{doc_metadata.get('word_count', 0):,}")
                    with m3:
                        st.metric("Character Count", f"{doc_metadata.get('character_count', 0):,}")
                    with m4:
                        ocr_tag = "Active (OCR fallback used)" if doc_metadata.get("ocr_used") else "Native Digital Text"
                        st.metric("OCR Engine", ocr_tag)

                    if doc_metadata.get("ocr_status") and "not required" not in doc_metadata.get("ocr_status", "").lower():
                        st.info(f"ℹ️ **Extraction Note:** {doc_metadata['ocr_status']}")

                    st.markdown("### 📂 Parsed Resume Sections")
                    section_icons = {
                        "summary": "👤",
                        "skills": "🛠️",
                        "experience": "💼",
                        "education": "🎓",
                        "projects": "🚀",
                        "certifications": "📜",
                        "achievements": "🏆",
                        "languages": "🌐",
                        "other": "📄"
                    }
                    for s_key, s_content in parsed_sections.items():
                        if s_content.strip():
                            icon = section_icons.get(s_key, "📌")
                            title = s_key.capitalize()
                            st.markdown(f"""
                            <div class="section-box">
                                <div class="section-box-title">{icon} {title} Section</div>
                                <div style="font-size: 0.88rem; color: #cbd5e1; white-space: pre-wrap; line-height: 1.5;">{s_content}</div>
                            </div>
                            """, unsafe_allow_html=True)

                    with st.expander("📜 View Full Extracted Raw Text"):
                        st.text_area("Raw Text Content", resume_text, height=350)

            except Exception as err:
                st.error(f"❌ An error occurred while processing your resume: {str(err)}")
                with st.expander("🔍 Show Diagnostic Details"):
                    st.exception(err)

    else:
        # Empty State Landing
        st.markdown("""
        <div style="background: rgba(255, 255, 255, 0.02); border: 2px dashed rgba(148, 163, 184, 0.2);
                    border-radius: 16px; padding: 48px 20px; text-align: center; margin-top: 10px;">
            <span style="font-size: 3.5rem;">📄</span>
            <h3 style="color: #f8fafc; font-weight: 700; margin-top: 16px;">Ready to Analyze Your Resume</h3>
            <p style="color: #94a3b8; max-width: 600px; margin: 0 auto 20px auto; font-size: 0.95rem; line-height: 1.6;">
                Upload your resume (PDF, DOCX, or JSON) above to initiate multi-factor hybrid similarity matching,
                weighted skill gap analysis, personalized roadmaps, and career tools.
            </p>
            <div style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap; margin-top: 8px;">
                <span style="background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.25); border-radius: 8px;
                             padding: 6px 14px; font-size: 0.8rem; color: #38bdf8;">🤖 AI Skill Extraction</span>
                <span style="background: rgba(129,140,248,0.1); border: 1px solid rgba(129,140,248,0.25); border-radius: 8px;
                             padding: 6px 14px; font-size: 0.8rem; color: #818cf8;">⚖️ Multi-Factor Scoring</span>
                <span style="background: rgba(52,211,153,0.1); border: 1px solid rgba(52,211,153,0.25); border-radius: 8px;
                             padding: 6px 14px; font-size: 0.8rem; color: #34d399;">🗺️ 4-Week Roadmap</span>
                <span style="background: rgba(251,191,36,0.1); border: 1px solid rgba(251,191,36,0.25); border-radius: 8px;
                             padding: 6px 14px; font-size: 0.8rem; color: #fbbf24;">✉️ Cover Letter</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<h4 style='margin-top: 32px; color: #38bdf8;'>🎯 Supported Target Job Roles</h4>", unsafe_allow_html=True)
        roles_preview = st.session_state["job_roles"]
        preview_cols = st.columns(3)
        for idx, role in enumerate(roles_preview):
            with preview_cols[idx % 3]:
                skills_preview = ", ".join(role.get("required_skills", [])[:4])
                seniority_color = {"Junior": "#34d399", "Mid Level": "#38bdf8", "Senior": "#818cf8", "Lead": "#f59e0b", "Principal": "#f87171"}.get(role.get("seniority_level", ""), "#94a3b8")
                st.markdown(f"""
                <div style="background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(148, 163, 184, 0.12);
                            border-radius: 12px; padding: 16px; margin-bottom: 14px;
                            transition: border-color 0.2s ease;">
                    <div style="font-weight: 700; font-size: 0.95rem; color: #f8fafc; margin-bottom: 4px;">{role['title']}</div>
                    <div style="font-size: 0.75rem; color: #38bdf8; margin-bottom: 6px;">{role.get('category', 'General')}</div>
                    <span style="background: rgba(56,189,248,0.1); color: {seniority_color}; border-radius: 6px;
                                 padding: 2px 8px; font-size: 0.7rem; font-weight: 700;">{role.get('seniority_level', 'Mid Level')}</span>
                    <div style="font-size: 0.75rem; color: #94a3b8; line-height: 1.4; margin-top: 8px;">Core Skills: {skills_preview}...</div>
                </div>
                """, unsafe_allow_html=True)


# =============================================================================
# MODE 2: 👥 RECRUITER BATCH MODE
# =============================================================================
elif app_mode == "👥 Recruiter Batch Mode":
    st.markdown("""
    <div class="hero-header">
        <div class="header-badge">👥 Recruiter Talent Screening Engine</div>
        <h1>Batch Candidate Ranking & Shortlisting</h1>
        <p>Evaluate and rank multiple candidate resumes against a single Job Description simultaneously with multi-factor scoring and CSV leaderboard export.</p>
    </div>
    """, unsafe_allow_html=True)

    col_role_select, col_custom = st.columns([1.5, 2.5])
    with col_role_select:
        rec_role_titles = [r["title"] for r in st.session_state["job_roles"]]
        chosen_role_title = st.selectbox("Select Target Job Role", rec_role_titles, index=0)
        target_job_obj = next(r for r in st.session_state["job_roles"] if r["title"] == chosen_role_title)

    with col_custom:
        custom_jd_input = st.text_area(
            "Or Paste Custom Job Description",
            placeholder="Paste custom role requirements to override selected role...",
            height=100
        )
        if custom_jd_input.strip():
            target_job_obj = {
                "id": "recruiter_custom_job",
                "title": f"Custom Role ({chosen_role_title})",
                "category": "Custom Screening",
                "seniority_level": target_job_obj.get("seniority_level", "Mid Level"),
                "min_experience_years": target_job_obj.get("min_experience_years", 2),
                "description": custom_jd_input.strip(),
                "required_skills": extract_skills(custom_jd_input),
                "preferred_skills": [],
                "nice_to_have_skills": []
            }

    st.markdown("""
    <div style="margin-bottom: 4px;">
        <span style="font-size: 0.9rem; font-weight: 700; color: #f8fafc;">📂 Upload Candidate Resumes</span>
        <span style="font-size: 0.78rem; color: #94a3b8; margin-left: 10px;">PDF, DOCX, or JSON · Multiple files supported</span>
    </div>
    """, unsafe_allow_html=True)

    batch_files = st.file_uploader(
        "Upload Candidate Resumes",
        type=["pdf", "docx", "json"],
        accept_multiple_files=True,
        help="Upload 2 or more resumes to generate an instant candidate ranking leaderboard.",
        label_visibility="collapsed"
    )

    # Context-aware button: disabled if no files uploaded
    has_batch_files = batch_files and len(batch_files) > 0
    if not has_batch_files:
        st.markdown("""
        <div style="background: rgba(148,163,184,0.06); border: 1px dashed rgba(148,163,184,0.2);
                    border-radius: 10px; padding: 14px; text-align: center; color: #64748b; font-size: 0.85rem;">
            ⬆️ Upload at least one candidate resume to enable ranking
        </div>
        """, unsafe_allow_html=True)
    else:
        st.success(f"✅ **{len(batch_files)} resume(s)** ready for batch ranking.")
        if st.button(f"🚀 Rank {len(batch_files)} Candidate(s) Against '{chosen_role_title}'", type="primary", use_container_width=True):
            with st.spinner("Batch parsing and ranking candidate resumes..."):
                embedding_model = load_embedding_model(selected_model_name)
                scoring_weights = {
                    "semantic": w_semantic / 100.0,
                    "skills": w_skills / 100.0,
                    "experience": w_experience / 100.0,
                    "seniority": w_seniority / 100.0
                }

                ranked_candidates = batch_rank_candidates(
                    job_role=target_job_obj,
                    uploaded_resumes=batch_files,
                    embedding_model=embedding_model,
                    weights=scoring_weights,
                    fuzzy_threshold=85.0
                )

                recruiter_csv = export_candidates_to_csv(ranked_candidates, target_job_obj["title"])

                st.markdown("### 🏆 Candidate Ranking Leaderboard")
                st.download_button(
                    label="📊 Export Full Leaderboard (CSV)",
                    data=recruiter_csv,
                    file_name=f"candidate_ranking_{chosen_role_title.lower().replace(' ', '_')}.csv",
                    mime="text/csv",
                    type="primary"
                )

                # Leaderboard Table
                board_df = pd.DataFrame([
                    {
                        "Rank": idx + 1,
                        "Candidate File": c["filename"],
                        "Match Score (%)": c["hybrid_score"],
                        "Semantic (%)": c["semantic_score"],
                        "Skill Score (%)": c["skill_score"],
                        "Experience (Yrs)": f"{c['candidate_years_exp']} yrs ({c['candidate_seniority']})",
                        "Recommendation": c["recommendation"],
                        "Matched Required": ", ".join(c["matched_required"][:5]) or "None",
                        "Missing Required": ", ".join(c["missing_required"][:4]) or "None"
                    }
                    for idx, c in enumerate(ranked_candidates)
                ])

                st.dataframe(board_df, use_container_width=True, hide_index=True)

    render_footer()


# =============================================================================
# MODE 3: 🌐 LIVE TECH JOBS
# =============================================================================
elif app_mode == "🌐 Live Tech Jobs":
    st.markdown("""
    <div class="hero-header">
        <div class="header-badge">🌐 Live Job Feeds</div>
        <h1>Live Tech Job Openings & Direct Matching</h1>
        <p>Explore curated open technology roles across AI, Data Engineering, DevOps, and Full-Stack Development.</p>
    </div>
    """, unsafe_allow_html=True)

    col_cat, col_kw = st.columns([1.5, 2.5])
    with col_cat:
        category_pick = st.selectbox(
            "Filter Category",
            ["All Categories", "Artificial Intelligence", "Data & Analytics", "Software Engineering", "Cloud & Infrastructure"]
        )
    with col_kw:
        keyword_search = st.text_input("🔍 Search Openings", placeholder="e.g. PyTorch, Kubernetes, RAG, React")

    live_jobs = fetch_live_job_listings(category_filter=category_pick, keyword_filter=keyword_search)

    if not live_jobs:
        st.markdown("""
        <div style="background: rgba(255,255,255,0.02); border: 2px dashed rgba(148,163,184,0.2);
                    border-radius: 14px; padding: 40px; text-align: center; color: #64748b;">
            <span style="font-size: 2.5rem;">🔍</span>
            <p style="margin-top: 12px; font-size: 0.95rem;">No job listings found matching your filters.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"<div style='color: #94a3b8; font-size: 0.85rem; margin-bottom: 16px;'>Found <strong style='color:#38bdf8;'>{len(live_jobs)}</strong> open positions</div>", unsafe_allow_html=True)
        for job in live_jobs:
            req_tags = "".join([f'<span class="skill-chip matched" title="{s}">• {s}</span>' for s in job.get("required_skills", [])])
            st.markdown(f"""
            <div class="job-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap: wrap; gap: 8px;">
                    <div>
                        <div class="job-card-title">{job['title']}</div>
                        <div class="job-card-category">{job.get('company', 'Tech Partner')} • {job.get('location', 'Remote')} • {job.get('seniority_level', 'Senior')}</div>
                    </div>
                    <span style="background:rgba(16, 185, 129, 0.15); color:#10b981; padding:4px 12px;
                                 border-radius:9999px; font-size:0.75rem; font-weight:700; white-space: nowrap;">🟢 LIVE OPENING</span>
                </div>
                <p style="font-size:0.85rem; color:#cbd5e1; margin:10px 0;">{job['description']}</p>
                <div style="font-size:0.75rem; font-weight:700; color:#38bdf8; margin-bottom:6px; text-transform: uppercase; letter-spacing: 0.04em;">Required Competencies:</div>
                <div style="line-height: 2;">{req_tags}</div>
            </div>
            """, unsafe_allow_html=True)

    render_footer()


# =============================================================================
# MODE 4: 📈 HISTORY & GROWTH
# =============================================================================
elif app_mode == "📈 History & Growth":
    st.markdown("""
    <div class="hero-header">
        <div class="header-badge">📈 Career Growth Analytics</div>
        <h1>Analysis History & Skill Progression Tracker</h1>
        <p>Review previous resume versions, tracked job match scores, and your skill gap learning checklist.</p>
    </div>
    """, unsafe_allow_html=True)

    history_records = get_analysis_history()
    if history_records:
        h1, h2 = st.columns([3, 1])
        with h1:
            st.markdown(f"**Total Resumes Evaluated:** `{len(history_records)}`")
        with h2:
            # Smart clear with confirmation
            if not st.session_state["confirm_clear_history"]:
                if st.button("🗑️ Clear History", use_container_width=True):
                    st.session_state["confirm_clear_history"] = True
                    st.rerun()
            else:
                st.warning("⚠️ Permanently clear all history?")
                cc1, cc2 = st.columns(2)
                with cc1:
                    if st.button("✅ Yes, Clear", type="primary", use_container_width=True):
                        clear_analysis_history()
                        st.session_state["confirm_clear_history"] = False
                        st.rerun()
                with cc2:
                    if st.button("❌ Cancel", use_container_width=True):
                        st.session_state["confirm_clear_history"] = False
                        st.rerun()

        history_df = pd.DataFrame(history_records)
        st.dataframe(history_df, use_container_width=True, hide_index=True)

        # Download history as CSV
        st.download_button(
            "📥 Export History (CSV)",
            data=history_df.to_csv(index=False),
            file_name="resume_analysis_history.csv",
            mime="text/csv",
            use_container_width=False
        )
    else:
        st.markdown("""
        <div style="background: rgba(255,255,255,0.02); border: 2px dashed rgba(148,163,184,0.2);
                    border-radius: 14px; padding: 48px; text-align: center; color: #64748b; margin-top: 8px;">
            <span style="font-size: 3rem;">📈</span>
            <p style="margin-top: 16px; font-size: 0.95rem; color: #94a3b8;">No previous resume analysis events in this session.</p>
            <p style="font-size: 0.85rem; color: #64748b;">Upload a resume in <strong style="color:#38bdf8;">Job Seeker Mode</strong> to start tracking your progression.</p>
        </div>
        """, unsafe_allow_html=True)

    render_footer()


# Footer for Job Seeker Mode (rendered after all content)
if app_mode == "🎯 Job Seeker Mode":
    render_footer()
