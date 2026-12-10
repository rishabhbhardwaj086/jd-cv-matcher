"""Streamlit UI.  Run:  streamlit run app.py"""
import os

import requests
import streamlit as st

# Streamlit Cloud keeps secrets in st.secrets; copy them to environment variables
try:
    for _k in ("GEMINI_API_KEY", "GEMINI_MODEL", "API_URL"):
        if _k in st.secrets:
            os.environ.setdefault(_k, str(st.secrets[_k]))
except Exception:
    pass  # no secrets file locally, .env is used instead

from matcher import MatcherError, MatchResult, match  # noqa: E402
from samples import SAMPLE_CV, SAMPLE_JD  # noqa: E402

st.set_page_config(page_title="JD-CV Matcher", page_icon="🎯", layout="wide")
st.title("🎯 JD-CV Matcher")
st.caption("Paste a job description and your CV. An LLM scores the match and suggests how to improve your CV.")


def read_upload(file) -> str:
    if file is None:
        return ""
    if file.name.lower().endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(file).pages)
    return file.read().decode("utf-8", errors="ignore")


def run_match(jd: str, cv: str) -> MatchResult:
    """Use the FastAPI backend if API_URL is set, otherwise call the matcher directly."""
    api_url = os.getenv("API_URL")
    if not api_url:
        return match(jd, cv)
    try:
        r = requests.post(f"{api_url.rstrip('/')}/match", json={"jd": jd, "cv": cv}, timeout=90)
    except requests.RequestException as e:
        raise MatcherError(f"Could not reach the API at {api_url}: {e}")
    if r.status_code != 200:
        raise MatcherError(f"API error {r.status_code}: {r.text[:300]}")
    return MatchResult(**r.json())


def load_sample():
    st.session_state.jd_text = SAMPLE_JD
    st.session_state.cv_text = SAMPLE_CV


st.button("Load sample JD and CV", on_click=load_sample)

c1, c2 = st.columns(2)
with c1:
    st.subheader("Job description")
    st.text_area("Paste the job description", key="jd_text", height=300, label_visibility="collapsed")
    jd_file = st.file_uploader("...or upload JD (PDF / TXT)", type=["pdf", "txt"], key="jd_file")
with c2:
    st.subheader("Your CV")
    st.text_area("Paste your CV text", key="cv_text", height=300, label_visibility="collapsed")
    cv_file = st.file_uploader("...or upload CV (PDF / TXT)", type=["pdf", "txt"], key="cv_file")

jd = read_upload(jd_file) or st.session_state.get("jd_text", "")
cv = read_upload(cv_file) or st.session_state.get("cv_text", "")

if st.button("Analyze match", type="primary"):
    if len(jd.strip()) < 30 or len(cv.strip()) < 30:
        st.warning("Please provide both a job description and a CV (at least a few lines each).")
    else:
        with st.spinner("Analyzing with the LLM..."):
            try:
                res = run_match(jd, cv)
            except MatcherError as e:
                st.error(str(e))
                st.stop()

        st.divider()
        m1, m2 = st.columns([1, 3])
        m1.metric("Match score", f"{res.match_score} / 100")
        m2.progress(res.match_score / 100)
        box = st.success if res.match_score >= 75 else st.warning if res.match_score >= 50 else st.error
        box(f"**{res.verdict}.** {res.summary}")

        a, b = st.columns(2)
        with a:
            st.subheader("✅ Matched skills")
            for s in res.matched_skills:
                st.markdown(f"- {s}")
        with b:
            st.subheader("❌ Missing skills")
            for s in res.missing_skills:
                st.markdown(f"- {s}")
        st.subheader("💡 Suggestions to improve your CV")
        for s in res.suggestions:
            st.markdown(f"- {s}")
        with st.expander("Raw JSON response"):
            st.json(res.model_dump())
