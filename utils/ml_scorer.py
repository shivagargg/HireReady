"""
HireReady — ML Scorer
Loads the trained ATS model and scores a resume deterministically.

Usage:
    from utils.ml_scorer import predict_all
    result = predict_all(resume_text, job_description)
"""

import os
import re
import pickle
import math
import textstat

# ─── Paths ────────────────────────────────────────────────────────────────────
_MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ats_model.pkl")

# ─── Module-level model cache ─────────────────────────────────────────────────
_model_cache = None
_feature_cols_cache = None


def _load_model():
    global _model_cache, _feature_cols_cache
    if _model_cache is None:
        if not os.path.exists(_MODEL_PATH):
            raise FileNotFoundError(
                f"Model not found at {_MODEL_PATH}. "
                "Run: python utils/train_model.py"
            )
        with open(_MODEL_PATH, "rb") as f:
            data = pickle.load(f)
        _model_cache = data["model"]
        _feature_cols_cache = data["feature_cols"]
    return _model_cache, _feature_cols_cache


# ─── Education encoder (must match train_model.py) ────────────────────────────
EDUCATION_MAP = {
    "phd": 4, "doctor": 4,
    "m.tech": 3, "mtech": 3, "master": 3, "m.sc": 3, "mba": 3, "m.eng": 3,
    "b.tech": 2, "btech": 2, "bachelor": 2, "b.sc": 2, "b.eng": 2,
}

def _encode_education(text: str) -> int:
    t = text.lower()
    for key, val in EDUCATION_MAP.items():
        if key in t:
            return val
    return 1


CERT_KEYWORDS = [
    "aws certified", "google", "azure", "pmp", "cissp", "ceh",
    "certified", "certification", "certificate", "comptia", "ccna", "ccnp",
    "deep learning specialization", "machine learning"
]

def _has_certification(text: str) -> int:
    t = text.lower()
    return int(any(kw in t for kw in CERT_KEYWORDS))


# Known job roles (must match categories in training data)
JOB_ROLES = ["AI Researcher", "Cybersecurity Analyst", "Data Scientist", "Software Engineer"]

def _detect_job_role(jd_text: str) -> str:
    """Detect the most likely job role from the JD."""
    if not jd_text:
        return "Software Engineer"
    jd_lower = jd_text.lower()
    if any(k in jd_lower for k in ["ai", "machine learning", "nlp", "deep learning", "llm", "pytorch", "tensorflow"]):
        return "AI Researcher"
    if any(k in jd_lower for k in ["data scientist", "data science", "analytics", "sql", "pandas"]):
        return "Data Scientist"
    if any(k in jd_lower for k in ["cybersecurity", "security", "penetration", "ethical hacking", "network security"]):
        return "Cybersecurity Analyst"
    return "Software Engineer"


def _extract_experience_years(text: str) -> float:
    """Extract years of experience from resume text."""
    patterns = [
        r'(\d+\.?\d*)\+?\s*years?\s*(of\s+)?(professional\s+)?experience',
        r'experience\s*[:\-]?\s*(\d+\.?\d*)\+?\s*years?',
        r'(\d{4})\s*[-–]\s*(present|current|now)',   # date range → approx years
    ]
    for pat in patterns[:-1]:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            val = float(m.group(1))
            return min(val, 15.0)  # cap at 15

    # Try counting date ranges  (e.g., 2018 – Present, 2015 – 2021)
    years = re.findall(r'\b(20\d{2}|19\d{2})\b', text)
    if len(years) >= 2:
        years_int = sorted([int(y) for y in years])
        latest = years_int[-1]
        earliest = years_int[0]
        span = min(latest - earliest, 15)
        return float(max(span, 0))

    return 0.0


def _count_projects(text: str) -> int:
    """Count project entries in the resume."""
    patterns = [
        r'\bproject\b',
        r'developed\s+\w+',
        r'built\s+\w+',
        r'created\s+\w+',
        r'implemented\s+\w+',
    ]
    count = 0
    for pat in patterns:
        count += len(re.findall(pat, text, re.IGNORECASE))
    return min(count, 10)  # cap at 10


