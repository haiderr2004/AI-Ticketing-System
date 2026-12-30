"""Isolate the effect of case matching on the offline development set."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from backend.services import routing


def predict(rows):
    results = []
    for title, body, *_ in rows:
        text = f"{title} {body}"
        category, _, _ = routing.classify(text)
        results.append((category, routing.priority(text, category)))
    return results


def report():
    rows = json.loads((HERE / "cases.json").read_text())
    old = json.loads((HERE / "baseline.json").read_text())
    if not rows or [r[:2] for r in old] != [r[:2] for r in rows]:
        raise ValueError("Missing cases or mismatched baseline")
    expected = [tuple(r[2:]) for r in rows]
    with patch.object(routing, "nearest", return_value=None):
        rules = predict(rows)
    combined = predict(rows)
    print(f"{len(rows)} synthetic development tickets | No language model")
    print("Version                      Category  Priority  Both")
    for name, predictions in [("Original (recorded)", [tuple(r[2:]) for r in old]),
                              ("Revised rules only", rules),
                              ("Revised rules + TF-IDF", combined)]:
        pairs = list(zip(predictions, expected, strict=True))
        category = sum(p[0] == e[0] for p, e in pairs)
        priority = sum(p[1] == e[1] for p, e in pairs)
        both = sum(p == e for p, e in pairs)
        print(f"{name:28} {category:8} {priority:9} {both:5}")
    print("\nChanged by case matching or still incorrect")
    for number, (before, after, reference) in enumerate(zip(rules, combined, expected, strict=True), 4101):
        if before != after or after != reference:
            print(f"{number}: {'/'.join(before)} -> {'/'.join(after)} | expected {'/'.join(reference)}")


if __name__ == "__main__":
    report()
