# ===================== IMPORTS =====================
# Import SQLAlchemy tools:
# - create_engine → connects to database
# - declarative_base → base class for models
# - sessionmaker → creates DB sessions
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ===================== DATABASE URL =====================
# Define database location
# Using SQLite (local file-based database)
SQLALCHEMY_DATABASE_URL = "sqlite:///./resumeai.db"

# ===================== ENGINE =====================
# Create connection to database
# check_same_thread=False → allows multi-thread usage (needed for FastAPI)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# ===================== SESSION FACTORY =====================
# Create session generator for database operations
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ===================== BASE CLASS =====================
# Base class for all database models (tables)
Base = declarative_base()

# ===================== DATABASE DEPENDENCY =====================
# Provide database session to API endpoints
def get_db():
    db = SessionLocal()    # create new session
    try:
        yield db           # give session to endpoint
    finally:
        db.close()         # close session after request


"""
======================== DATABASE SETUP FLOW ========================

This file sets up the database connection and session management
for the ResumeAI backend using SQLAlchemy.

-------------------------- SIMPLE FLOW --------------------------

1. Define the database location:
   - Uses SQLite (local file: resumeai.db)

2. Create a database engine:
   - This connects the application to the database
   - Enables communication between backend and DB

3. Create a session factory (SessionLocal):
   - Used to create database sessions
   - Sessions are used to perform queries (read/write data)

4. Define a base class (Base):
   - All database models (tables) inherit from this
   - Helps SQLAlchemy map Python classes to database tables

5. Define get_db() function:
   - Creates a new database session for each API request
   - Provides the session to endpoints using dependency injection
   - Ensures the session is properly closed after use

-------------------------- KEY IDEA -----------------------------

Database connection + session management

Each API request:
✔ gets a fresh DB session
✔ performs operations (insert, read, update)
✔ closes the session safely

=> This ensures efficient and safe database usage

================================================================
"""