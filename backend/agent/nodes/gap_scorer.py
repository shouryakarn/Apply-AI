# ===================== IMPORTS & CLIENT SETUP =====================
# Import libraries for:
# - environment variables (os, dotenv)
# - JSON handling (json)
# - text processing (re)
# - Gemini AI integration (genai)
import os
import json
import re
from google import genai
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()

# Initialize Gemini client
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Helper function to get Gemini client
def _get_client():
    return _client

# ===================== JSON PARSING =====================
# Extract valid JSON from LLM response
# Handles:
# - direct JSON
# - JSON inside ``` blocks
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


# ===================== TEXT FLATTENING =====================
# Convert any structure (string/list/dict) into plain text
# Helps in searching and matching content
def _flatten_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (str, int, float, bool)):
        return str(value)
    if isinstance(value, list):
        return " ".join(_flatten_text(item) for item in value)
    if isinstance(value, dict):
        return " ".join(_flatten_text(item) for item in value.values())
    return str(value)

# ===================== SKILL NORMALIZATION =====================
# Normalize skill text:
# - lowercase
# - remove special characters
# - trim spaces

def _normalize_skill(value) -> str:
    return re.sub(r"[^a-z0-9+#.]+", " ", str(value).lower()).strip()

# ===================== UNIQUE SKILLS =====================
# Remove duplicate skills using normalized comparison
def _unique_skills(skills) -> list:
    seen = set()
    unique = []
    for skill in skills or []:
        text = _flatten_text(skill).strip()
        normalized = _normalize_skill(text)
        if text and normalized and normalized not in seen:
            seen.add(normalized)
            unique.append(text)
    return unique

# ===================== SKILL MATCHING =====================
# Check if a skill exists in resume using:
# - exact match
# - compact match
# - text search
def _skill_is_present(skill: str, resume_text: str, resume_skills: set) -> bool:
    normalized = _normalize_skill(skill)
    if not normalized:
        return False
         # Exact match
    if normalized in resume_skills:
        return True
        # Compact match (remove spaces)
    compact = normalized.replace(" ", "")
    if compact and compact in {item.replace(" ", "") for item in resume_skills}:
        return True
         # Search in full resume text
    return normalized in resume_text


# ===================== FALLBACK GAP LOGIC =====================
# Calculate skill match and score WITHOUT AI
# Ensures system works even if LLM fails
def _deterministic_gap(parsed_resume: dict, jd_analysis: dict, raw_resume_text: str = "") -> dict:
     # Extract skills from JD
    required = _unique_skills(jd_analysis.get("required_skills", []))
    preferred = _unique_skills(jd_analysis.get("preferred_skills", []))
    keywords = _unique_skills(jd_analysis.get("keywords", []))
     # Combine all skills
    weighted_skills = required + [skill for skill in preferred + keywords if _normalize_skill(skill) not in {_normalize_skill(s) for s in required}]
      # Normalize resume content
    resume_blob = _normalize_skill(f"{_flatten_text(parsed_resume)} {raw_resume_text}")
    resume_skill_set = {_normalize_skill(skill) for skill in _unique_skills(parsed_resume.get("skills", []))}
     # Match skills
    matched_required = [skill for skill in required if _skill_is_present(skill, resume_blob, resume_skill_set)]
    missing_required = [skill for skill in required if skill not in matched_required]
    matched_weighted = [skill for skill in weighted_skills if _skill_is_present(skill, resume_blob, resume_skill_set)]
     
    if required and len(weighted_skills) == len(required):
          # Score calculation
        match_score = round((len(matched_required) / len(required)) * 100)
    elif weighted_skills:
        required_score = (len(matched_required) / max(len(required), 1)) * 75 if required else 0
        extra_score = ((len(matched_weighted) - len(matched_required)) / max(len(weighted_skills) - len(required), 1)) * (25 if required else 100)
        match_score = round(required_score + extra_score)
    else:
        match_score = 0

    return {
        "match_score": max(0, min(100, match_score)),
        "score_rationale": "Score calculated by matching normalized JD skills and keywords against the parsed resume content.",
        "matched_skills": matched_weighted,
        "missing_skills": missing_required,
        "partially_matched": [],
        "experience_match": bool(parsed_resume.get("experience")),
        "education_match": bool(parsed_resume.get("education")),
        "keyword_density": max(0, min(100, round((len(matched_weighted) / max(len(weighted_skills), 1)) * 100))) if weighted_skills else 0,
        "suggestions": [
            f"Add evidence for {skill} with a project, metric, or responsibility."
            for skill in missing_required[:3]
        ],
        "strengths": matched_weighted[:3],
        "weaknesses": missing_required[:3],
    }

