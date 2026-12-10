**Live demo:** https://jd-cv-matcher-rishabh.streamlit.app
![Result](screenshotsresult.png)

# JD-CV Matcher

An LLM-powered tool that compares a CV with a job description. It returns a match score (0-100), matched and missing skills, and concrete suggestions to improve the CV.

**Stack:** Python, Gemini API, FastAPI, Streamlit, Pydantic

## How it works
1. The Streamlit app (or any API client) sends the job description and CV text.
2. `matcher.py` builds a prompt with a scoring rubric and asks Gemini for a **JSON-only** answer (temperature 0 for consistent scores).
3. The answer is parsed and validated with Pydantic. If the JSON is invalid, the call is retried once.
4. The verdict is recomputed from the score in code, so it can never contradict the score.
5. The UI shows the score, skill gaps and suggestions.

Prompt-injection guard: the CV and JD are passed inside tags and the system prompt tells the model to treat them as data. `evaluate.py` includes a test with a CV that tries to force a score of 100.

## Project structure
| File | Purpose |
|---|---|
| `matcher.py` | Prompt, Gemini call, JSON parsing and validation |
| `api.py` | FastAPI backend: `POST /match`, `GET /health` |
| `app.py` | Streamlit UI (paste text or upload PDF / TXT) |
| `samples.py` | Sample JD and CVs |
| `evaluate.py` | Evaluation on 4 sample cases with expected score ranges |

## Setup
```
python -m venv venv
venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # Mac/Linux: cp .env.example .env
```
Open `.env` and add your `GEMINI_API_KEY`. Set `GEMINI_MODEL` to the model name that worked in your Gemini account.

## Run
**Streamlit only (simplest):**
```
python -m streamlit run app.py
```
**With the FastAPI backend (two terminals):**
```
python -m uvicorn api:app --reload                      # terminal 1, docs at http://localhost:8000/docs
set API_URL=http://localhost:8000                        # terminal 2 (Mac/Linux: export API_URL=...)
python -m streamlit run app.py
```
**Evaluation:**
```
python evaluate.py
```

## API example
```
curl -X POST http://localhost:8000/match -H "Content-Type: application/json" \
  -d '{"jd": "<job description text>", "cv": "<cv text>"}'
```

## Deployment (Streamlit Community Cloud)
Push the repo to GitHub, create the app from `app.py`, and add `GEMINI_API_KEY` (and `GEMINI_MODEL`) under the app's Secrets. The cloud demo calls Gemini directly because it runs only the Streamlit process. The FastAPI service is for local use or for hosting separately.

## Limitations
- Scores come from an LLM, so they are an aid and not an exact measure.
- Only the text of the CV is read, so scanned PDFs without selectable text will not work.
- Very long documents are truncated to 15,000 characters each.
