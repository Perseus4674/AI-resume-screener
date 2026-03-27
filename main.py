import time
import io
from typing import List
from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os

from utils.text_extraction import extract_text_from_pdf, extract_text_from_docx
from utils.preprocessing import clean_text
from utils.similarity import calculate_cosine_similarity
from utils.skills import extract_skills
from utils.ai_feedback import get_ai_feedback
from utils.database import init_db, insert_result
from utils.pdf_report import generate_pdf_report

app = FastAPI(title="TalentScout AI API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB on startup
init_db()

# Ensure static directory exists
os.makedirs("static", exist_ok=True)

# Mount frontend files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.post("/api/analyze")
async def analyze_resumes(
    jd_text: str = Form(...),
    files: List[UploadFile] = File(...)
):
    results = []
    
    # Pre-defined skills (can be customized later as per user)
    skills_list = [
        "python", "sql", "machine learning", "flask", "django", "aws",
        "data analysis", "communication", "leadership", "tensorflow"
    ]
    
    cleaned_jd = clean_text(jd_text)
    
    for file in files:
        contents = await file.read()
        
        # We need to provide a file-like object to extraction tools
        # utils.text_extraction.extract_text_from_pdf uses fitz.open(stream=path.read())
        # and extract_text_from_docx uses docx.Document(path) where path can be file-like.
        file_like = io.BytesIO(contents)
        
        # extract_text_from_pdf expects 'path' with 'read()'
        # extract_text_from_docx expects 'path' representing the docx file stream.
        
        if file.filename.endswith(".pdf"):
            # fitz.open(stream=path.read()) -> file_like.read() will provide bytes.
            resume_text = extract_text_from_pdf(file_like)
        else:
            # Document(path)
            resume_text = extract_text_from_docx(file_like)
            
        cleaned_resume = clean_text(resume_text)
        
        score = calculate_cosine_similarity(cleaned_resume, cleaned_jd)
        found, missing = extract_skills(cleaned_resume, skills_list)
        
        insert_result(file.filename, score, ", ".join(found), ", ".join(missing))
        
        results.append({
            "Name": file.filename,
            "Score": score,
            "Skills Found List": found,
            "Skills Missing List": missing,
            "Skills Found": ", ".join(found),
            "Skills Missing": ", ".join(missing)
        })
        
    return JSONResponse(content={"results": results})

@app.post("/api/feedback")
async def analyze_feedback(request: Request):
    data = await request.json()
    jd_text = data.get("jd_text", "")
    all_skills_found = data.get("all_skills_found", "")
    
    feedback = get_ai_feedback(all_skills_found, jd_text)
    return JSONResponse(content={"feedback": feedback})

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
