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
# 🎯 ATS Engine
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
# 🤖 ATS Analysis
# ==============================
def get_ats_analysis(resume_text, job_description):

    sem_score = ResumeATS.get_semantic_similarity(resume_text, job_description)
    readability = ResumeATS.get_readability_score(resume_text)

    prompt = f"""
    You are a Weighted ATS. Give JSON scores based on:
    - Skills (40%), Experience (30%), Keywords (15%), Education (10%), Readability (5%).
    Current Readability: {readability}. Semantic Base: {sem_score}%.
    Industry Keywords: {json.dumps(INDUSTRY_KEYWORDS)}

    JSON format (valid JSON only):
    {{
        "total_score": 0,
        "category_scores": {{
            "skills": 0,
            "experience": 0,
            "keywords": 0,
            "education": 0,
            "readability": {readability}
        }},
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
        "suggestions": []
    }}

    RESUME: {resume_text}
    JD: {job_description}
    """

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )

    return json.loads(completion.choices[0].message.content), sem_score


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
