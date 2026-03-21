# HireReady: How It Works & Scoring Metrics

HireReady utilizes a hybrid architecture that combines a **Deterministic Machine Learning Pipeline** for numerical scoring and a **Generative LLM (Groq)** for natural language insights. This ensures that scores are deeply accurate and never randomly hallucinate, while suggestions remain highly contextualized.

---

## 1. System Architecture Flow

1. **Document Upload**: You upload a Resume (PDF) and paste a Job Description (JD).
2. **Text Extraction**: The PDF is parsed using `pypdf` into raw text.
3. **Feature Engineering**: Python (via `re`, `spaCy`, and custom logic) extracts numerical features such as years of experience, number of projects, education level, and boolean tags (e.g., has certifications).
4. **ML Prediction (The Core Score)**: The features are fed into a pre-trained `GradientBoostingRegressor` (loaded from `utils/ats_model.pkl`), outputting the overarching ATS Score (0–100).
5. **Deterministic Sub-Metrics**: Five distinct category scores are strictly calculated using predefined mathematical formulas.
6. **LLM Insights generation**: The extracted numeric features and skill lists are passed to Groq as strict context. Groq is restricted to returning a JSON payload of exactly which skills are missing and generating 3-4 actionable text suggestions.
7. **Frontend Render**: The backend joins the deterministic ML numbers with Groq's textual insights, updating the UI metrics, radar chart, and advice cards.

---

## 2. How the Metrics Are Calculated

The dashboard presents you with multiple percentages. Here is the mathematical breakdown of how each metric is derived.

### A. Overall ATS Score
Instead of asking an LLM to "grade" the resume (which fluctuates randomly), we use an ML Regressor trained on 1,000+ real-world rows of data spanning candidate profiles and recruiter hiring decisions. 
* **Input Features**: `experience_years`, `projects_count`, `education_level`, `has_certification`, `skills_count`, `salary_expectation`, and `job_role`.
* **Output**: A highly accurate score from 0-100 that mimics real recruiter evaluations.

### B. Category breakdown (The 5 Pillars)
Below the ring, there are 5 horizontal progress bars. 

#### 1. Skills Match
**Formula:** `(Count of Resume Skills that appear in JD / Total Resume Skills) * 100`  
**Logic:** Looks at your list of extracted technical skills and tools. It checks what percentage of your core skills are actually relevant and explicitly mentioned in the target JD. Weighted with base knowledge points.

#### 2. Experience Relevance
**Formula:** A Sigmoid Curve over `Years of Experience`  
* `Score = 20 + 80 * (1 - e^(-0.25 * years))`
**Logic:** Experience has diminishing returns for the ATS. 0 years mapped to ~20%, 3 years ≈ 65%, 5 years ≈ 80%, and anything 10+ asymptotes to ~100%.

#### 3. Keyword Density (Also semantic match)
**Formula:** `(Resume Keywords ∩ JD Keywords) / Total JD Keywords * 100`  
**Logic:** A direct overlap ratio of domain-specific jargon. It filters out common english words and checks how much of the specific vocabulary asked for in the Job Description exists anywhere in your resume text.

#### 4. Education
**Logic:** A clean categorical mapping:
* PhD / Doctorate = 100%
* Master's Degree (M.Tech, MS, MBA) = 85.0%
* Bachelor's Degree (B.Tech, B.Sc) = 70.0%
* Other / None specified = 50.0%

#### 5. Readability (Formatting)
**Logic:** Derived from the **Flesch Reading Ease** index.
Because standard Flesch tests are designed for prose paragraphs, applying them directly to resume bullet points normally results in near-zero scores. To fix this, HireReady passes the raw Flesch score through an adjusted Sigmoid curve so that a standard resume maps safely into a `50% - 95%` range, correctly rewarding clear sentence structure without strictly penalizing concise bullets.

---

## 3. Skill Gap Analysis & AI Insights
* **The Gap Analysis** does not hallucinate. It is an exact Set-Difference operation. `Skills Requested in JD` subtract `Skills Found in Resume`. The missing ones are flagged <span style="color:red">red</span>, the present ones are flagged <span style="color:green">green</span>.
* **The AI Recommendations** are powered by Groq (Llama 3). Because Groq is fed the *already-calculated ML scores* and *already-established skill gaps*, it doesn't need to do any heavy logic. It only focuses on writing excellent, human-readable advice (e.g., "Highlight your Python skills because the JD heavily emphasizes it.").
