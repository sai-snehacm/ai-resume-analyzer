import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Read API key
genai.configure(api_key=os.getenv("GENAI_API_KEY"))

# Use latest lightweight model
model = genai.GenerativeModel("gemini-2.5-flash-lite")

def analyze_resume(resume_text, job_description):
    prompt = f"""
You are an AI Resume Analyzer.

Compare the given resume with the job description carefully.

Resume:
{resume_text}

Job Description:
{job_description}

Give output in clean format:

1. Resume Score out of 100
2. Matching Skills
3. Missing Skills
4. Improvement Suggestions
5. Final Recommendation (Selected / Needs Improvement)
"""

    try:
        response = model.generate_content(prompt)
        return response.text

    except Exception as e:
        return f"Error: {str(e)}"