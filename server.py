from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os

# 🔥 Import AI logic
from utils.agents import get_ats_analysis, get_tailored_resume, extract_text_from_pdf
from utils.chatbot import get_chatbot_response


# ==============================
# 📁 Paths
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "hireready", "public")


# ==============================
# 🚀 Flask App
# ==============================
app = Flask(__name__, static_folder=FRONTEND_DIR, template_folder=FRONTEND_DIR)
CORS(app)  # Enables future frontend / mobile / deployment


# ==============================
# 🌐 Serve Frontend
# ==============================
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


# Serve static files but avoid API conflicts
@app.route("/<path:path>")
def static_files(path):
    if path.startswith("api"):
        return jsonify({"error": "Invalid path"}), 404
    return send_from_directory(FRONTEND_DIR, path)


# ==============================
# 🎯 ATS Analysis API
# ==============================
@app.route("/api/ats", methods=["POST"])
def ats():
    try:
        resume = request.files.get("resume")
        job_desc = request.form.get("job_desc")

        if not resume or not job_desc:
            return jsonify({"error": "Missing resume or job description"}), 400

        # Extract resume text
        if resume.filename.endswith(".pdf"):
            resume_text = extract_text_from_pdf(resume.read())
        else:
            resume_text = resume.read().decode(errors="ignore")

        # AI analysis
        analysis, sem_score = get_ats_analysis(resume_text, job_desc)
        tailored = get_tailored_resume(resume_text, job_desc)

        return jsonify({
            "analysis": analysis,
            "semantic": sem_score,
            "tailored": tailored,
            "resume_text": resume_text
        })

    except Exception as e:
        print("ATS ERROR:", str(e))
        return jsonify({"error": "ATS processing failed"}), 500


# ==============================
# 🤖 Interview Coach Chatbot API
# ==============================
@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.json

        query = data.get("query")
        resume = data.get("resume")
        job = data.get("job")

        if not query:
            return jsonify({"error": "Missing query"}), 400

        response = get_chatbot_response(query, resume, job)

        return jsonify({"response": response})

    except Exception as e:
        print("CHAT ERROR:", str(e))
        return jsonify({"error": "Chatbot failed"}), 500


# ==============================
# 🚀 Run Server
# ==============================
if __name__ == "__main__":
    print("[HireReady] Flask running at http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
