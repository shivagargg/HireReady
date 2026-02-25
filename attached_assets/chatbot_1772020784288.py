import streamlit as st
from groq import Groq

def get_chatbot_response(user_query, resume_text, job_description):
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
    
    # Updated to latest supported 70B model
    MODEL = "llama-3.3-70b-versatile" 
    
    prompt = f"""
    You are an Expert Interview Coach. 
    Context: Resume: {resume_text[:2500]} | JD: {job_description[:2500]}
    
    Task: Answer the user's career/interview query based on their resume and the JD.
    If they ask for questions (HR/Tech), give 5-10 specific questions derived from their projects and JD requirements.
    
    User: {user_query}
    """
    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Model Error: {str(e)}. Try asking again in a moment."