# ===================== IMPORTS =====================
# Import required libraries:
# - os → access environment variables
# - genai → Gemini AI client
# - dotenv → load API key from .env file
import os
from google import genai
from dotenv import load_dotenv
# ===================== TEST FUNCTION =====================
# Function to check if Gemini API key is working
def test_key():
        # ===================== LOAD ENV =====================
    # Load API key from .env file
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
        # ===================== VALIDATE KEY =====================
    # Check if API key is missing or incorrect
    if not api_key or api_key == "your_gemini_api_key_here":
        print("❌ Error: GEMINI_API_KEY is not set correctly in .env")
        return
    # ===================== PRINT KEY =====================
    # Print partial key (for debugging, not full key)

    print(f"Testing Gemini API Key: {api_key[:8]}...{api_key[-4:]}")
    
    try:
        # ===================== CREATE CLIENT =====================
    # Initialize Gemini client
        client = genai.Client(api_key=api_key)
         # ===================== TEST API CALL =====================
    # Send simple request to check if API works
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents="Say 'API Key is working!'"
        )
            # ===================== SUCCESS =====================
    # Print response from Gemini
        print(f"✅ Success! Response: {response.text.strip()}")
            # ===================== ERROR HANDLING =====================
    # Catch API errors (invalid key, network issues, etc.)

    except Exception as e:
        print(f"❌ API Request Failed: {str(e)}")
# ===================== RUN SCRIPT =====================
# Run test when file is executed directly

if __name__ == "__main__":
    test_key()

"""
======================== GEMINI API TEST FLOW ========================

This script checks whether the Gemini API key is correctly set up
and working by making a simple test request.

-------------------------- SIMPLE FLOW --------------------------

1. Load the API key from the .env file

2. Check if the API key is:
   - missing
   - or still set to default placeholder
   → if invalid, show error and stop

3. If valid:
   - print part of the API key (for confirmation)

4. Create a Gemini client using the API key

5. Send a simple test request to the model:
   - "Say 'API Key is working!'"

6. If request succeeds:
   - print success message and model response

7. If request fails:
   - catch the error
   - print error message

8. The script runs automatically when executed directly

-------------------------- KEY IDEA -----------------------------

API Key Verification

This script:
✔ checks API connection
✔ ensures configuration is correct
✔ helps debug setup issues

=> Used before running the main project

================================================================
"""