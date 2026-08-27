# 🎯 AI Job Recommendation & Career Intelligence Platform (AI Match Pro 2.0)

An enterprise-grade, privacy-first **AI Job Recommendation & Skill Gap Analysis Platform** built with **Streamlit**, **Sentence-Transformers (SBERT)**, **RapidFuzz**, **Groq LLMs**, **PyMuPDF**, and **ReportLab**.

---

## ✨ Key Features & Enhancements

### 🧠 1. Multi-Factor Hybrid Matching Engine
- **Fuzzy Skill Extraction**: Powered by `rapidfuzz` to detect spelling variations, capitalization, abbreviations (`py` -> `Python`, `k8s` -> `Kubernetes`), and synonyms while prioritizing exact matches.
- **Weighted Skill Importance**: Categorizes skills into **Required** ($1.0\times$), **Preferred** ($0.6\times$), and **Nice-to-Have** ($0.3\times$) tiers.
- **Experience & Seniority Matching**: Automatically detects candidate years of experience and seniority level (`Intern`, `Junior`, `Mid Level`, `Senior`, `Lead`, `Principal`) and computes seniority compatibility against role requirements.
- **Transparent Multi-Factor Scoring**:
  $$\text{Final Score} = w_{\text{sem}} \cdot \text{Semantic} + w_{\text{skill}} \cdot \text{WeightedSkill} + w_{\text{exp}} \cdot \text{Experience} + w_{\text{sen}} \cdot \text{Seniority}$$
- **Optional Cross-Encoder Re-ranking**: Second-stage deep query-document cross-attention re-ranking via `ms-marco-MiniLM-L-6-v2`.

