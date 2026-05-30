# ===================== IMPORTS =====================
# Import required libraries:
# - os → access environment variables
# - genai → Gemini AI client
# - dotenv → load API key from .env file
import os
from google import genai
from dotenv import load_dotenv
# ===================== LOAD ENV =====================
# Load environment variables from .env file

load_dotenv()
# ===================== CREATE CLIENT =====================
# Initialize Gemini client using API key
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

try:
    # ===================== TEST MODEL =====================
# Send a simple request to Gemini model
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Hello"
    )
    # ===================== SUCCESS =====================
# Print response from model
    print(f"Success: {response.text}")
    # ===================== ERROR HANDLING =====================
# Catch errors like:
# - invalid API key
# - network issues
# - model issues
except Exception as e:
    print(f"Error: {e}")

"""
======================== GEMINI MODEL TEST FLOW ========================

This script checks whether the Gemini model is working properly
by sending a simple request and printing the response.

-------------------------- SIMPLE FLOW --------------------------

1. Load the API key from the .env file

2. Create a Gemini client using the API key

3. Send a simple input ("Hello") to the model

4. If the model responds successfully:
   - print the response

5. If any error occurs (API key issue, network problem, etc.):
   - catch the error
   - print the error message

-------------------------- KEY IDEA -----------------------------

Test if model is responding correctly

This script:
✔ verifies model connectivity
✔ confirms API is working
✔ helps debug issues

=> Used as a quick test before running the main project

================================================================
"""