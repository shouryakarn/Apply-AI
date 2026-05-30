# ===================== IMPORTS =====================
# Import libraries for:
# - file handling (os, uuid)
# - PDF generation (reportlab)
# - styling and layout (Paragraph, Table, etc.)
import os
import uuid
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    Table, TableStyle, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER


# ── Color Palette ─────────────────────────────────────────────────────────────
# ===================== COLOR PALETTE =====================
# Define colors used in PDF styling
DARK_NAVY   = colors.HexColor("#1a1a2e")
ACCENT_BLUE = colors.HexColor("#4f8ef7")
LIGHT_GRAY  = colors.HexColor("#f5f5f5")
MID_GRAY    = colors.HexColor("#888888")
TEXT_BLACK  = colors.HexColor("#1c1c1c")
SECTION_BG  = colors.HexColor("#eef2ff")


# ===================== SAFE HELPERS =====================
# Utility functions to avoid crashes if data is missing

def _safe_list(value):
    """Return a list safely."""
    if isinstance(value, list):
        return value
    return []


def _safe_str(value, default=""):
    if value is None:
        return default
    return str(value).strip()

# ===================== MAIN PDF NODE =====================
# This is Node 5 (final step of pipeline)
# Purpose: Generate PDF from optimized resume


def pdf_generator_node(state: dict) -> dict:
    """
    Node 5: Generate a professional PDF from the optimized resume JSON.
    Returns the PDF file path in state["pdf_path"].
    """
    # Logs execution
    print("[Agent] Node 5: Generating PDF...")
    # Unique filename for each PDF
    session_id = state.get("session_id", str(uuid.uuid4()))
    # Create folder if not exists
    output_dir = "generated_pdfs"
    os.makedirs(output_dir, exist_ok=True)
    # Final file path
    pdf_path = os.path.join(output_dir, f"{session_id}.pdf")
    # optimized resume if available else fallback
    resume = state.get("optimized_resume") or state.get("parsed_resume") or {}
    # Calls function to actually create PDF
    try:
        _build_pdf(resume, pdf_path)
        # Returns final output
        return {
            **state,
            "pdf_path": pdf_path,
            "current_step": "done",
            "error": None,
        }

        # ===================== ERROR HANDLING =====================
# If PDF generation fails:
# - catch exception
# - store error message
# - move pipeline to "error" step

    except Exception as e:
        return {**state, "error": f"PDF generation failed: {str(e)}", "current_step": "error"}


