# HireReady AI

HireReady is a comprehensive, AI-powered career assistant designed to help candidates optimize their resumes, pass Application Tracking Systems (ATS), and prepare for interviews.

## Features

1. **Dashboard (ATS Scoring)**:
   Upload your resume (PDF or DOCX) alongside a target Job Description (JD). HireReady extracts the text, computes advanced ML-driven metrics, and provides a deterministic overall ATS match score.
2. **Resume Builder**:
   Automatically tailors and formats your resume to better match your target role based on AI suggestions.
3. **Interview Coach**:
   An AI-powered mock interviewer that contextualizes questions based on your specific resume experience and the target job description.

## Tech Stack
* **Frontend:** HTML5, CSS3, Vanilla JavaScript (No heavy frameworks for maximum performance).
* **Backend:** Python, Flask, Flask-CORS.
* **AI & Machine Learning:**
  * **Scikit-Learn & Pandas:** Powers the core ATS scoring via a trained `GradientBoostingRegressor`.
  * **SpaCy & NLTK, Textstat:** Semantic similarity, keyword extraction, and readability index calculations.
  * **Groq SDK (Llama 3):** Handles natural language generation for tailored resume rewriting, missing skill tagging, and AI insights/recommendations.

---

## Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.9+ installed. It is recommended to use a virtual environment.

```bash
# Create and activate virtual environment (Windows)
python -m venv venv
.\venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install flask flask-cors groq pypdf python-dotenv
pip install spacy nltk textstat scikit-learn scipy pandas numpy
```

Next, download the required SpaCy English model:
```bash
python -m spacy download en_core_web_md
```

### 3. Environment Variables
Create a `.env` file in the root directory and add your Groq API key:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the Application
Start the Flask backend server:
```bash
python server.py
```
Open your browser and navigate to `http://127.0.0.1:5000` to start using HireReady.

---

## Model Training (Optional)
The core ATS score is driven by an ML model (`utils/ats_model.pkl`). If you wish to retrain the model with new data:
1. Ensure your dataset is located at `datasets/AI_Resume_Screening.csv`
2. Run the training script:
   ```bash
   python utils/train_model.py
   ```
This will output a new model file automatically loaded by the application.
