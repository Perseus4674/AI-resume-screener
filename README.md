# TalentScout AI — Resume Screener

**Scores a resume against a job description and shows you exactly which skills are missing.** Upload a PDF or DOCX resume plus a job description, and TalentScout returns a job-fit percentage, a breakdown of matched and missing skills, and optional AI-generated advice on what to fix.

Built around TF-IDF vectorisation and cosine similarity rather than an LLM judgement call, so the score is reproducible and explainable.

<!-- SCREENSHOTS: add 2-3 here. Suggested:
     1. The upload screen
     2. The results dashboard with the fit score and skill breakdown
     3. The AI feedback panel
     Store them in a docs/ folder. -->

![Results dashboard](docs/dashboard.png)
*Job-fit score with matched and missing skills after analysing a resume.*

![Skill gap](docs/skill-gap.png)
*Skill-gap breakdown extracted via named entity recognition.*

---

## How the scoring works

1. **Text extraction** — resume text is parsed out of PDF or DOCX and normalised.
2. **Vectorisation** — the resume and job description are converted to TF-IDF vectors over a shared vocabulary.
3. **Similarity** — cosine similarity between the two vectors produces the 0–100% fit score.
4. **Skill extraction** — spaCy NER identifies technical skills in both documents; the set difference gives the skill gap.
5. **Feedback (optional)** — an LLM turns the gap into concrete rewrite suggestions.

The score is deterministic: the same resume and job description always produce the same number.

## Features

- **Multi-format parsing** — handles PDF and DOCX uploads, including messy real-world formatting.
- **Explainable fit score** — a percentage you can trace back to overlapping terms, not a black-box rating.
- **Skill-gap analysis** — separates skills matched from skills missing, rather than returning a single number.
- **Async REST API** — FastAPI backend serving JSON to a lightweight vanilla-JS frontend.
- **Interactive dashboard** — results rendered as visualisations rather than raw output.

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| NLP | spaCy (NER), scikit-learn (TF-IDF, cosine similarity) |
| Parsing | PDF and DOCX text extraction |
| Frontend | HTML, CSS, vanilla JavaScript |

## Project structure

```
main.py             # FastAPI application and API routes
utils/              # parsing, scoring and skill-extraction modules
static/             # frontend (HTML, CSS, JS)
requirements.txt
```

---

## Run it yourself

**Requirements:** Python 3.9+

```bash
git clone https://github.com/Perseus4674/AI-resume-screener.git
cd AI-resume-screener

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
```
<!-- CHECK: confirm which spaCy model your code loads — grep for spacy.load() -->

Start the server:

```bash
uvicorn main:app --reload
```
<!-- CHECK: confirm the module:app name matches your entry point -->

Then open `http://localhost:8000` in your browser.

**Optional — AI feedback.** The generative feedback feature requires an API key. Add to a `.env` file:

```
OPENAI_API_KEY=your_key_here
```
<!-- CHECK: confirm variable name and provider -->

Without a key, scoring and skill-gap analysis work normally; only the written feedback is disabled.

## Notes and limitations

- Skill extraction depends on the NER model's vocabulary — niche or very new technologies may be missed.
- TF-IDF matches on term overlap, so a resume using different words for the same skill will score lower than it deserves. This is the main known weakness.
- Designed for single resume–job pairs, not bulk screening of large candidate pools.

## Licence

MIT — see [LICENSE](LICENSE).