# ── PDF Builder ───────────────────────────────────────────────────────────────
# ===================== PDF BUILDER =====================
# Function to create PDF layout and content
def _build_pdf(resume: dict, output_path: str):
        # ===================== DOCUMENT SETUP =====================
    # Create PDF document with:
    # - A4 page size
    # - custom margins
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )
        # ===================== STYLES & STORY =====================
    # Load styles and initialize story list
    # story = list of all PDF elements
    styles = _build_styles()
    story = []

    # ── Header ────────────────────────────────────────────────────────────────
     # ===================== HEADER: NAME =====================
    # Add candidate name at top of resume
    name = _safe_str(resume.get("name"), "Candidate Name")
    story.append(Paragraph(name, styles["Name"]))
    story.append(Spacer(1, 12))
   # ===================== CONTACT INFO =====================
    # Extract and display contact details:
    # - email, phone, location, linkedin
    contact_parts = []
    for field in ["email", "phone", "location", "linkedin"]:
        val = _safe_str(resume.get(field))
        if val:
            contact_parts.append(val)
    if contact_parts:
        story.append(Paragraph("  |  ".join(contact_parts), styles["Contact"]))
   # ===================== DIVIDER =====================
    # Add horizontal line to separate header
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=2, color=ACCENT_BLUE))
    story.append(Spacer(1, 8))

    # ── Key Qualifications ────────────────────────────────────────────────────
      # ===================== KEY QUALIFICATIONS =====================
    # Display top strengths from optimized resume

    key_quals = _safe_list(resume.get("key_qualifications"))
    if key_quals:
        story.append(_section_header("Key Qualifications", styles))
        for kq in key_quals:
            story.append(Paragraph(f"• {kq}", styles["Bullet"]))
        story.append(Spacer(1, 8))

    # ── Professional Summary ──────────────────────────────────────────────────
      # ===================== PROFESSIONAL SUMMARY =====================
    # Add summary section
    summary = _safe_str(resume.get("summary"))
    if summary:
        story.append(_section_header("Professional Summary", styles))
        story.append(Paragraph(summary, styles["Body"]))
        story.append(Spacer(1, 8))

    # ── Skills ────────────────────────────────────────────────────────────────
    # ===================== SKILLS =====================
    # Display skills in formatted line
    skills = _safe_list(resume.get("skills"))
    if skills:
        story.append(_section_header("Technical Skills", styles))
        skills_str = "  •  ".join(skills)
        story.append(Paragraph(skills_str, styles["Skills"]))
        story.append(Spacer(1, 8))

    # ── Work Experience ───────────────────────────────────────────────────────
        # ===================== WORK EXPERIENCE =====================
    # Loop through experience and display jobs
    experience = _safe_list(resume.get("experience"))
    if experience:
        story.append(_section_header("Work Experience", styles))
        for job in experience:
            title = _safe_str(job.get("title"))
            company = _safe_str(job.get("company"))
            duration = _safe_str(job.get("duration"))

            title_str = f"<b>{title}</b>" if title else ""
            company_str = f" — {company}" if company else ""
            story.append(Paragraph(f"{title_str}{company_str}", styles["JobTitle"]))
            if duration:
                story.append(Paragraph(duration, styles["JobDuration"]))

            for resp in _safe_list(job.get("responsibilities")):
                story.append(Paragraph(f"• {resp}", styles["Bullet"]))
            story.append(Spacer(1, 6))

    # ── Education ─────────────────────────────────────────────────────────────
       # ===================== EDUCATION =====================
    # Display education details
   
    education = _safe_list(resume.get("education"))
    if education:
        story.append(_section_header("Education", styles))
        for edu in education:
            degree = _safe_str(edu.get("degree"))
            inst = _safe_str(edu.get("institution"))
            year = _safe_str(edu.get("year"))
            gpa = _safe_str(edu.get("gpa"))

            edu_line = f"<b>{degree}</b>" if degree else ""
            if inst:
                edu_line += f" — {inst}"
            story.append(Paragraph(edu_line, styles["JobTitle"]))

            meta_parts = []
            if year:
                meta_parts.append(year)
            if gpa:
                meta_parts.append(f"GPA: {gpa}")
            if meta_parts:
                story.append(Paragraph("  |  ".join(meta_parts), styles["JobDuration"]))
            story.append(Spacer(1, 4))

    # ── Projects ──────────────────────────────────────────────────────────────
        # ===================== PROJECTS =====================
    # Display project details
    projects = _safe_list(resume.get("projects"))
    if projects:
        story.append(_section_header("Projects", styles))
        for proj in projects:
            name_p = _safe_str(proj.get("name"))
            desc = _safe_str(proj.get("description"))
            techs = _safe_list(proj.get("technologies"))

            if name_p:
                story.append(Paragraph(f"<b>{name_p}</b>", styles["JobTitle"]))
            if desc:
                story.append(Paragraph(f"• {desc}", styles["Bullet"]))
            if techs:
                story.append(Paragraph(f"<i>Technologies: {', '.join(techs)}</i>", styles["JobDuration"]))
            story.append(Spacer(1, 4))

    # ── Certifications ────────────────────────────────────────────────────────
       # ===================== CERTIFICATIONS =====================
    # Display certifications
    certs = _safe_list(resume.get("certifications"))
    if certs:
        story.append(_section_header("Certifications", styles))
        for cert in certs:
            story.append(Paragraph(f"• {cert}", styles["Bullet"]))
        story.append(Spacer(1, 6))
    # ===================== FINAL BUILD =====================
    # Generate and save the PDF
    doc.build(story)

