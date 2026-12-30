"""Run the repository's real no-key triage logic with fictional requests."""
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def offline_service():
    """Stand in for installed dependencies. No database, credentials or AI provider."""
    class Labels:
        def __call__(self, value):
            return getattr(self, value)

        def __getattr__(self, name):
            label = SimpleNamespace(value=name)
            setattr(self, name, label)
            return label

    substitutes = {
        "openai": SimpleNamespace(OpenAI=type(None)),
        "backend.core.config": SimpleNamespace(
            get_settings=lambda: SimpleNamespace(LLM_API_KEY="")
        ),
        "backend.models.schemas": SimpleNamespace(
            TriageResult=SimpleNamespace, DirectoryActionProposal=SimpleNamespace
        ),
        "backend.models.ticket": SimpleNamespace(
            TicketCategory=Labels(), TicketPriority=Labels()
        ),
    }
    with patch.dict(sys.modules, substitutes):
        return runpy.run_path(str(ROOT / "backend/services/llm_service.py"))


def main():
    service = offline_service()
    run_triage = service["run_triage"]
    tickets = [
        ("VPN access", "How do I connect to the VPN next week?"),
        ("VPN access", "Everyone in the office lost VPN access."),
        ("Download guide", "How do I download the new starter guide?"),
    ]

    for title, description in tickets:
        print(f"\n{title} | {description}")
        result = run_triage(title, description, "alex@example.invalid")
        print("Category:", result.category.value)
        print("Priority:", result.priority.value)
        print("Suggested team:", result.suggested_assignee)
        print("Explanation:", result.reasoning)


if __name__ == "__main__":
    main()