def _extract_skills_from_text(text: str) -> list:
    """Extract likely skills from resume text using a broad keyword list."""
    KNOWN_SKILLS = [
        # ML / AI
        "python", "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
        "nlp", "machine learning", "deep learning", "transformers", "llm",
        "huggingface", "opencv", "xgboost", "gradient boosting",
        # Data
        "sql", "mysql", "postgresql", "mongodb", "spark", "hadoop",
        "pandas", "numpy", "matplotlib", "tableau", "power bi", "r",
        # Backend / Cloud
        "java", "c++", "c#", "node.js", "nodejs", "react", "angular", "vue",
        "django", "flask", "fastapi", "spring", "rest api", "graphql",
        "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ci/cd",
        "git", "jenkins", "linux", "bash",
        # Cybersecurity
        "ethical hacking", "penetration testing", "cybersecurity", "networking",
        "firewall", "kali linux", "burp suite", "metasploit",
        # Data science specific
        "data analysis", "statistics", "regression", "classification",
        "feature engineering", "a/b testing",
        # Soft skills
        "leadership", "communication", "teamwork", "agile", "scrum",
        "problem solving", "project management",
    ]
    t = text.lower()
    return [skill for skill in KNOWN_SKILLS if skill in t]


def _compute_keyword_match(resume_text: str, jd_text: str) -> float:
    """Percentage of JD keywords found in the resume (0–100)."""
    if not jd_text.strip():
        return 50.0
    jd_words = set(re.findall(r'\b[a-z][a-z+#.]{2,}\b', jd_text.lower()))
    resume_words = set(re.findall(r'\b[a-z][a-z+#.]{2,}\b', resume_text.lower()))
    # Weight technical terms more — look at overlap
    overlap = jd_words & resume_words
    if not jd_words:
        return 50.0
    return round(len(overlap) / len(jd_words) * 100, 2)


def _compute_skill_match(resume_skills: list, jd_text: str) -> float:
    """Fraction of resume skills that appear in JD (0–100)."""
    if not resume_skills:
        return 0.0
    jd_lower = jd_text.lower() if jd_text else ""
    matched = [s for s in resume_skills if s in jd_lower]
    ratio = len(matched) / len(resume_skills)
    return round(ratio * 100, 2)


def _compute_experience_score(years: float) -> float:
    """Sigmoid-like mapping of years to 0–100 score."""
    # 0 yrs → 20, 3 yrs → 65, 5 yrs → 80, 10+ yrs → 100
    score = 20 + 80 * (1 - math.exp(-0.25 * years))
    return round(min(score, 100), 2)


def _compute_education_score(level: int) -> float:
    """Map 1–4 education level to 0–100."""
    return {1: 50.0, 2: 70.0, 3: 85.0, 4: 100.0}.get(level, 50.0)


def _compute_readability_score(text: str) -> float:
    """
    Compute a resume-friendly readability score (0–100).

    Flesch Reading Ease is designed for prose paragraphs; resume bullet points
    and technical terms routinely score < 10 even for well-written resumes.
    We remap using a sigmoid: Flesch 0 → ~55, Flesch 30 → ~70, Flesch 60 → ~85.
    This produces user-friendly numbers (50–95) while still varying meaningfully.
    """
    raw = textstat.flesch_reading_ease(text)
    # Normalise raw into a 0-100 window centred around 60 (standard readable)
    # sigmoid: 1 / (1 + exp(-k*(x - x0))) mapped to [40, 95]
    import math
    k = 0.04   # slope
    x0 = 30    # midpoint (resume text tends to be in 0-60 range)
    sigmoid = 1.0 / (1.0 + math.exp(-k * (raw - x0)))
    score = 40.0 + sigmoid * 55.0   # maps to roughly [40, 95]
    return round(max(0.0, min(100.0, score)), 2)