# ===================== SECTION HEADER =====================
# Creates section title with underline
def _section_header(title: str, styles: dict):
    return KeepTogether([
        Paragraph(title.upper(), styles["SectionHeader"]),
        HRFlowable(width="100%", thickness=0.8, color=ACCENT_BLUE, spaceAfter=4),
    ])

# ===================== STYLE DEFINITIONS =====================
# Define fonts, sizes, colors for different sections
def _build_styles() -> dict:
    base = getSampleStyleSheet()

    return {
        "Name": ParagraphStyle(
            "Name",
            fontSize=26,
            leading=32,
            fontName="Helvetica-Bold",
            textColor=DARK_NAVY,
            alignment=TA_CENTER,
            spaceAfter=16,
        ),
        "Contact": ParagraphStyle(
            "Contact",
            fontSize=10,
            leading=14,
            fontName="Helvetica",
            textColor=MID_GRAY,
            alignment=TA_CENTER,
            wordWrap='CJK',
        ),
        "SectionHeader": ParagraphStyle(
            "SectionHeader",
            fontSize=11,
            fontName="Helvetica-Bold",
            textColor=ACCENT_BLUE,
            spaceBefore=6,
            spaceAfter=2,
        ),
        "Body": ParagraphStyle(
            "Body",
            fontSize=9.5,
            fontName="Helvetica",
            textColor=TEXT_BLACK,
            leading=14,
        ),
        "Bullet": ParagraphStyle(
            "Bullet",
            fontSize=9,
            fontName="Helvetica",
            textColor=TEXT_BLACK,
            leftIndent=10,
            leading=13,
            spaceAfter=2,
        ),
        "Skills": ParagraphStyle(
            "Skills",
            fontSize=9,
            fontName="Helvetica",
            textColor=TEXT_BLACK,
            leading=14,
        ),
        "JobTitle": ParagraphStyle(
            "JobTitle",
            fontSize=10,
            fontName="Helvetica-Bold",
            textColor=DARK_NAVY,
            spaceBefore=4,
            spaceAfter=1,
        ),
        "JobDuration": ParagraphStyle(
            "JobDuration",
            fontSize=8.5,
            fontName="Helvetica-Oblique",
            textColor=MID_GRAY,
            spaceAfter=2,
        ),
    }

"""
======================== PDF GENERATOR FLOW ========================

This module converts the optimized resume JSON into a
professionally formatted PDF document.

-------------------------- SIMPLE FLOW --------------------------

1. The system receives:
   - Optimized resume (preferred)
   - or fallback to parsed resume

2. It generates a unique file name using a session ID
   and ensures the output directory exists

3. It calls a PDF builder function to construct the document

4. Inside the PDF builder:
   - A PDF document is created with A4 size and margins
   - Styles (fonts, colors, spacing) are defined

5. The resume content is added section by section:
   - Name (header)
   - Contact details (email, phone, etc.)
   - Key qualifications
   - Professional summary
   - Technical skills
   - Work experience (with bullet points)
   - Education
   - Projects
   - Certifications

6. Each section is formatted using:
   - headings
   - bullet points
   - spacing
   - consistent styling

7. The full content (story) is compiled and
   the final PDF is generated and saved

8. The system returns:
   → pdf_path (location of generated file)

9. If any error occurs:
   - error message is stored
   - pipeline moves to error handling

-------------------------- KEY IDEA -----------------------------

Structured JSON → Styled PDF

This step:
✔ converts data into a professional document
✔ delivers final output to the user
✔ completes the entire pipeline

=> This is the final step where user gets the resume

===============================================================
"""