### 📄 2. Advanced Layout-Aware Resume Parser & OCR
- **Multi-Format Support**: Ingests `.pdf`, `.docx`, and standard `.json` ([JSON Resume](https://jsonresume.org) schema / LinkedIn profile exports).
- **Layout-Aware Section Demarcation**: Handles single/multi-column resumes, headers, and bullet points.
- **OCR Image Preprocessing**: Enhances contrast, sharpens, and binarizes scanned image-only PDFs before running PyTesseract.

### 🤖 3. Groq LLM Intelligence Layer (with 100% Offline Fallback)
- **Explainable Match Reasoning**: Generates grounded explanations ("Why this job matches you") based strictly on extracted resume data.
- **Personalized 4-Week Learning Roadmap**: Prioritized weekly curriculum targeting missing high-impact skills.
- **ATS Resume Improvement Assistant**: ATS compatibility score, STAR-method bullet point rewrites, and keyword recommendations.
- **Cover Letter & Recruiter Outreach Generator**: Generates customized cover letters and LinkedIn/Email outreach messages.
- **Interactive Resume Q&A Chat**: Real-time conversational assistant grounded in candidate profile.
- **LLM-as-Reranker**: Optional LLM-driven shortlist ranking.

### 👥 4. Recruiter Batch Mode & Live Job Feeds
- **Recruiter Screening**: Upload a job description + multiple candidate resumes to produce an automated ranking leaderboard and CSV export.
- **Live Tech Jobs Feed**: Browse and match against curated live open roles with keyword search and category filtering.
- **Session History & Growth Tracker**: Tracks past resume analyses and skill milestones.

### 🎨 5. Modern Glassmorphic UI & Visual Reporting
- Sleek dark theme with CSS keyframe micro-animations (fade-in, slide-up, scale-in, animated progress bars).
- Interactive Plotly match comparison bar charts, 4-factor radar charts, and skill gap distribution charts.
- Executive-ready visual PDF report generation via ReportLab.

---

## 🏗️ Project Architecture

```text
Job_Recommendation_System/
├── app.py                      # Main Streamlit UI Application
│
├── components/                 # UI Components & Visualizations
│   ├── __init__.py
│   ├── ui.py                   # Theme, CSS styles, keyframes, badges
│   ├── cards.py                # Top match hero card, job cards, recruiter cards
│   ├── charts.py               # Plotly charts, radar factor breakdowns
│   └── animations.py           # CSS keyframe animation helpers & progress transitions
│
├── services/                   # Business Logic & Core Algorithms
│   ├── __init__.py
│   ├── skill_database.py       # Dynamic SkillDatabase taxonomy & alias mapping
│   ├── skill_extractor.py      # RapidFuzz fuzzy + exact regex skill extraction & weighted gap analysis
│   ├── resume_parser.py        # Layout-aware multi-column section parser & JSON resume parser
│   ├── extractor.py            # File document extractor (PDF, DOCX, JSON) with OCR preprocessing
│   ├── experience_matcher.py   # Seniority level & years-of-experience detection
│   ├── cross_encoder.py        # Optional Cross-Encoder reranker
│   ├── matcher.py              # Multi-factor hybrid matching engine
│   ├── recruiter_service.py    # Recruiter Batch Mode ranking & CSV export
│   ├── live_jobs_service.py    # Live job feed integration
│   └── history_service.py      # Session & persistent history tracker
│
├── llm/                        # Groq LLM Intelligence Layer
│   ├── __init__.py
│   ├── groq_client.py          # Resilient Groq client with API key management & fallback
│   ├── prompts.py              # Structured prompt templates with JSON schemas
│   ├── resume_ai.py            # LLM resume parsing & ATS audit assistant
│   ├── explanations.py         # Match reasoning, learning roadmaps, cover letter & outreach
│   ├── llm_reranker.py         # LLM-as-Reranker for top-N candidates
│   └── chat_assistant.py       # Interactive Resume Q&A Chat assistant
│
├── data/                       # Data Assets
│   ├── job_roles.json          # Job roles with weighted skills (required/preferred) & seniority
│   └── skills_database.json    # Comprehensive extensible skills database (350+ skills & aliases)
│
├── utils/                      # Utility Helpers
│   ├── __init__.py
│   ├── text_processing.py      # Text sanitization, tokenization, OCR image enhancements
│   └── helpers.py              # Formatting, CSV export helpers
│
├── pdf_generator.py            # Executive PDF Report Generator
├── skills_engine.py            # Backward compatibility re-export wrapper
├── parser_engine.py            # Backward compatibility re-export wrapper
├── extractor.py                # Backward compatibility re-export wrapper
├── requirements.txt            # Unified dependencies
├── test_app.py                 # Comprehensive unit & integration test suite
└── test_e2e_resumes.py         # Real PDF/DOCX end-to-end test suite
```

---

## 🚀 Quick Start

### 1. Installation
Clone the repository and install dependencies:

```bash
git clone https://github.com/your-username/Job_Recommendation_System.git
cd Job_Recommendation_System
pip install -r requirements.txt
```

### 2. (Optional) Groq API Configuration
To unlock LLM-powered features (explainable reasoning, ATS audits, cover letters, Q&A chat), set your Groq API key:

Create a `.env` file in the root folder:
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
```
*(Or enter it directly in the Streamlit sidebar at runtime. If omitted, the app operates 100% offline using local deterministic algorithms).*

### 3. Run the Application
Launch the Streamlit web application:

```bash
streamlit run app.py
```

---

## 🧪 Running Tests

Run the full automated test suite:

```bash
python -m unittest test_app.py test_e2e_resumes.py
```

---

## ⚖️ Scoring Architecture

$$\text{Final Score} = w_{\text{sem}} \cdot S_{\text{semantic}} + w_{\text{skill}} \cdot S_{\text{skill}} + w_{\text{exp}} \cdot S_{\text{exp}} + w_{\text{sen}} \cdot S_{\text{seniority}}$$

| Dimension | Description | Default Weight |
|---|---|---|
| **Semantic Similarity** | SBERT contextual embedding cosine similarity | 45% |
| **Weighted Skills** | Required ($1.0\times$) + Preferred ($0.6\times$) + Nice-to-Have ($0.3\times$) | 35% |
| **Experience Match** | Estimated years of experience vs. job requirement | 10% |
| **Seniority Match** | Candidate seniority level alignment vs. role tier | 10% |

All weights are configurable in real-time via sidebar sliders.

---

## 🔒 Privacy & Local Processing
All document extraction, OCR image processing, neural sentence embeddings, and skill gap matrix calculations execute **100% locally on your machine**. No resume text is transmitted externally unless you explicitly configure Groq LLM features.
