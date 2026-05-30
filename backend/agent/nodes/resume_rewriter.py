# ===================== IMPORTS & CLIENT SETUP =====================
# Import required libraries:
# - os → access API key from environment
# - json → handle structured data
# - re → regex (used in JSON parsing)
# - genai → Gemini AI client
# - dotenv → load environment variables
import os
import json
import re
from google import genai
from dotenv import load_dotenv
# Load environment variables from .env file
load_dotenv()
# Initialize Gemini AI client
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Helper function to return client instance
def _get_client():
    return _client

# ===================== JSON PARSING =====================
# Safely extract valid JSON from AI response
# Handles:
# - direct JSON
# - JSON inside markdown blocks
# - raw JSON using regex
def _parse_json_response(text: str) -> dict:
    try:
        return json.loads(text)
    except Exception:
        pass
      # Extract JSON from markdown block
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass

    # Extract raw JSON
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass
    raise ValueError(f"Could not parse JSON: {text[:300]}")

# ===================== RESUME REWRITER NODE =====================
# This is Node 4 in the pipeline
# Purpose:
# Rewrite resume to better match the job description (ATS optimization)
def resume_rewriter_node(state: dict) -> dict:
    """Node 4: Rewrite the resume to maximize alignment with the JD."""
    print("[Agent] Node 4: Rewriting resume...")
       # Get Gemini client
    client = _get_client()

     # ===================== PREPARE INPUT DATA =====================
    # Convert structured data into formatted JSON strings
    # This is sent to AI for processing

    parsed_resume = json.dumps(state.get("parsed_resume", {}), indent=2)
    jd_analysis = json.dumps(state.get("jd_analysis", {}), indent=2)
    gap_analysis = json.dumps(state.get("gap_analysis", {}), indent=2)


 # ===================== PROMPT CREATION =====================
    # Create detailed prompt to instruct AI how to rewrite resume
    # Includes:
    # - original resume
    # - job description analysis
    # - gap analysis
    prompt = f"""You are a world-class professional resume writer and career coach.
Rewrite the candidate's resume to maximize its alignment with the target job description.

Original Resume (structured JSON):
{parsed_resume}

Job Description Analysis:
{jd_analysis}

Gap Analysis:
{gap_analysis}

Instructions:
1. Keep all factual information accurate — do NOT fabricate experience or degrees.
2. Rewrite the professional summary to directly target this role using JD keywords.
3. Strengthen experience bullet points: use action verbs, quantify achievements where possible, incorporate relevant JD keywords naturally.
4. Reorder skills to highlight those most relevant to the JD first.
5. Add a "key_qualifications" array at the top highlighting matched strengths (3-5 items).
6. Keep the same JSON structure as the original resume.

Return a JSON object with the SAME schema as the original resume plus a "key_qualifications" array:
{{
  "name": "...", "email": "...", "phone": "...", "location": "...", "linkedin": "...",
  "key_qualifications": ["qualification 1 tailored to JD", "qualification 2", "qualification 3"],
  "summary": "rewritten summary targeting the JD",
  "experience": [...],
  "education": [...],
  "skills": [...],
  "certifications": [...],
  "projects": [...]
}}

Return ONLY the JSON object. No explanation, no markdown.
"""
# ===================== AI CALL =====================
    # Send prompt to Gemini model to generate optimized resume
    try:
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        # ===================== PARSE RESPONSE =====================
    # Convert AI output into structured JSON
        optimized = _parse_json_response(response.text)
         # ===================== STATE UPDATE =====================
    # Store optimized resume
    # Move pipeline to next step: pdf_generator
        return {**state, "optimized_resume": optimized, "current_step": "pdf_generator", "error": None}

         # ===================== ERROR HANDLING =====================
    # If AI fails:
    # - fallback to original parsed resume
    # - continue pipeline without breaking system

    except Exception as e:
        return {
            **state,
            "optimized_resume": state.get("parsed_resume", {}),
            "error": f"Resume rewriting warning: {str(e)}",
            "current_step": "pdf_generator",
        }

"""
======================== RESUME REWRITER FLOW ========================

This module rewrites the candidate's resume to better match
the target job description using AI.

-------------------------- SIMPLE FLOW --------------------------

1. The system receives:
   - Parsed resume (structured data)
   - Job description analysis (skills, keywords, requirements)
   - Gap analysis (missing skills, match score, suggestions)

2. It combines all this information and sends it to an AI model (Gemini)
   with a detailed prompt explaining how to improve the resume

3. The AI rewrites the resume by:
   - updating the summary to match the job role
   - improving experience bullet points (action verbs, measurable impact)
   - aligning content with job description keywords (ATS optimization)
   - prioritizing relevant skills
   - adding a "key_qualifications" section highlighting strengths

4. The AI returns a structured JSON resume with the same format
   as the original, but improved for better job alignment

5. Since AI output may not always be valid JSON,
   the system safely parses the response

6. The optimized resume is stored as:
   → optimized_resume

7. The updated state is passed to the next step:
   → pdf_generator

8. If any error occurs:
   - the system falls back to the original parsed resume
   - pipeline continues without breaking

-------------------------- KEY IDEA -----------------------------

Resume improvement using:
✔ job description alignment
✔ gap analysis insights
✔ AI rewriting

=> This is the step where the resume becomes ATS-friendly
   and tailored for the target role

===============================================================
"""
