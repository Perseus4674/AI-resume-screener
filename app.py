import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

from utils.text_extraction import extract_text_from_pdf, extract_text_from_docx
from utils.preprocessing import clean_text
from utils.similarity import calculate_cosine_similarity
from utils.skills import extract_skills
from utils.ai_feedback import get_ai_feedback
from utils.database import init_db, insert_result
from utils.pdf_report import generate_pdf_report

st.set_page_config(
    page_title="TalentScout AI — Intelligent Recruiting",
    page_icon="🚀",
    layout="wide"
)

init_db()

st.markdown("""
    <style>
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #0e1117; 
        color: #ffffff;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #0d1117 100%);
        border-right: 1px solid #38bdf8;
    }

    div.stButton > button {
        background: linear-gradient(90deg, #00C9FF 0%, #92FE9D 100%);
        color: #000;
        font-weight: 700;
        border: none;
        padding: 0.6rem 1.2rem;
        border-radius: 8px;
        transition: transform 0.2s ease-in-out;
    }
    div.stButton > button:hover {
        transform: scale(1.03);
        box-shadow: 0 0 15px rgba(0, 201, 255, 0.6);
    }

    .stCard {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 20px;
        backdrop-filter: blur(10px);
    }

    h1, h2, h3 {
        background: -webkit-linear-gradient(45deg, #00C9FF, #92FE9D);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    </style>
""", unsafe_allow_html=True)

if "results_df" not in st.session_state:
    st.session_state.results_df = None
if "processed" not in st.session_state:
    st.session_state.processed = False

with st.sidebar:
    st.title("🚀 TalentScout AI")
    st.markdown("Your intelligent hiring assistant.")
    st.markdown("---")

    st.subheader("1️⃣ Job Criteria")
    jd_text = st.text_area(
        "Paste Job Description",
        height=200,
        placeholder="Paste the JD here (e.g., 'Looking for a Python Engineer with AWS experience...')"
    )

    st.subheader("2️⃣ Candidate Pool")
    uploaded_files = st.file_uploader(
        "Upload Resumes",
        type=["pdf", "docx"],
        accept_multiple_files=True
    )

    st.markdown("---")
    analyze_btn = st.button("✨ Analyze Candidates")

    skills_list = [
        "python", "sql", "machine learning", "flask", "django", "aws",
        "data analysis", "communication", "leadership", "tensorflow"
    ]

st.title("🧠 TalentScout Dashboard")
st.markdown("Welcome back. Let's find your next rockstar employee.")

if analyze_btn and uploaded_files and jd_text:
    results = []

    with st.status("🤖 AI is reviewing applications...", expanded=True) as status:
        total_files = len(uploaded_files)

        for i, file in enumerate(uploaded_files):
            status.update(label=f"Reading {file.name} ({i + 1}/{total_files})...")

            if file.name.endswith(".pdf"):
                resume_text = extract_text_from_pdf(file)
            else:
                resume_text = extract_text_from_docx(file)

            cleaned_resume = clean_text(resume_text)
            cleaned_jd = clean_text(jd_text)

            score = calculate_cosine_similarity(cleaned_resume, cleaned_jd)
            found, missing = extract_skills(cleaned_resume, skills_list)

            insert_result(file.name, score, ", ".join(found), ", ".join(missing))

            results.append({
                "Name": file.name,
                "Score": score,
                "Skills Found List": found,
                "Skills Missing List": missing,
                "Skills Found": ", ".join(found),
                "Skills Missing": ", ".join(missing)
            })
            time.sleep(0.3)

        status.update(label="✅ Analysis Complete!", state="complete", expanded=False)

    st.session_state.results_df = pd.DataFrame(results)
    st.session_state.processed = True

if st.session_state.processed and st.session_state.results_df is not None:
    df = st.session_state.results_df

    tab1, tab2, tab3 = st.tabs(["🏆 Leaderboard", "🔍 Deep Dive", "🤖 AI Consultant"])

    with tab1:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("📈 Fit Comparison")
            fig = px.bar(
                df,
                x="Name",
                y="Score",
                text=df["Score"].apply(lambda x: f"{x:.1f}%"),
                color="Score",
                color_continuous_scale="cyan"
            )
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                yaxis=dict(range=[0, 100], showgrid=False),
                xaxis=dict(showgrid=False)
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("📋 Ranked List")
            st.dataframe(
                df[["Name", "Score"]].sort_values(by="Score", ascending=False),
                hide_index=True,
                use_container_width=True
            )

    with tab2:
        st.subheader("🔎 Individual Breakdown")
        col_select, col_chart = st.columns([1, 2])

        with col_select:
            selected_resume = st.selectbox("Select Candidate:", df["Name"])
            candidate_data = df[df["Name"] == selected_resume].iloc[0]

            st.markdown("---")
            st.markdown(f"**Match Score:** `{candidate_data['Score']:.1f}%`")
            st.markdown("### ✅ Skills Found")
            found_html = " ".join([
                                      f"<span style='background:#0f3; color:black; padding:4px 8px; border-radius:15px; font-size:0.8em; margin:2px;'>{s}</span>"
                                      for s in candidate_data["Skills Found List"]])
            st.markdown(found_html if found_html else "None", unsafe_allow_html=True)

            st.markdown("### ❌ Skills Missing")
            missing_html = " ".join([
                                        f"<span style='background:#ff4b4b; color:white; padding:4px 8px; border-radius:15px; font-size:0.8em; margin:2px;'>{s}</span>"
                                        for s in candidate_data["Skills Missing List"]])
            st.markdown(missing_html if missing_html else "None", unsafe_allow_html=True)

        with col_chart:
            fig2 = go.Figure(data=[go.Pie(
                labels=["Matches", "Missing"],
                values=[len(candidate_data["Skills Found List"]), len(candidate_data["Skills Missing List"])],
                marker=dict(colors=["#00CC96", "#EF553B"]),
                hole=0.5
            )])
            fig2.update_layout(
                title=f"Skill Gap Analysis: {selected_resume}",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white")
            )
            st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        st.subheader("💡 Smart Recommendations")

        col_ai, col_export = st.columns([3, 1])

        with col_ai:
            if st.button("🧠 Ask AI for Hiring Advice"):
                with st.spinner("Consulting the AI..."):
                    all_skills_found = " ".join([r["Skills Found"] for r in results])
                    feedback = get_ai_feedback(all_skills_found, jd_text)

                st.markdown(f"""
                <div style="background: rgba(0, 201, 255, 0.1); border-left: 5px solid #00C9FF; padding: 20px; border-radius: 5px;">
                    <h4>🤖 AI Assistant Says:</h4>
                    <p>{feedback}</p>
                </div>
                """, unsafe_allow_html=True)

        with col_export:
            st.write("Need to share this?")
            if st.button("📄 Download PDF Report"):
                path = generate_pdf_report(results)
                with open(path, "rb") as f:
                    st.download_button("📥 Download", f, file_name="TalentScout_Report.pdf")

elif not uploaded_files:
    st.info("👈 Please upload resumes in the sidebar to get started.")