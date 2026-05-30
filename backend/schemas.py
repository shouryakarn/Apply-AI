# ===================== IMPORTS =====================
# Import Pydantic for data validation
# Import typing for defining data types
# Import datetime for timestamps
from pydantic import BaseModel
from typing import List, Optional, Any
from datetime import datetime

# ===================== GAP ANALYSIS SCHEMA =====================
# Structure for gap analysis results
class GapAnalysis(BaseModel):
    match_score: int                # Overall match score (0–100)
    matched_skills: List[str]       # Skills present in resume
    missing_skills: List[str]       # Skills missing from resume
    suggestions: List[str]           # Improvement suggestions

# ===================== ANALYZE RESPONSE =====================
# Response returned after full pipeline execution
class AnalyzeResponse(BaseModel):
    session_id: str                 # Unique session ID
    status: str                      # processing / completed / error
    match_score: int
    matched_skills: List[str]
    missing_skills: List[str]
    suggestions: List[str]
    parsed_resume: Optional[Any] = None     # Structured resume data
    jd_analysis: Optional[Any] = None       # Structured JD data
    optimized_resume: Optional[Any] = None  # AI-improved resume
    pdf_url: str                   # Link to download PDF
    created_at: Optional[datetime] = None

# ===================== SESSION SUMMARY =====================
# Lightweight summary of past sessions

class SessionSummary(BaseModel):
    session_id: str
    created_at: Optional[datetime]
    status: str
    match_score: Optional[int]
    original_filename: Optional[str]
    pdf_url: Optional[str]

# ===================== HISTORY RESPONSE =====================
# Response for history endpoint
class HistoryResponse(BaseModel):
    sessions: List[SessionSummary]  # List of past sessions
    total: int                       # Total number of sessions

# ===================== ERROR RESPONSE =====================
# Structure for API error messages
class ErrorResponse(BaseModel):
    detail: str             # Error message


"""
======================== SCHEMAS FLOW ========================

This file defines the structure (format) of data used in API
requests and responses using Pydantic models.

-------------------------- SIMPLE FLOW --------------------------

1. Schemas act as templates for data:
   - ensure correct format
   - validate data automatically
   - make API responses consistent

2. GapAnalysis:
   - defines structure for gap results
   - includes match score, matched skills, missing skills, suggestions

3. AnalyzeResponse:
   - main response returned after full pipeline execution
   - includes session details, scores, skills, resume data, and PDF link

4. SessionSummary:
   - lightweight version of session data
   - used when showing history of past analyses

5. HistoryResponse:
   - contains a list of session summaries
   - used for /api/history endpoint

6. ErrorResponse:
   - standard format for error messages
   - ensures consistent error handling

7. Optional fields:
   - allow partial data during processing
   - useful when some steps are not completed yet

-------------------------- KEY IDEA -----------------------------

Schemas = structured format for API communication

They ensure:
✔ data validation
✔ consistent responses
✔ smooth frontend-backend interaction

=> They act as a contract between backend and frontend

================================================================
"""