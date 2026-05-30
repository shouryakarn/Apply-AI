# ===================== IMPORTS =====================
# Import required libraries:
# - os → access environment variables
# - genai → Gemini AI client
# - dotenv → load API key from .env file
import os
from google import genai
from dotenv import load_dotenv

# ===================== LOAD ENV =====================
# Load API key from .env file

load_dotenv()

# ===================== CREATE CLIENT =====================
# Initialize Gemini client using API key
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

try:
    # ===================== FETCH MODELS =====================
# Get list of available AI models
    models = client.models.list()
    # ===================== PRINT MODELS =====================
# Display all model names
    print("Available models:")
    for m in models:
        print(f"- {m.name}")
        # ===================== ERROR HANDLING =====================
# Catch errors like:
# - invalid API key
# - network issues
except Exception as e:
    print(f"Error: {e}")


"""
======================== LIST MODELS FLOW ========================

This script checks which AI models are available from the Gemini API.

-------------------------- SIMPLE FLOW --------------------------

1. Load the API key from the .env file

2. Create a Gemini client using the API key

3. Request the list of available models from the API

4. Loop through the models and print their names

5. If any error occurs (like invalid API key or network issue),
   catch it and print the error message

-------------------------- KEY IDEA -----------------------------

Connect to Gemini → fetch models → display names

=> Used to verify API connection and see available models

================================================================
"""