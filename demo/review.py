"""Build a portable replay of the ticket worker's routing decisions."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from backend.services.routing import classify, nearest, priority
from backend.services.technician_guidance import retrieve

CASES = json.loads((HERE / "cases.json").read_text())
ORIGINAL = json.loads((HERE / "baseline.json").read_text())


def review(number, case):
    title, description, expected_category, expected_priority = case
    text = f"{title} {description}"
    category, team, evidence = classify(text)
    level = priority(text, category)
    article = retrieve(text)
    match = nearest(text) if evidence and evidence[0].startswith("nearest case") else None
    baseline = ORIGINAL[number]
    assert baseline[:2] == case[:2], "Baseline and case order differ"
    return dict(id=4101+number, title=title, body=description, team=team, category=category,
                priority=level, evidence=evidence, similar=match[2] if match else None,
                score=round(match[0], 2) if match else None, guide=article.article_id,
                version=article.version, guideTitle=article.title, checks=article.checks,
                hypothesis=article.hypothesis, before=baseline[2:], expected=case[2:],
                correct=[category,level]==case[2:])


def make_rows():
    return [review(i, case) for i, case in enumerate(CASES)]


def attach_model(rows):
    # The model is opt-in. It gets the synthetic cases only, never the answer key.
    from backend.services.llm_service import run_triage, llm_client
    if not llm_client:
        raise SystemExit("Configure the authorized provider first. No requests sent.")
    for row in rows:
        result = run_triage(row["title"], row["body"], "")
        if not result.reasoning.startswith("Model suggestion |"):
            row["model"] = None
            continue
        row["model"] = dict(category=result.category.value, priority=result.priority.value,
                            summary=result.summary, reply=result.draft_reply)


def build(rows, path):
    data = json.dumps(rows, ensure_ascii=True).replace("<", r"\u003c")
    source = (HERE/"review.template.html").read_text(encoding="utf8")
    path.write_text(source.replace("/*CASES*/[]",data), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", action="store_true", help="Opt in to 24 synthetic model requests")
    args = parser.parse_args()
    rows = make_rows()
    for key in ["category","priority","both"]:
        def outcome(r, before):
            pair = r["before"] if before else [r["category"], r["priority"]]
            if key == "both":
                return pair == r["expected"]
            pos = int(key=="priority")
            return pair[pos] == r["expected"][pos]
        print(key, *(sum(outcome(r, b) for r in rows) for b in [True,False]), "of", len(rows))
    print("Review disagreements:",[r["id"] for r in rows if not r["correct"]])
    if args.model:
        import os
        if not all(os.getenv(key) for key in ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL")):
            raise SystemExit("Explicit provider URL, model ID and key are required in the environment.")
        attach_model(rows)
        print("Valid model responses:", sum(bool(r["model"]) for r in rows))
    build(rows, HERE / ("private-model.html" if args.model else "SupportOps.html"))
