import streamlit as st
import pandas as pd
from utils.text_extraction import extract_text_from_pdf, extract_text_from_docx
from utils.preprocessing import clean_text
from utils.similarity import calculate_cosine_similarity
from utils.skills import extract_skills
from utils.ai_feedback import get_ai_feedback
from utils.database import init_db, insert_result
from utils.pdf_report import generate_pdf_report
import plotly.express as px
import plotly.graph_objects as go

# Initialize database
init_db()

# Page Setup
st.set_page_config(page_title="AI Resume Screener", page_icon="🧠", layout="wide")
st.title("🧠 AI Resume Screener (Recruiter Dashboard)")
st.write("Upload multiple resumes and analyze their fit with a job description using AI & NLP.")

# Upload and Input
uploaded_files = st.file_uploader(
    "Upload multiple resumes (PDF/DOCX)",
    type=["pdf", "docx"],
    accept_multiple_files=True
)
jd_text = st.text_area("Paste the Job Description")

skills_list = [
    "python", "sql", "machine learning", "flask", "django", "aws",
    "data analysis", "communication", "leadership", "tensorflow"
]

results = []

if uploaded_files and jd_text:
    st.subheader("📊 Resume Analysis Results")

    for file in uploaded_files:
        # Extract text
        if file.name.endswith(".pdf"):
            resume_text = extract_text_from_pdf(file)
        else:
            resume_text = extract_text_from_docx(file)

        # Preprocess
        cleaned_resume = clean_text(resume_text)
        cleaned_jd = clean_text(jd_text)

        # Score calculation
        score = calculate_cosine_similarity(cleaned_resume, cleaned_jd)
        found, missing = extract_skills(cleaned_resume, skills_list)

        # Save to DB
        insert_result(file.name, score, ", ".join(found), ", ".join(missing))

        # Store for visualization
        results.append({
            "Name": file.name,
            "Score": score,
            "Skills Found": ", ".join(found),
            "Skills Missing": ", ".join(missing)
        })

    # Convert to DataFrame
    df = pd.DataFrame(results)
    st.dataframe(df)

    # ==============================
    # 📈 Resume Fit Comparison Chart
    # ==============================
    st.subheader("📈 Resume Comparison Chart (0–100%)")

    # Highlight top resume in green
    colors = ["#1E90FF" if s < df["Score"].max() else "#00CC96" for s in df["Score"]]

    fig = px.bar(
        df,
        x="Name",
        y="Score",
        text=df["Score"].apply(lambda x: f"{x:.1f}%"),
        title="Resume Comparison Chart",
    )

    fig.update_traces(
        marker_color=colors,
        textposition="outside",
        textfont=dict(size=14, color="white"),
        hovertemplate="<b>%{x}</b><br>Job Fit: %{y:.1f}%<extra></extra>"
    )

    fig.update_layout(
        yaxis=dict(range=[0, 100], title="Job Fit Score (%)"),
        xaxis_title="Resume File",
        title_font=dict(size=22, color="#00BFFF"),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", size=14),
        bargap=0.3,
        height=500,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    # ==============================
    # 🥧 Skills Distribution Chart
    # ==============================
    st.subheader("🥧 Skills Analysis")

    selected_resume = st.selectbox("Select a resume to view skill distribution:", df["Name"])

    # Get the selected resume’s skills
    selected_data = df[df["Name"] == selected_resume].iloc[0]
    skills_found = selected_data["Skills Found"].split(", ") if selected_data["Skills Found"] else []
    skills_missing = selected_data["Skills Missing"].split(", ") if selected_data["Skills Missing"] else []

    fig2 = go.Figure(
        data=[
            go.Pie(
                labels=["Skills Found", "Skills Missing"],
                values=[len(skills_found), len(skills_missing)],
                marker=dict(colors=["#00CC96", "#EF553B"]),
                hole=0.4,
                textinfo="label+percent",
                insidetextorientation="radial"
            )
        ]
    )

    fig2.update_layout(
        title=f"Skills Match for {selected_resume}",
        showlegend=True,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", size=14),
        title_font=dict(size=18, color="#00BFFF"),
    )

    st.plotly_chart(fig2, use_container_width=True)

    # Display skills lists
    st.markdown("### ✅ Skills Found:")
    st.write(", ".join(skills_found) if skills_found else "None detected.")

    st.markdown("### ❌ Skills Missing:")
    st.write(", ".join(skills_missing) if skills_missing else "None detected.")

    # ==============================
    # 🧠 AI Feedback Section
    # ==============================
    if st.button("🧠 Generate AI Feedback for Job Description"):
        with st.spinner("Analyzing resumes using AI..."):
            feedback = get_ai_feedback(" ".join([r["Skills Found"] for r in results]), jd_text)
        st.success(feedback)

    # ==============================
    # 📄 Export PDF
    # ==============================
    if st.button("📄 Export PDF Report"):
        path = generate_pdf_report(results)
        with open(path, "rb") as f:
            st.download_button("Download Report", f, file_name="AI_Resume_Report.pdf")
