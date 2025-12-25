from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_ai_feedback(resume_text, jd_text):
    """
    Generates recruiter-style feedback comparing a resume and a job description.
    Returns a short paragraph summarizing strengths, weaknesses, and overall fit.
    Handles OpenAI quota or API errors gracefully.
    """

    prompt = f"""
    You are an HR recruiter. Compare the following resume and job description.
    Write a short, professional summary describing:
    1. The candidate's strengths based on the resume.
    2. The weaknesses or missing skills.
    3. The overall fit for the role (poor, moderate, or strong).

    Resume:
    {resume_text[:1500]}

    Job Description:
    {jd_text[:1500]}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"⚠️ AI feedback unavailable right now. Please check your OpenAI API key, billing, or quota.\n\nError details: {e}"



