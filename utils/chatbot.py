import os
from groq import Groq
from dotenv import load_dotenv


# ==============================
# 🔐 Load API key securely
# ==============================
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Create client once (faster)
client = Groq(api_key=GROQ_API_KEY)

MODEL = "llama-3.3-70b-versatile"


# ==============================
# 🤖 Interview Coach
# ==============================
def get_chatbot_response(user_query, resume_text="", job_description=""):

    prompt = f"""
    You are an Expert Interview Coach.

    Use the candidate's resume and job description to give:
    - Personalized advice
    - Role-specific preparation
    - Behavioral + technical guidance
    - Follow-up questions
    - Real-world insights

    Resume:
    {resume_text[:2500]}

    Job Description:
    {job_description[:2500]}

    Task:
    Answer the user based on the above context.
    If they ask for interview questions, generate 5–10 specific and relevant ones.

    User Question:
    {user_query}
    """

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        return completion.choices[0].message.content

    except Exception as e:
        print("Chatbot error:", e)
        return "Sorry, the AI coach is temporarily unavailable. Please try again."