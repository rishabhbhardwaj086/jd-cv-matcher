"""FastAPI backend.  Run:  uvicorn api:app --reload   (docs at http://localhost:8000/docs)"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from matcher import MatcherError, MatchResult, match

app = FastAPI(title="JD-CV Matcher API", version="1.0")


class MatchRequest(BaseModel):
    jd: str = Field(min_length=30, description="Job description text")
    cv: str = Field(min_length=30, description="CV / resume text")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/match", response_model=MatchResult)
def match_endpoint(req: MatchRequest):
    try:
        return match(req.jd, req.cv)
    except MatcherError as e:
        raise HTTPException(status_code=502, detail=str(e))
