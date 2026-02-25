import streamlit as st
st.set_page_config(page_title="Agentic ATS Simulator", layout="wide")
from db.connection import SessionLocal
from db.queries    import save_resume, delete_resume
from utils.agents  import get_ats_analysis, get_tailored_resume, extract_text_from_pdf
from utils.chatbot import get_chatbot_response

def main():
    # st.set_page_config(page_title="Agentic ATS Simulator", layout="wide")
    st.title("🎯 Smart Agentic ATS Resume Architect")

    with st.sidebar:
        st.header("📂 Data Center")
        resume_file = st.file_uploader("Upload Resume", type=["pdf", "txt"])
        job_desc = st.text_area("Target Job Description", height=250)
        
    tab1, tab2 = st.tabs(["📊 ATS Analysis", "💬 Interview Coach"])

    resume_text = ""
    if resume_file:
        file_bytes = resume_file.read()
        resume_text = extract_text_from_pdf(file_bytes) if resume_file.name.endswith('.pdf') else file_bytes.decode()

    # --- TAB 1: ATS Engine ---
    with tab1:
        if st.button("🔥 Run Simulation"):
            if not resume_text or not job_desc:
                st.error("Missing Data!")
            else:
                with st.spinner("Processing..."):
                    analysis, sem_score = get_ats_analysis(resume_text, job_desc)
                    tailored_text = get_tailored_resume(resume_text, job_desc)

                # Dashboard
                c1, c2 = st.columns([1, 2])
                with c1:
                    st.metric("Total ATS Score", f"{analysis['total_score']}%")
                    st.write(f"**Semantic Similarity:** {sem_score}%")
                with c2:
                    cats = analysis.get('category_scores', {})
                    cols = st.columns(5)
                    cols[0].metric("Skills", f"{cats.get('skills', 0)}%")
                    cols[1].metric("Exp", f"{cats.get('experience', 0)}%")
                    cols[2].metric("Keywords", f"{cats.get('keywords', 0)}%")
                    cols[3].metric("Edu", f"{cats.get('education', 0)}%")
                    cols[4].metric("Read", f"{cats.get('readability', 0)}%")

                # Skill Gap
                st.subheader("🔍 Skill Gap Analysis")
                m_data = analysis.get('missing_keywords', {})
                st.write("### 💻 Technical/Tools")
                st.write(" • ".join(m_data.get('technical', []) + m_data.get('tools', [])) or "✅ No gaps")
                st.write("### 🤝 Soft Skills")
                st.write(", ".join(m_data.get('soft_skills', [])) or "✅ No gaps")

                # Tailored Resume
                st.subheader("📄 AI-Optimized Resume")
                st.text_area("Tailored Output", tailored_text, height=300)
                st.download_button("📥 Download", tailored_text, "Tailored.txt")
                
                with SessionLocal() as db:
                    save_resume(db, user_id=1, content=tailored_text.encode(), filename=f"Tailored_{resume_file.name}")

    # --- TAB 2: Chatbot Coach ---
    with tab2:
        st.subheader("🤖 Interview & Career Coach")
        if not resume_text:
            st.warning("Upload a resume first.")
        else:
            chat_query = st.text_input("Ask: 'Give me 10 questions for my HR round'")
            if st.button("Ask Coach"):
                with st.spinner("Talking to AI Coach..."):
                    st.markdown(get_chatbot_response(chat_query, resume_text, job_desc))

    # --- HISTORY ---
    st.markdown("---")
    st.header("📜 History")
    with SessionLocal() as db:
        items = delete_resume(db, list_only=True)
        for itm in (items or []):
            hc = st.columns([6, 2, 1])
            hc[0].write(f"📁 {itm.filename}")
            hc[1].write(itm.created_at.strftime("%Y-%m-%d"))
            if hc[2].button("🗑️", key=f"del_{itm.id}"):
                delete_resume(db, itm.id)
                st.rerun()

if __name__ == "__main__":
    main()