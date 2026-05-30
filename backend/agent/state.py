# ===================== IMPORTS =====================
# Import typing utilities to define structured state
from typing import TypedDict, Optional, List, Any

# ===================== AGENT STATE =====================
# This defines the shared data structure (state)
# that flows across all nodes in the pipeline
class AgentState(TypedDict):
      # Unique ID for each user/session
    session_id: str
    # Raw input resume text
    resume_text: str
      # Raw job description text
    jd_text: str
     # Parsed resume (structured JSON)
    parsed_resume: Optional[dict]
    # Job description analysis (structured JSON)
    jd_analysis: Optional[dict]
    # Gap analysis (match score, missing skills, etc.)
    gap_analysis: Optional[dict]
    # Optimized resume after AI rewriting
    optimized_resume: Optional[dict]
    # Path to generated PDF file
    pdf_path: Optional[str]
        # Tracks current step in pipeline
    current_step: str
     # Stores error message if any step fails
    error: Optional[str]

"""
======================== AGENT STATE FLOW ========================

This file defines the shared data structure (AgentState)
that is used across the entire ResumeAI pipeline.

-------------------------- SIMPLE FLOW --------------------------

1. The system starts with initial inputs:
   - session_id → unique identifier for each request
   - resume_text → raw resume content
   - jd_text → raw job description

2. As the pipeline progresses, each node adds new data to the state:

   - resume_parser → creates parsed_resume (structured resume data)
   - jd_analyzer → creates jd_analysis (structured JD data)
   - gap_scorer → creates gap_analysis (match score, missing skills)
   - resume_rewriter → creates optimized_resume (improved resume)
   - pdf_generator → creates pdf_path (final output file)

3. The state acts as shared memory:
   - every node reads existing data
   - processes it
   - updates the state
   - passes it forward

4. Pipeline control fields:
   - current_step → tracks which step is running
   - error → stores error message if something fails

5. All intermediate and final fields are optional
   because they are filled step-by-step during execution

-------------------------- KEY IDEA -----------------------------

Single shared state across all agents

Each step:
✔ reads from state
✔ updates state
✔ passes state forward

=> This enables modular, scalable, and clean pipeline design

================================================================
"""