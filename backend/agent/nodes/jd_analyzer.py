# ===================== IMPORTS & CLIENT SETUP =====================
# Import required libraries:
# - os → to access environment variables
# - json → to handle JSON data
# - re → for regex-based text extraction
# - genai → to use Gemini AI
# - dotenv → to load API key from .env file

import os
import json
import re
from google import genai
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Initialize Gemini AI client using API key
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Helper function to return client instance
def _get_client():
    return _client

# ===================== JSON PARSING =====================
# Safely extract JSON from LLM response
# Handles:
# - direct JSON
# - JSON inside markdown blocks (```json```)
# - raw JSON using regex
# Prevents crashes due to invalid AI output
def _parse_json_response(text: str) -> dict:
    try:
        return json.loads(text)
    except Exception:
        pass

    # Extract JSON from markdown code block
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass
        # Extract raw JSON object
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass
        # If parsing fails → raise error
    raise ValueError(f"Could not parse JSON: {text[:300]}")

# ===================== JD ANALYZER NODE =====================
# This is Node 2 in the pipeline
# Purpose:
# Convert raw job description into structured data
def jd_analyzer_node(state: dict) -> dict:
    """Node 2: Analyze the Job Description to extract structured requirements."""
    print("[Agent] Node 2: Analyzing JD...")
      # Get Gemini client
    client = _get_client()

     # ===================== PROMPT CREATION =====================
    # Create a structured prompt for the AI
    # Asking it to extract specific fields from JD

    prompt = f"""You are an expert recruiter and JD analyst. Analyze the job description below and return a structured JSON object.

JSON Schema:
{{
  "role": "Job Title / Role Name",
  "company": "Company name if mentioned, else null",
  "experience_level": "junior | mid | senior | lead | any",
  "required_skills": ["must-have skill 1", "must-have skill 2"],
  "preferred_skills": ["nice-to-have skill 1", "nice-to-have skill 2"],
  "responsibilities": ["main responsibility 1", "main responsibility 2"],
  "keywords": ["important keyword 1", "ATS keyword 2"],
  "education_required": "e.g. Bachelor's in CS or null",
  "domain": "e.g. Backend Engineering, Data Science, DevOps"
}}

Job Description:
---
{state["jd_text"]}
---

Return ONLY the JSON object. No explanation, no markdown.
"""

    try:
           # ===================== AI CALL =====================
    # Send prompt to Gemini model to generate structured output
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        analysis = _parse_json_response(response.text)
         # ===================== PARSE RESPONSE =====================
    # Convert AI response text into valid JSON
        return {**state, "jd_analysis": analysis, "current_step": "gap_scorer", "error": None}
    except Exception as e:
            # ===================== STATE UPDATE =====================
    # Add jd_analysis to state
    # Move pipeline to next step: gap_scorer
        return {**state, "error": f"JD analysis failed: {str(e)}", "current_step": "error"}

"""
======================== JD ANALYZER FLOW ========================

This module takes a raw job description (JD) and converts it into
structured data that can be used in later steps of the pipeline.

-------------------------- SIMPLE FLOW --------------------------

1. The system receives:
   - Raw job description text (jd_text) from the state

2. It creates a prompt for the AI (Gemini),
   asking it to extract structured information such as:
   - job role
   - company name
   - experience level
   - required skills (must-have)
   - preferred skills (nice-to-have)
   - responsibilities
   - keywords (important for ATS)
   - education requirements
   - domain (field like backend, data science, etc.)

3. The AI processes the job description and returns a JSON response

4. Since AI output may not always be clean,
   the system safely parses the response using:
   - direct JSON parsing
   - markdown extraction
   - regex fallback

5. The extracted structured data is stored as:
   → jd_analysis

6. The updated state is passed to the next step:
   → gap_scorer (for comparison with resume)

7. If any error occurs:
   - an error message is stored
   - the pipeline moves to error handling

-------------------------- KEY IDEA -----------------------------

Unstructured text → Structured JSON

This allows the system to:
✔ compare resume with job requirements
✔ perform skill matching
✔ generate better resume improvements

=> This is the foundation step for the entire pipeline

===============================================================
"""