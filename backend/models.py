# ===================== IMPORTS =====================
# Import SQLAlchemy column types and utilities:
# - Column → define table columns
# - String, Integer, Text → data types
# - DateTime → timestamp
# - func → database functions (like current time)
from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.sql import func
# Import Base class (all tables inherit from this)
from database import Base
# Import json to convert stored text → Python objects
import json

# ===================== MODEL DEFINITION =====================
# Define database table for storing resume sessions
class ResumeSession(Base):
        # Table name in database
    __tablename__ = "resume_sessions"
    # ===================== PRIMARY FIELDS =====================
    # Unique session ID (primary key)
    id = Column(String, primary_key=True, index=True)
     # Timestamp when record is created
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # Status of pipeline
    # possible values: processing | completed | error
    status = Column(String, default="processing")  # processing | completed | error

    # ===================== INPUT DATA =====================
    # Original uploaded file name
    original_filename = Column(String, nullable=True)
     # Job description text
    jd_text = Column(Text, nullable=True)

     # ===================== AGENT OUTPUTS =====================
    # Store outputs of each pipeline step as JSON strings
    parsed_resume_json = Column(Text, nullable=True)
    jd_analysis_json = Column(Text, nullable=True)
    gap_analysis_json = Column(Text, nullable=True)
    optimized_resume_json = Column(Text, nullable=True)

    # ===================== PDF STORAGE =====================
    # Path to generated PDF file
    pdf_path = Column(String, nullable=True)

        # ===================== QUICK ACCESS =====================
    # Frequently used fields for faster queries
    match_score = Column(Integer, nullable=True)
    # Error message if pipeline fails
    error_message = Column(Text, nullable=True)

    # ===================== HELPER METHODS =====================
    # Convert stored JSON strings → Python dictionaries
    def get_parsed_resume(self):
        return json.loads(self.parsed_resume_json) if self.parsed_resume_json else None

    def get_jd_analysis(self):
        return json.loads(self.jd_analysis_json) if self.jd_analysis_json else None

    def get_gap_analysis(self):
        return json.loads(self.gap_analysis_json) if self.gap_analysis_json else None

    def get_optimized_resume(self):
        return json.loads(self.optimized_resume_json) if self.optimized_resume_json else None

"""
======================== RESUME SESSION MODEL FLOW ========================

This file defines the database table used to store each resume analysis session.

-------------------------- SIMPLE FLOW --------------------------

1. When a user uploads a resume and job description:
   - a new session record is created in the database

2. The table stores basic information:
   - session ID (unique identifier)
   - creation time
   - status (processing / completed / error)

3. It stores user inputs:
   - original file name
   - job description text

4. As the AI pipeline runs, it stores outputs step-by-step:
   - parsed_resume → structured resume data
   - jd_analysis → structured job description
   - gap_analysis → match score and missing skills
   - optimized_resume → improved resume

5. The final output is stored:
   - pdf_path → location of generated resume PDF

6. Additional fields for quick access:
   - match_score → overall resume match
   - error_message → if something fails

7. Since JSON cannot be directly stored in SQLite:
   - data is saved as text (JSON string)
   - helper functions convert it back to Python dictionaries

8. These helper methods:
   - get_parsed_resume()
   - get_jd_analysis()
   - get_gap_analysis()
   - get_optimized_resume()
   make it easy to retrieve structured data

-------------------------- KEY IDEA -----------------------------

Each row = one complete resume analysis session

This model:
✔ stores all inputs and outputs
✔ tracks progress and errors
✔ allows retrieval of past results

=> Acts as the memory/storage of the entire system

================================================================
"""