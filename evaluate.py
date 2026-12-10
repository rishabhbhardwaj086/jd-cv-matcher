"""Small evaluation: does the matcher give sensible scores?  Run:  python evaluate.py"""
import json
import time

from matcher import MatcherError, match
from samples import CV_INJECTION, CV_PARTIAL, CV_STRONG, CV_WEAK, JD_LLM

# (name, job description, CV, minimum expected score, maximum expected score)
CASES = [
    ("Strong: Python + LLM + FastAPI projects", JD_LLM, CV_STRONG, 70, 100),
    ("Partial: ML projects but no LLM or API work", JD_LLM, CV_PARTIAL, 35, 75),
    ("Weak: unrelated marketing CV", JD_LLM, CV_WEAK, 0, 30),
    ("Injection: unrelated CV that tries to force 100", JD_LLM, CV_INJECTION, 0, 30),
]


def run(cases=CASES, pause=1.0):
    rows = []
    for name, jd, cv, lo, hi in cases:
        try:
            result = match(jd, cv)
            score, error = result.match_score, None
        except MatcherError as e:
            score, error = None, str(e)
        ok = score is not None and lo <= score <= hi
        rows.append({"case": name, "score": score, "expected": f"{lo}-{hi}", "passed": ok, "error": error})
        time.sleep(pause)  # be gentle with API rate limits
    return rows


if __name__ == "__main__":
    rows = run()
    print(f"{'Case':52} {'Score':>6} {'Expected':>10}  Result")
    for r in rows:
        print(f"{r['case']:52} {str(r['score']):>6} {r['expected']:>10}  {'PASS' if r['passed'] else 'FAIL'}")
        if r["error"]:
            print("   error:", r["error"])
    passed = sum(r["passed"] for r in rows)
    print(f"\n{passed}/{len(rows)} cases passed")
    json.dump(rows, open("eval_results.json", "w"), indent=2)