# ===================== MERGE AI + FALLBACK =====================
# Combine AI output with fallback logic
# Ensures accuracy and prevents bad AI outputs

def _merge_gap(ai_gap: dict, fallback_gap: dict) -> dict:
    gap = {**fallback_gap, **(ai_gap or {})}
    ai_matched = _unique_skills(gap.get("matched_skills", []))
    ai_missing = _unique_skills(gap.get("missing_skills", []))

    if not ai_matched and fallback_gap["matched_skills"]:
        gap["matched_skills"] = fallback_gap["matched_skills"]
    if ai_missing and fallback_gap["matched_skills"]:
        matched_normalized = {_normalize_skill(skill) for skill in gap["matched_skills"]}
        gap["missing_skills"] = [skill for skill in ai_missing if _normalize_skill(skill) not in matched_normalized]
    # Ensure score is valid (0–100)
    score = int(gap.get("match_score") or 0)
    fallback_score = int(fallback_gap.get("match_score") or 0)
    if score == 0 and fallback_score > 0:
        score = fallback_score
        gap["score_rationale"] = fallback_gap["score_rationale"]

    gap["match_score"] = max(0, min(100, score))
    return gap


# ===================== MAIN GAP SCORER NODE =====================
# This is the function used in LangGraph pipeline

def gap_scorer_node(state: dict) -> dict:
    """Node 3: Compare parsed resume against JD analysis to produce a gap report and match score."""
    print("[Agent] Node 3: Scoring gaps...")
    client = _get_client()
 # Get data from state
    parsed_resume_data = state.get("parsed_resume", {}) or {}
    jd_analysis_data = state.get("jd_analysis", {}) or {}
    # Step 1: fallback logic
    fallback_gap = _deterministic_gap(parsed_resume_data, jd_analysis_data, state.get("resume_text", ""))
 # Convert data to JSON string for AI
    parsed_resume = json.dumps(parsed_resume_data, indent=2)
    jd_analysis = json.dumps(jd_analysis_data, indent=2)
 # Step 2: create AI prompt
    prompt = f"""You are an expert ATS resume screener. Compare the candidate's resume against the job description analysis and produce a gap report.

Candidate Resume (structured):
{parsed_resume}

Job Description Analysis (structured):
{jd_analysis}

Return a JSON object with this exact schema:
{{
  "match_score": <integer 0-100>,
  "score_rationale": "1-2 sentence explanation of the score",
  "matched_skills": ["skill present in both resume and JD"],
  "missing_skills": ["required skill NOT found in resume"],
  "partially_matched": ["skill mentioned but needs more depth"],
  "experience_match": true,
  "education_match": true,
  "keyword_density": <integer 0-100>,
  "suggestions": [
    "Specific actionable improvement suggestion 1",
    "Specific actionable improvement suggestion 2",
    "Specific actionable improvement suggestion 3"
  ],
  "strengths": ["strength 1", "strength 2"],
  "weaknesses": ["weakness 1", "weakness 2"]
}}

Be objective and strict. Return ONLY the JSON object.
"""

    try:
         # Step 3: call Gemini API
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
         # Step 4: parse + merge results
        gap = _merge_gap(_parse_json_response(response.text), fallback_gap)
       # Step 5: return updated state
        return {**state, "gap_analysis": gap, "current_step": "resume_rewriter", "error": None}
    except Exception as e:
        fallback_gap["score_rationale"] = f"AI scoring failed, so a deterministic skill match was used. Details: {str(e)}"
        return {**state, "gap_analysis": fallback_gap, "current_step": "resume_rewriter", "error": None}






"""
======================== GAP SCORER FLOW ========================

This module evaluates how well a resume matches a job description (JD).

-------------------------- SIMPLE FLOW --------------------------

1. The system receives:
   - Parsed resume data
   - Job description (JD) analysis

2. It cleans and normalizes all text and skills
   so comparisons are accurate (removes case issues, symbols, etc.)

3. It extracts unique skills from both:
   - Resume
   - Job Description

4. It checks which JD skills are:
   - Present in the resume (matched)
   - Missing from the resume (gaps)

5. It calculates a match score based on:
   - How many required skills are present

6. It sends the same data to an AI model (Gemini)
   to generate a smarter gap analysis with:
   - better scoring
   - suggestions
   - insights

7. Since AI can fail or be inconsistent,
   the system merges AI output with the fallback logic
   to ensure reliability and correctness

8. Finally, it returns:
   - match score
   - matched skills
   - missing skills
   - improvement suggestions

9. The result is passed to the next step:
   → resume rewriting

-------------------------- KEY IDEA -----------------------------

Hybrid approach:
✔ Deterministic logic → guarantees accuracy
✔ AI enhancement → improves quality

=> Result: Reliable + Intelligent system

===============================================================
"""