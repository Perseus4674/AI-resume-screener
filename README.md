# 🧠 AI Resume Screener (TalentScout AI)

A robust, full-stack web application that intelligently analyzes and scores applicant resumes against target job descriptions using Natural Language Processing (NLP) and vector similarity. 

By uploading a resume and a job description, the system instantly provides:
* ✅ **A Job Fit Score (0–100%)**: A quantifiable match percentage based on cosine similarity.
* 🧩 **Skill-Gap Analysis**: A clear breakdown of exact skills matched and critical skills missing.
* 🤖 **Generative AI Feedback**: Optional GPT-powered insights offering actionable advice on how to improve the resume for the specific role.

## 🚀 Key Features

* **Multi-Format Document Parsing:** Accurately extracts and cleans text from PDF and DOCX file uploads.
* **NLP-Powered Similarity Scoring:** Utilizes TF-IDF (Term Frequency-Inverse Document Frequency) and Cosine Similarity to objectively evaluate candidate fit.
* **Advanced Skill Extraction:** Leverages advanced NLP models to perform Named Entity Recognition (NER) and extract relevant technical skills from unstructured text.
* **Modern Interactive Dashboard:** A custom-built, highly responsive frontend featuring a sleek, modern UI and dynamic data visualizations.
* **High-Performance API:** Driven by a fast, asynchronous REST backend for seamless document handling and processing.

## 🛠️ Tech Stack

* **Backend Environment:** Python, FastAPI, Uvicorn
* **Frontend Architecture:** HTML5, CSS3, Vanilla JavaScript, Chart.js
* **Machine Learning & NLP:** spaCy (`en_core_web_sm`), scikit-learn
* **Data Processing:** PyMuPDF (`fitz`), pandas
* **Generative AI:** OpenAI API (GPT models for qualitative feedback)

## 📦 Installation & Setup

**1. Clone the repository:**
```bash
git clone [https://github.com/Perseus4674/AI-resume-screener.git](https://github.com/Perseus4674/AI-resume-screener.git)
cd AI-resume-screener
```

**2. Create a virtual environment and install dependencies:**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
```

**3. Download the required NLP model:**
```bash
python -m spacy download en_core_web_sm
```

**4. Set up Environment Variables:**
Create a `.env` file in the root directory and add your OpenAI API key for the generative feedback feature:
```env
OPENAI_API_KEY=your_api_key_here
```

**5. Start the FastAPI server:**
```bash
uvicorn main:app --reload
```

**6. Access the Application:**
Open your web browser and navigate to `http://localhost:8000` to use the interactive dashboard.
