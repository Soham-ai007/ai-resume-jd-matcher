import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()


class MatchResult(BaseModel):
    match_score: int
    missing_keywords: list[str]
    bullet_improvements: list[str]
    honest_verdict: str


def get_api_key() -> str:
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
]


def analyze_resume(resume_text: str, jd_text: str) -> MatchResult:
    api_key = get_api_key()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Check your .env or Streamlit secrets.")

    client = genai.Client(api_key=api_key)
    prompt = f"""
    Compare the Resume against the Job Description below.
    Be strictly honest: never invent skills the candidate does not have.
    Return:
    - match_score: integer from 0 to 100
    - missing_keywords: up to 6 important skills missing from the resume
    - bullet_improvements: 3 concrete ways to tighten existing resume bullets
    - honest_verdict: 2-sentence direct assessment

    RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {jd_text}
    """

    last_error = None
    for model_name in MODELS:
        try:
            interaction = client.interactions.create(
                model=model_name,
                system_instruction="You are a direct, honest technical recruiter evaluating a fresher intern resume.",
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": MatchResult.model_json_schema(),
                },
            )
            return MatchResult.model_validate_json(interaction.output_text)
        except Exception as exc:
            last_error = exc
            if "503" in str(exc) or "service_unavailable" in str(exc).lower():
                continue
            raise

    raise RuntimeError(f"All fallback models are currently busy. Last error: {last_error}")


st.title("AI Resume-to-JD Matcher")
st.write("Paste a resume and a job description to get an honest match score and missing keywords.")

resume_input = st.text_area("Paste Resume Text", height=200)
jd_input = st.text_area("Paste Job Description", height=200)

if st.button("Analyze Match"):
    if not resume_input.strip() or not jd_input.strip():
        st.warning("Paste both your resume and a job description first.")
    else:
        try:
            with st.spinner("Analyzing with Gemini..."):
                result = analyze_resume(resume_input, jd_input)

            st.metric("Match Score", f"{result.match_score} / 100")
            st.subheader("Honest Verdict")
            st.write(result.honest_verdict)

            st.subheader("Missing Keywords")
            for keyword in result.missing_keywords:
                st.write(f"- {keyword}")

            st.subheader("Suggested Bullet Improvements")
            for tip in result.bullet_improvements:
                st.write(f"- {tip}")
        except Exception as exc:
            st.error(f"API Error: {exc}")