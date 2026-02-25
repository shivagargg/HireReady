import streamlit as st
import json
import io
import re
import spacy
import nltk
import textstat
from groq import Groq
from pypdf import PdfReader
from nltk.stem import WordNetLemmatizer
from utils.constants import INDUSTRY_KEYWORDS

@st.cache_resource
def load_resources():
    nltk.download('wordnet', quiet=True)
    try: return spacy.load("en_core_web_md")
    except: return None

nlp = load_resources()
lemmatizer = WordNetLemmatizer()
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

class ResumeATS:
    @staticmethod
    def get_readability_score(text):
        return max(0, min(100, textstat.flesch_reading_ease(text)))

    @staticmethod
    def get_semantic_similarity(resume_text, jd_text):
        if not nlp: return 50.0
        doc1 = nlp(" ".join([lemmatizer.lemmatize(w) for w in re.sub(r'[^a-zA-Z\s]', '', resume_text.lower()).split()]))
        doc2 = nlp(" ".join([lemmatizer.lemmatize(w) for w in re.sub(r'[^a-zA-Z\s]', '', jd_text.lower()).split()]))
        return round(doc1.similarity(doc2) * 100, 2)

def extract_text_from_pdf(pdf_bytes):
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        return "".join([p.extract_text() for p in reader.pages if p.extract_text()]).strip()
    except: return "Extraction Error"

def get_ats_analysis(resume_text, job_description):
    sem_score = ResumeATS.get_semantic_similarity(resume_text, job_description)
    readability = ResumeATS.get_readability_score(resume_text)

    prompt = f"""
    You are a Weighted ATS. Give JSON scores based on:
    - Skills (40%), Experience (30%), Keywords (15%), Education (10%), Readability (5%).
    Current Readability: {readability}. Semantic Base: {sem_score}%.
    Industry Keywords: {json.dumps(INDUSTRY_KEYWORDS)}
    
    JSON format:
    {{
        "total_score": 0,
        "category_scores": {{"skills":0, "experience":0, "keywords":0, "education":0, "readability":{readability}}},
        "missing_keywords": {{"technical":[], "tools":[], "soft_skills":[]}},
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

def get_tailored_resume(resume_text, job_description):
    prompt = f"Rewrite this resume professionals using STAR method for this JD. Return ONLY text.\nRESUME: {resume_text}\nJD: {job_description}"
    completion = client.chat.completions.create(model="llama-3.1-8b-instant", messages=[{"role": "user", "content": prompt}])
    return completion.choices[0].message.content