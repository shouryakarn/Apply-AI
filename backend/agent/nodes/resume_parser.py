# ===================== IMPORTS & CLIENT SETUP =====================
# Import required libraries:
# - os → access environment variables (API key)
# - json → handle JSON data
# - re → regex for text parsing
# - genai → Gemini AI client
# - dotenv → load .env file

import os
import json
import re
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
# Initialize Gemini client using API key
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Helper function to return client
def _get_client():
    return _client


# ===================== JSON PARSING =====================
# Safely extract valid JSON from AI response
# Handles:
# - direct JSON
# - JSON inside markdown blocks
# - raw JSON using regex
def _parse_json_response(text: str) -> dict:
    """Robustly extract JSON from a Gemini response."""
    # Try direct JSON parse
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
    # If parsing fails → error
    raise ValueError(f"Could not parse JSON from Gemini response: {text[:300]}")




# ===================== RESUME PARSER NODE =====================
# This is Node 1 in the pipeline
# Purpose:
# Convert raw resume text into structured JSON
def resume_parser_node(state: dict) -> dict:
    """
    Node 1: Parse raw resume text into structured JSON.
    Extracts: name, contact, summary, experience, education, skills, certifications.
    """
    print("[Agent] Node 1: Parsing resume...")
    # Get Gemini client
    client = _get_client()


    # ===================== PROMPT CREATION =====================
    # Create prompt instructing AI to extract structured data
    # Defines exact JSON schema to ensure consistent output
    prompt = f"""You are an expert resume parser. Extract the following information from the resume text below and return it as a JSON object.

JSON Schema:
{{
  "name": "Full Name",
  "email": "email@example.com",
  "phone": "phone number or null",
  "location": "city, country or null",
  "linkedin": "linkedin URL or null",
  "summary": "professional summary paragraph or null",
  "experience": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "duration": "Start – End",
      "responsibilities": ["bullet point 1", "bullet point 2"]
    }}
  ],
  "education": [
    {{
      "degree": "Degree Name",
      "institution": "University Name",
      "year": "Graduation Year or Duration",
      "gpa": "GPA or null"
    }}
  ],
  "skills": ["skill1", "skill2", "skill3"],
  "certifications": ["cert1", "cert2"],
  "projects": [
    {{
      "name": "Project Name",
      "description": "Brief description",
      "technologies": ["tech1", "tech2"]
    }}
  ]
}}

Resume Text:
---
{state["resume_text"]}
---

Return ONLY the JSON object. No explanation, no markdown.
"""

    try:
        client = _get_client()
            # ===================== AI CALL =====================
    # Send prompt to Gemini model to generate structured resume data
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
            # ===================== PARSE RESPONSE =====================
    # Convert AI output into valid JSON

        parsed = _parse_json_response(response.text)
            # ===================== STATE UPDATE =====================
    # Store parsed resume data
    # Move pipeline to next step: jd_analyzer
        return {
            **state,
            "parsed_resume": parsed,
            "current_step": "jd_analyzer",
            "error": None,
        }
         # ===================== ERROR HANDLING =====================
    # If parsing or AI call fails:
    # - store error message
    # - move to error step
    except Exception as e:
        return {**state, "error": f"Resume parsing failed: {str(e)}", "current_step": "error"}

"""
======================== RESUME PARSER FLOW ========================

This module converts raw resume text into structured JSON data
so it can be used by later stages of the pipeline.

-------------------------- SIMPLE FLOW --------------------------

1. The system receives:
   - Raw resume text (resume_text) from the state

2. It sends this text to an AI model (Gemini)
   with a structured prompt asking it to extract:
   - personal details (name, email, phone, location, linkedin)
   - professional summary
   - work experience (roles, companies, responsibilities)
   - education details
   - skills
   - certifications
   - projects

3. The AI analyzes the resume and returns a JSON response
   containing all extracted structured fields

4. Since AI output may not always be clean JSON,
   the system safely parses the response using:
   - direct JSON parsing
   - markdown extraction (```json blocks)
   - regex fallback

5. The extracted data is stored as:
   → parsed_resume

6. The updated state is passed to the next step:
   → jd_analyzer

7. If any error occurs:
   - an error message is stored
   - the pipeline moves to error handling

-------------------------- KEY IDEA -----------------------------

Unstructured resume → Structured JSON

This allows the system to:
✔ understand resume content
✔ compare with job description
✔ perform skill matching
✔ improve resume using AI

=> This is the entry point of the entire pipeline

===============================================================
"""