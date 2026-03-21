import json
import io
import re
import os
import spacy
import nltk
import textstat
from groq import Groq
from pypdf import PdfReader
from nltk.stem import WordNetLemmatizer
from dotenv import load_dotenv
from utils.constants import INDUSTRY_KEYWORDS


# ==============================
# 🔐 Load environment variables
# ==============================
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)


# ==============================
# 🚀 Load NLP resources once
# ==============================
def load_resources():
    nltk.download('wordnet', quiet=True)
    try:
        return spacy.load("en_core_web_md")
    except:
        return None


nlp = load_resources()
lemmatizer = WordNetLemmatizer()


# ==============================
# 🤖 ML Scorer (at module level)
# ==============================
try:
    from utils.ml_scorer import predict_all as _ml_predict_all
    _ML_AVAILABLE = True
except Exception as _ml_err:
    print(f"[WARN] ML scorer not available: {_ml_err}. Run: python utils/train_model.py")
    _ML_AVAILABLE = False


# ==============================
# 🎯 ATS Engine (legacy — kept for readability score utility)
# ==============================
class ResumeATS:

    @staticmethod
    def get_readability_score(text):
        return max(0, min(100, textstat.flesch_reading_ease(text)))

    @staticmethod
    def get_semantic_similarity(resume_text, jd_text):
        if not nlp:
            return 50.0

        clean_resume = re.sub(r'[^a-zA-Z\s]', '', resume_text.lower())
        clean_jd = re.sub(r'[^a-zA-Z\s]', '', jd_text.lower())

        doc1 = nlp(" ".join([lemmatizer.lemmatize(w) for w in clean_resume.split()]))
        doc2 = nlp(" ".join([lemmatizer.lemmatize(w) for w in clean_jd.split()]))

        return round(doc1.similarity(doc2) * 100, 2)


# ==============================
# 📄 Resume PDF extraction
# ==============================
def extract_text_from_pdf(pdf_bytes):
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        return "".join([p.extract_text() for p in reader.pages if p.extract_text()]).strip()
    except Exception as e:
        print("PDF extraction error:", e)
        return ""


# ==============================
# 🤖 ATS Analysis (ML-Powered)
# ==============================
def get_ats_analysis(resume_text, job_description):
    """
    Returns ATS analysis with ALL numerical scores from the ML model.
    Groq is only called for: keyword lists (present/missing) + suggestions.
    """

    # ── Step 1: ML scores (deterministic, model-backed) ──────────────────────
    if _ML_AVAILABLE:
        ml_result = _ml_predict_all(resume_text, job_description)
        total_score    = ml_result["total_score"]
        category_scores = ml_result["category_scores"]
        sem_score      = ml_result["semantic"]
        resume_skills  = ml_result.get("_resume_skills", [])
        detected_role  = ml_result.get("_detected_role", "")
        features       = ml_result.get("features", {})
    else:
        # Graceful fallback to readability + semantic only
        sem_score = ResumeATS.get_semantic_similarity(resume_text, job_description)
        readability = ResumeATS.get_readability_score(resume_text)
        total_score = sem_score
        category_scores = {
            "skills": sem_score, "experience": 50.0, "keywords": sem_score,
            "education": 70.0, "readability": readability
        }
        resume_skills  = []
        detected_role  = ""
        features = {}

    # ── Step 2: Groq — ONLY for textual outputs ───────────────────────────────
    # Build a lean prompt that provides ML context so Groq is deterministic
    features_summary = json.dumps({
        "experience_years": features.get("experience_years", "?"),
        "projects_count": features.get("projects_count", "?"),
        "has_certification": features.get("has_certification", 0),
        "education_level": features.get("education_level", "?"),
        "skills_found": resume_skills[:20],
    }, indent=2)

    prompt = f"""
You are an ATS assistant. The numeric scores have already been calculated by an ML model.
Your ONLY job is to identify keyword gaps and give improvement suggestions based on the resume vs job description.

ML Score: {total_score}/100
Detected Role: {detected_role}
Resume Features:
{features_summary}

Return ONLY valid JSON in this exact format (no markdown, no explanation):
{{
    "missing_keywords": {{
        "technical": [],
        "tools": [],
        "soft_skills": []
    }},
    "present_keywords": {{
        "technical": [],
        "tools": [],
        "soft_skills": []
    }},
    "suggestions": [
        {{
            "title": "short title",
            "summary": "1-2 sentence actionable advice",
            "priority": "high|medium|quick|strength"
        }}
    ]
}}

RESUME (first 3000 chars):
{resume_text[:3000]}

JOB DESCRIPTION (first 2000 chars):
{job_description[:2000]}
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,  # low temperature = more consistent output
        )
        groq_result = json.loads(completion.choices[0].message.content)
    except Exception as e:
        print(f"[WARN] Groq keyword analysis failed: {e}")
        groq_result = {
            "missing_keywords": {"technical": [], "tools": [], "soft_skills": []},
            "present_keywords": {"technical": resume_skills[:10], "tools": [], "soft_skills": []},
            "suggestions": []
        }

    # ── Step 3: Merge ML scores + Groq text ──────────────────────────────────
    analysis = {
        "total_score": total_score,
        "category_scores": category_scores,
        "missing_keywords": groq_result.get("missing_keywords", {}),
        "present_keywords": groq_result.get("present_keywords", {}),
        "suggestions": groq_result.get("suggestions", []),
    }

    return analysis, sem_score


# ==============================
# ✨ Resume Tailoring
# ==============================
def get_tailored_resume(resume_text, job_description):

    prompt = f"""
    Rewrite this resume professionally using STAR method.
    Focus on achievements, metrics, and keywords.
    Return ONLY the improved resume text.

    RESUME: {resume_text}
    JD: {job_description}
    """

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return completion.choices[0].message.content


# ==============================
# 🗂️ Resume JSON Parsing (Tailored)
# ==============================
def parse_resume_to_json(resume_text, job_desc=""):
    tailoring_instruction = ""
    if job_desc and job_desc.strip():
        tailoring_instruction = f"""
    CRITICAL INSTRUCTION: A Job Description has been provided below. You MUST heavily tailor the extracted summaries, 
    skills, and bullet points to emphasize keywords, technologies, and achievements that align directly with the Job Description. 
    Rewrite the experience descriptions using the STAR method to best position the candidate for this specific role.

    JOB DESCRIPTION:
    {job_desc}
    """

    prompt = f"""
    Extract the following structured information from the provided resume text.
    {tailoring_instruction}
    Return ONLY valid JSON. If a piece of information is missing, use an empty string or empty array.

    Required JSON format:
    {{
      "personal": {{
        "name": "",
        "title": "",
        "email": "",
        "phone": "",
        "location": "",
        "linkedin": "",
        "summary": ""
      }},
      "skills": [],
      "experience": [
        {{
          "title": "",
          "company": "",
          "start": "",
          "end": "",
          "desc": ""
        }}
      ],
      "projects": [
        {{
          "name": "",
          "tech": "",
          "desc": ""
        }}
      ],
      "education": [
        {{
          "degree": "",
          "institution": "",
          "year": ""
        }}
      ]
    }}

    RESUME TEXT: 
    {resume_text}
    """

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    return json.loads(completion.choices[0].message.content)