def extract_features(resume_text: str, job_desc: str) -> dict:
    """
    Extract structured features from raw resume + JD text.
    Returns a dict matching the training feature schema.
    """
    experience_years = _extract_experience_years(resume_text)
    projects_count   = _count_projects(resume_text)
    education_level  = _encode_education(resume_text)
    has_certification = _has_certification(resume_text)
    resume_skills    = _extract_skills_from_text(resume_text)
    skills_count     = len(resume_skills)

    # Salary estimation proxy (median by role)
    role = _detect_job_role(job_desc)
    salary_proxy = {
        "AI Researcher": 95000,
        "Data Scientist": 90000,
        "Software Engineer": 85000,
        "Cybersecurity Analyst": 80000,
    }.get(role, 85000)

    # One-hot job role
    role_features = {f"role_{r.replace(' ', '_')}": int(r == role) for r in JOB_ROLES}
    # Fix column names to match training (spaces → underscores handled in training too)
    role_col_map = {
        f"role_{r.replace(' ', '_')}": f"role_{r}"
        for r in JOB_ROLES
    }

    return {
        "experience_years": experience_years,
        "projects_count": projects_count,
        "education_level": education_level,
        "has_certification": has_certification,
        "skills_count": skills_count,
        "salary_expectation": salary_proxy,
        # job role one-hots
        **{f"role_{r}": int(r == role) for r in JOB_ROLES},
        # extra derived
        "_resume_skills": resume_skills,
        "_detected_role": role,
    }


def predict_all(resume_text: str, job_desc: str = "") -> dict:
    """
    Main entry point: extract features, run ML model, compute all dashboard scores.

    Returns a dict shaped like:
    {
        "total_score": float,
        "category_scores": {
            "skills": float, "experience": float, "keywords": float,
            "education": float, "readability": float
        },
        "semantic": float,   (keyword_match used as proxy if spaCy unavailable)
        "features": dict,    (raw extracted features, for Groq context)
    }
    """
    model, feature_cols = _load_model()

    # Extract features
    feats = extract_features(resume_text, job_desc)

    # Build row matching training feature_cols order
    row = []
    for col in feature_cols:
        row.append(feats.get(col, 0))

    import numpy as np
    X = np.array([row])
    ml_strength_score = float(model.predict(X)[0])
    ml_strength_score = max(0.0, min(100.0, ml_strength_score))

    # Compute individual category scores (deterministic formulas)
    resume_skills    = feats["_resume_skills"]
    skill_match_pct  = _compute_skill_match(resume_skills, job_desc)
    experience_score = _compute_experience_score(feats["experience_years"])
    keyword_match    = _compute_keyword_match(resume_text, job_desc)
    education_score  = _compute_education_score(feats["education_level"])
    readability      = _compute_readability_score(resume_text)

    # The ML model evaluates the STANDALONE quality of the resume (experience, projects, etc).
    # To get a true ATS score, we must penalize it if the resume doesn't match the specific Job Description.
    # We blend the ML Strength (50% weight) with the JD Fit (50% weight)
    jd_fit_score = (skill_match_pct + keyword_match) / 2.0
    final_ats_score = (ml_strength_score * 0.5) + (jd_fit_score * 0.5)
    total_score = round(max(0.0, min(100.0, final_ats_score)), 2)

    # Weighted composite check (should be close to ML prediction)
    # This is informational — ML score is already the ground truth
    category_scores = {
        "skills":     round(skill_match_pct * 0.9 + min(feats["skills_count"] * 2, 10), 2),
        "experience": experience_score,
        "keywords":   keyword_match,
        "education":  education_score,
        "readability": readability,
    }
    # clamp all to 0–100
    category_scores = {k: round(max(0.0, min(100.0, v)), 2) for k, v in category_scores.items()}

    return {
        "total_score": total_score,
        "category_scores": category_scores,
        "semantic": keyword_match,          # semantic proxy
        "keyword_match_pct": keyword_match,
        "formatting_pct": readability,
        "features": {
            k: v for k, v in feats.items()
            if not k.startswith("_")
        },
        "_resume_skills": resume_skills,
        "_detected_role": feats["_detected_role"],
    }
