"""Live, offline ticket analysis. No persistence, credentials or network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.services.routing import classify, priority, nearest
from backend.services.technician_guidance import retrieve


def main():
    print("SupportOps | Local inference | Fictional requests only")
    while True:
        text = input("\nTicket (blank to exit): ").strip()
        if not text:
            return
        if len(text) > 1000:
            print("Please use a short description (1000 characters maximum).")
            continue
        category, team, signals = classify(text)
        print(f"{category} | {priority(text, category)} | {team}")
        print("Evidence:", ", ".join(signals) or "insufficient context, manual review")
        if signals and signals[0].startswith("nearest case"):
            print("Closest example:", nearest(text)[2])
        article = retrieve(text)
        print(f"{article.article_id} v{article.version} | {article.title}")
        for step in article.checks:
            print(" *", step)
        print("Review required. No action taken.")


if __name__ == "__main__":
    main()
