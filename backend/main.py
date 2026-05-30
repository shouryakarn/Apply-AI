# ===================== IMPORTS =====================
# Import required modules:
# - os → file/folder handling
# - asynccontextmanager → manage app lifecycle
# - FastAPI → main web framework
# - CORS → allow frontend requests
# - StaticFiles → serve PDF files

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
# Import database setup
from database import engine, Base
# Import API router
from routers.resume_router import router as resume_router

# ===================== OUTPUT FOLDER =====================
# Ensure folder exists to store generated PDFs
os.makedirs("generated_pdfs", exist_ok=True)


# ===================== APP LIFECYCLE =====================
# Runs when app starts and stops
@asynccontextmanager
async def lifespan(app: FastAPI):
     # On startup: create database tables
    Base.metadata.create_all(bind=engine)
    print("[ResumeAI] Backend started.")
    yield
      # On shutdown
    print("[ResumeAI] Backend shutting down.")

# ===================== FASTAPI APP =====================
# Initialize FastAPI application with metadata
app = FastAPI(
    title="ResumeAI API",
    description="Agentic AI resume optimizer powered by LangGraph + Gemini",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
# ===================== CORS =====================
# Allow frontend (React etc.) to call backend APIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static PDF files ──────────────────────────────────────────────────────────
# ===================== STATIC FILES =====================
# Serve generated PDF files through URL
app.mount(
    "/generated_pdfs",
    StaticFiles(directory="generated_pdfs"),
    name="generated_pdfs",
)

# ── Routers ───────────────────────────────────────────────────────────────────
# ===================== ROUTERS =====================
# Attach API routes to app
app.include_router(resume_router, prefix="/api")


# ===================== HEALTH CHECK =====================
# Simple API to check if backend is running

@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "ResumeAI", "version": "1.0.0"}

# ===================== RUN SERVER =====================
# Start FastAPI app using Uvicorn server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

"""
======================== MAIN APP FLOW ========================

This file is the entry point of the ResumeAI backend.
It sets up the FastAPI server, database, routes, and configurations.

-------------------------- SIMPLE FLOW --------------------------

1. The system starts by:
   - importing required modules
   - loading database and API routes

2. It ensures the output folder (generated_pdfs) exists
   so PDF files can be stored safely

3. During app startup:
   - database tables are created (if not already present)
   - startup message is printed

4. A FastAPI app is created with:
   - title, description, and version
   - lifespan function for startup/shutdown handling

5. CORS is enabled to allow frontend (React, etc.)
   to communicate with the backend

6. Static files are configured:
   - generated PDFs can be accessed via URL

7. API routes are included:
   - all endpoints are available under /api

8. A health check endpoint is provided:
   - used to verify if backend is running

9. The app runs using Uvicorn server:
   - listens on localhost:8000
   - reload enabled for development

-------------------------- KEY IDEA -----------------------------

Backend setup + server initialization

This file:
✔ starts the backend server
✔ connects all components (API, DB, routes)
✔ enables frontend communication

=> It is the starting point of the entire system

================================================================
"""