# ResumeAI — Agentic Resume Optimizer

A full-stack agentic AI project that tailors your resume to any job description using a **5-node LangGraph pipeline** powered by **Google Gemini 1.5 Flash**.


---

##  Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Add your Gemini API key to .env
# Edit backend/.env and replace: GEMINI_API_KEY=your_gemini_api_key_here

# Start the server
uvicorn main:app --reload --port 8000
```

Backend runs at: http://localhost:8000
API Docs:        http://localhost:8000/docs

---

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: http://localhost:3000

---

## 🤖 How the Agent Works

```
Upload Resume (PDF/DOCX/TXT) + Paste Job Description
          ↓
[Node 1] Resume Parser     → Extracts structured JSON from resume
[Node 2] JD Analyzer       → Extracts requirements & ATS keywords from JD  
[Node 3] Gap Scorer        → Scores match (0–100) + identifies skill gaps
[Node 4] Resume Rewriter   → Rewrites resume to maximize JD alignment
[Node 5] PDF Generator     → Creates a professional, downloadable PDF
```

## 📁 Project Structure

```
new_agentic/
├── backend/
│   ├── main.py                  # FastAPI entry point
│   ├── requirements.txt
│   ├── .env                     # Your GEMINI_API_KEY goes here
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── agent/
│   │   ├── graph.py             # LangGraph pipeline
│   │   ├── state.py
│   │   └── nodes/
│   │       ├── resume_parser.py
│   │       ├── jd_analyzer.py
│   │       ├── gap_scorer.py
│   │       ├── resume_rewriter.py
│   │       └── pdf_generator.py
│   └── routers/
│       └── resume_router.py
└── frontend/
    ├── app/
    │   ├── page.js              # Upload page
    │   └── results/page.js      # Results page
    └── components/
        ├── UploadZone.jsx
        ├── JDInput.jsx
        ├── ProgressStepper.jsx
        ├── ScoreCard.jsx
        ├── ResumePreview.jsx
        └── DownloadButton.jsx
```

## 🛠️ Tech Stack

| Layer | Tech |
|---|---|
| Frontend | Next.js 14 (App Router) |
| Backend | FastAPI + uvicorn |
| AI Agent | LangGraph + Google Gemini 1.5 Flash |
| Resume Parsing | pdfplumber (PDF), python-docx (DOCX) |
| PDF Export | reportlab |
| Database | SQLite via SQLAlchemy |
