"""
analyzer.py
-----------
This file talks to the Google Gemini API. It sends the resume text
(and optionally a job description) and asks Gemini to return a
structured JSON evaluation of the resume.
"""

import os
import json
import re
from google import genai
from dotenv import load_dotenv

load_dotenv()


class AnalyzerError(Exception):
    """Raised when the Gemini API call fails or returns something unusable."""
    pass


MODEL_NAME = "gemini-flash-latest"


def get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise AnalyzerError(
            "Gemini API key not found. Please set GEMINI_API_KEY in your .env file."
        )

    return genai.Client(api_key=api_key)


def _extract_json(raw_text: str) -> dict:
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```json", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"^```", "", cleaned).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        raise AnalyzerError(
            "Gemini returned a response that could not be understood. Please try again."
        )


def build_prompt(resume_text: str, job_description: str = "") -> str:
    base_prompt = f"""
You are an AI resume analyzer. Analyze the following resume and return a
structured evaluation.

Resume:
{resume_text}

Provide:
1. Overall score out of 100
2. Technical skills (as a list)
3. Soft skills (as a list)
4. Strengths (as a list)
5. Weaknesses (as a list)
6. Missing or recommended skills (as a list)
7. ATS improvement suggestions (as a list)
8. Specific resume improvement recommendations (as a list)

Return ONLY valid JSON, with no extra text before or after it, using
exactly this structure:

{{
  "resume_score": <number 0-100>,
  "technical_skills": ["...", "..."],
  "soft_skills": ["...", "..."],
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "missing_skills": ["...", "..."],
  "ats_suggestions": ["...", "..."],
  "improvement_suggestions": ["...", "..."]
}}
"""

    if job_description and job_description.strip():
        base_prompt += f"""

Also compare the resume with the following job description and add these
extra fields to the SAME JSON object:

Job Description:
{job_description}

Extra fields to add to the JSON:
{{
  "job_match_score": <number 0-100>,
  "matching_skills": ["...", "..."],
  "job_missing_skills": ["...", "..."],
  "recommended_skills_to_add": ["...", "..."]
}}

Return one single combined JSON object containing ALL the fields above.
"""

    return base_prompt


def analyze_resume(resume_text: str, job_description: str = "") -> dict:
    client = get_client()
    prompt = build_prompt(resume_text, job_description)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        raw_text = response.text
    except Exception as e:
        raise AnalyzerError(
            f"Could not get a response from Gemini. Please check your API key "
            f"and internet connection. (Details: {e})"
        )

    if not raw_text:
        raise AnalyzerError("Gemini returned an empty response. Please try again.")

    result = _extract_json(raw_text)

    default_fields = {
        "resume_score": 0,
        "technical_skills": [],
        "soft_skills": [],
        "strengths": [],
        "weaknesses": [],
        "missing_skills": [],
        "ats_suggestions": [],
        "improvement_suggestions": [],
        "job_match_score": None,
        "matching_skills": [],
        "job_missing_skills": [],
        "recommended_skills_to_add": [],
    }
    for key, default_value in default_fields.items():
        result.setdefault(key, default_value)

    return result