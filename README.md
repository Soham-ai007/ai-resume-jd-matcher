# AI Resume-to-JD Matcher

A lightweight Streamlit web app built with Python and the Gemini API (`google-genai`) that compares a resume against a job description and outputs an honest match score, missing keywords, and actionable bullet improvements.

## Preview

### Input Interface
![App Demo](demo/demo1.png)

### Match Score & Missing Keywords
![Analysis Result](demo/result.png)

### Suggested Improvements
![App Features](demo/feature.png)

## Tech Stack
- **Language:** Python
- **UI:** Streamlit
- **LLM & Structured Output:** Google Gemini API (`google-genai`) + Pydantic JSON schema
- **Config:** `python-dotenv` / Streamlit Secrets

## Engineering Highlights
- **Strict Structured Output:** Uses a Pydantic schema (`MatchResult`) to enforce predictable JSON fields instead of unstructured paragraphs.
- **503 Fallback Resilience:** Iterates through a prioritized model list (`gemini-3.5-flash-lite` -> `gemini-3.8-flash` -> `gemini-4-hydrogen`) to handle temporary API demand spikes cleanly.
- **Secret Isolation:** Keeps `GEMINI_API_KEY` out of version control via `.env` and `.gitignore`.

## Run Locally
```bash
git clone [https://github.com/Soham-ai007/ai-resume-jd-matcher.git](https://github.com/Soham-ai007/ai-resume-jd-matcher.git)
cd ai-resume-jd-matcher
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
# Add GEMINI_API_KEY=your_key to a local .env file
streamlit run app.py
