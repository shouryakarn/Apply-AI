"""
ResumeAI — /api router for resume analysis and download.
"""
# ===================== IMPORTS =====================
# Libraries for:
# - file handling
# - API creation (FastAPI)
# - database operations
# - AI agent pipeline
import os
import uuid
import json
import tempfile
import pdfplumber
import docx
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from models import ResumeSession
from schemas import AnalyzeResponse, HistoryResponse, SessionSummary
from agent.graph import resume_agent

# ===================== ROUTER =====================
# Create API router
router = APIRouter()


# ── Helpers ───────────────────────────────────────────────────────────────────
# ===================== PDF TEXT EXTRACTION =====================
# Extract text from PDF using pdfplumber

def _extract_text_from_pdf(file_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    try:
        with pdfplumber.open(tmp_path) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        return text.strip()
    finally:
        os.unlink(tmp_path)

# ===================== DOCX TEXT EXTRACTION =====================
# Extract text from Word file
def _extract_text_from_docx(file_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    try:
        doc = docx.Document(tmp_path)
        return "\n".join(para.text for para in doc.paragraphs).strip()
    finally:
        os.unlink(tmp_path)

# ===================== UNIVERSAL EXTRACTOR =====================
# Decide extraction method based on file type
def _extract_resume_text(filename: str, file_bytes: bytes) -> str:
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        return _extract_text_from_pdf(file_bytes)
    elif ext in ("docx", "doc"):
        return _extract_text_from_docx(file_bytes)
    elif ext == "txt":
        return file_bytes.decode("utf-8", errors="ignore")
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: .{ext}. Use PDF, DOCX, or TXT.")


# ── Endpoints ─────────────────────────────────────────────────────────────────
# ===================== ANALYZE ENDPOINT =====================
# Upload resume + JD → run full AI pipeline
@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_resume(
    resume_file: UploadFile = File(..., description="Resume file (PDF, DOCX, or TXT)"),
    jd_text: str = Form(..., description="Full job description text"),
    db: Session = Depends(get_db),
):
    """
    Main endpoint: Upload resume + JD → run 5-node agentic pipeline → return full analysis.
    """
    # Check JD not empty
    if not jd_text.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    # Read file
    # Get uploaded file
    file_bytes = await resume_file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Extract text
    # Convert file → text
    resume_text = _extract_resume_text(resume_file.filename, file_bytes)
    if not resume_text:
        raise HTTPException(status_code=422, detail="Could not extract text from the resume file.")
   # session_id = str(uuid.uuid4())
    session_id = str(uuid.uuid4())

    # Create DB session record
    # ===================== DATABASE SAVE =====================
# Save session info before processing

    db_session = ResumeSession(
        id=session_id,
        status="processing",
        original_filename=resume_file.filename,
        jd_text=jd_text,
    )
    db.add(db_session)
    db.commit()

    # ── Run LangGraph Agent ───────────────────────────────────────────────────
    initial_state = {
        "session_id": session_id,
        "resume_text": resume_text,
        "jd_text": jd_text,
        "parsed_resume": None,
        "jd_analysis": None,
        "gap_analysis": None,
        "optimized_resume": None,
        "pdf_path": None,
        "current_step": "resume_parser",
        "error": None,
    }

    try:
        # ===================== AGENT PIPELINE =====================
# Run LangGraph workflow
        result = resume_agent.invoke(initial_state)
    except Exception as e:
        db_session.status = "error"
        db_session.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Agent pipeline failed: {str(e)}")

    # ── Persist results ───────────────────────────────────────────────────────
    gap = result.get("gap_analysis") or {}
    db_session.status = "completed" if not result.get("error") else "error"
   # ===================== SAVE RESULTS =====================
# Store outputs in database
    db_session.parsed_resume_json = json.dumps(result.get("parsed_resume") or {})
    db_session.jd_analysis_json = json.dumps(result.get("jd_analysis") or {})
    db_session.gap_analysis_json = json.dumps(gap)
    db_session.optimized_resume_json = json.dumps(result.get("optimized_resume") or {})
    db_session.pdf_path = result.get("pdf_path")
    db_session.match_score = gap.get("match_score", 0)
    db_session.error_message = result.get("error")
    db.commit()
# ===================== RESPONSE =====================
# Send results back to frontend

    return AnalyzeResponse(
        session_id=session_id,
        status=db_session.status,
        match_score=gap.get("match_score", 0),
        matched_skills=gap.get("matched_skills", []),
        missing_skills=gap.get("missing_skills", []),
        suggestions=gap.get("suggestions", []),
        parsed_resume=result.get("parsed_resume"),
        jd_analysis=result.get("jd_analysis"),
        optimized_resume=result.get("optimized_resume"),
        pdf_url=f"/api/download/{session_id}",
        created_at=db_session.created_at,
    )

# ===================== DOWNLOAD API =====================
# Download generated PDF
@router.get("/download/{session_id}")
def download_resume(session_id: str, db: Session = Depends(get_db)):
    """Download the optimized resume PDF for a given session."""
    session = db.query(ResumeSession).filter(ResumeSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    if not session.pdf_path or not os.path.exists(session.pdf_path):
        raise HTTPException(status_code=404, detail="PDF not generated yet or file missing.")

    filename = f"optimized_resume_{session_id[:8]}.pdf"
    return FileResponse(
        session.pdf_path,
        media_type="application/pdf",
        filename=filename,
    )

# ===================== HISTORY API =====================
# Get previous sessions
@router.get("/history", response_model=HistoryResponse)
def get_history(limit: int = 20, db: Session = Depends(get_db)):
    """Return the last N resume analysis sessions."""
    sessions = (
        db.query(ResumeSession)
        .order_by(ResumeSession.created_at.desc())
        .limit(limit)
        .all()
    )
    summaries = [
        SessionSummary(
            session_id=s.id,
            created_at=s.created_at,
            status=s.status,
            match_score=s.match_score,
            original_filename=s.original_filename,
            pdf_url=f"/api/download/{s.id}" if s.pdf_path else None,
        )
        for s in sessions
    ]
    return HistoryResponse(sessions=summaries, total=len(summaries))

# ===================== SESSION API =====================
# Get full details of a session
@router.get("/session/{session_id}", response_model=AnalyzeResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    """Retrieve full results for a previously analyzed session."""
    session = db.query(ResumeSession).filter(ResumeSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    gap = session.get_gap_analysis() or {}
    return AnalyzeResponse(
        session_id=session.id,
        status=session.status,
        match_score=session.match_score or 0,
        matched_skills=gap.get("matched_skills", []),
        missing_skills=gap.get("missing_skills", []),
        suggestions=gap.get("suggestions", []),
        parsed_resume=session.get_parsed_resume(),
        jd_analysis=session.get_jd_analysis(),
        optimized_resume=session.get_optimized_resume(),
        pdf_url=f"/api/download/{session_id}",
        created_at=session.created_at,
    )
"""
======================== RESUME ROUTER FLOW ========================

This file handles all API requests for the ResumeAI system.
It connects the frontend (user input) with the backend AI pipeline
and returns the final results.

-------------------------- SIMPLE FLOW --------------------------

1. The user uploads:
   - a resume file (PDF/DOCX/TXT)
   - a job description (JD text)

2. The system reads the uploaded file and extracts text
   based on file type (PDF, DOCX, or TXT)

3. A unique session ID is created to track this request

4. A database record is created to store:
   - file details
   - job description
   - processing status

5. The extracted resume text and JD are passed into
   the AI pipeline (LangGraph agent)

6. The pipeline runs step-by-step:
   - resume_parser → structure resume
   - jd_analyzer → extract JD details
   - gap_scorer → compare and score
   - resume_rewriter → optimize resume
   - pdf_generator → create final PDF

7. The results are saved in the database:
   - parsed resume
   - JD analysis
   - gap analysis
   - optimized resume
   - PDF file path
   - match score

8. The API returns a response to the frontend:
   - match score
   - matched & missing skills
   - suggestions
   - optimized resume
   - link to download PDF

9. Additional endpoints allow:
   - downloading the PDF (/download/{id})
   - viewing past sessions (/history)
   - retrieving full session data (/session/{id})

-------------------------- KEY IDEA -----------------------------

Frontend → API → AI Pipeline → Database → Response

This file:
✔ handles user requests
✔ connects all components
✔ delivers final output

=> It is the entry point of the backend system

================================================================
"""