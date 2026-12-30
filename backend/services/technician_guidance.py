"""Deterministic, ticket-scoped guidance from an approved knowledge catalog.

This module deliberately has no provider client, directory client, or persistence
side effects. It receives one ticket at a time and returns a bounded projection
that a technician can verify against the cited article.
"""

from dataclasses import dataclass
from typing import Final, TYPE_CHECKING

from backend.services.routing import contains

if TYPE_CHECKING:
    from backend.models.ticket import Ticket


@dataclass(frozen=True)
class KnowledgeArticle:
    article_id: str
    title: str
    version: str
    keywords: tuple[str, ...]
    hypothesis: str
    checks: tuple[str, ...]


_CATALOG: Final[tuple[KnowledgeArticle, ...]] = (
    KnowledgeArticle("KB-ACCESS-001", "Restore account sign-in access", "1.0", ("sign in", "login", "log in", "cannot access"), "The account may require a basic access-state review.", ("Confirm the reported application and the time the issue began.", "Confirm the requester identity through the approved support process.", "Check the account state in MissionControl before proposing any action.")),
    KnowledgeArticle("KB-ACCESS-002", "Handle password reset requests", "1.0", ("password", "reset credentials", "forgot password"), "A password reset may be appropriate after identity verification.", ("Confirm identity using the approved verification procedure.", "Confirm the exact account identifier with the requester.", "Use the human-approved Directory action only after reviewing the proposal.")),
    KnowledgeArticle("KB-ACCESS-003", "Resolve account lockouts", "1.0", ("locked", "lockout", "too many attempts"), "Repeated failed attempts may have locked the account.", ("Confirm the lockout symptom and affected service.", "Check for a known stale saved credential or connected device.", "Review account status before considering an unlock workflow.")),
    KnowledgeArticle("KB-ACCESS-004", "Investigate account expiry", "1.0", ("expired", "expiry", "expiration"), "The account or a related entitlement may have expired.", ("Confirm the exact access error and when it started.", "Review the account expiry status in MissionControl.", "Escalate entitlement changes to the authorized owner when required.")),
    KnowledgeArticle("KB-ACCESS-005", "Investigate disabled accounts", "1.0", ("disabled", "deactivated", "inactive account"), "The account may be disabled by policy or an authorized workflow.", ("Confirm the requester identity and employment or access status.", "Review the account state and the associated ticket history.", "Escalate re-enablement decisions to the authorized owner.")),
    KnowledgeArticle("KB-GROUP-001", "Process group access requests", "1.0", ("group", "permission", "access request", "membership"), "The request may require an approved group-membership change.", ("Confirm the business purpose and approving owner.", "Confirm the exact approved group through MissionControl.", "Use the human-approved Directory action only after scope review.")),
    KnowledgeArticle("KB-MAIL-001", "Troubleshoot mail client access", "1.0", ("outlook", "email", "mailbox"), "The issue may be client configuration, service availability, or account access.", ("Confirm whether web mail and the desktop client fail in the same way.", "Record the exact error and affected device.", "Check service status before changing account settings.")),
    KnowledgeArticle("KB-NET-001", "Isolate remote connectivity failures", "1.0",
        ("vpn", "dns", "tunnel", "wireless", "resolve"),
        "The fault could involve remote connectivity or name resolution.",
        ("Confirm who is affected and whether local connectivity works.",
         "Check tunnel state and the configured DNS resolver.",
         "Compare a known internal name with the approved service address.")),
    KnowledgeArticle("KB-PRINT-001", "Check the print path", "1.0",
        ("printer", "printing", "paper", "pages", "tray"),
        "A device or queue problem may be blocking output.",
        ("Confirm the affected queue and scope.", "Check consumables and device status.",
         "Test one page after the original fault clears.")),
    KnowledgeArticle("KB-INFRA-001", "Triage a shared service outage", "1.0",
        ("server down", "outage", "snapshots", "database"),
        "There may be a service interruption requiring incident coordination.",
        ("Check impact across users and locations.", "Compare monitoring with an independent service check.",
         "Notify the incident owner with the timeline before making changes.")),
    KnowledgeArticle("KB-MFA-001", "Verify a sign-in challenge", "1.0",
        ("authenticator", "mfa", "verification codes"),
        "A method change may explain sign-in trouble.",
        ("Verify identity through an approved channel.", "Check sign-in results and method registration.",
         "Escalate unexpected prompts. Never ask for an authentication code.")),
    KnowledgeArticle("KB-ESC-001", "Escalate insufficiently evidenced incidents", "1.0", ("security", "suspicious", "incident", "urgent"), "The available ticket evidence is insufficient for a safe automated recommendation.", ("Preserve the reported facts and avoid destructive troubleshooting.", "Confirm the impact scope and the on-call escalation path.", "Escalate using the incident process when a security or service risk is indicated.")),
)


def retrieve(searchable: str) -> KnowledgeArticle:
    if any(contains(searchable, w) for w in ("phishing", "suspicious", "ransomware", "malware", "hacked", "breach", "unexpected prompts", "unsolicited mfa")):
        return _CATALOG[-1]
    scored = [
        (sum(contains(searchable, keyword) for keyword in article.keywords), article)
        for article in _CATALOG
    ]
    score, article = max(scored, key=lambda item: item[0])
    return article if score else _CATALOG[-1]


def build_ticket_guidance(ticket: "Ticket") -> dict[str, object]:
    """Return a bounded guidance projection without echoing ticket content."""
    article = retrieve(f"{ticket.title} {ticket.description}")
    category = ticket.category.replace("_", " ") if ticket.category else "unclassified"
    evidence_status = "supported" if article.article_id != "KB-ESC-001" else "insufficient"
    citation = {"article_id": article.article_id, "title": article.title, "version": article.version}
    return {
        "ticket_id": ticket.id,
        "evidence_status": evidence_status,
        "observations": [f"Ticket category is {category}.", "Guidance is based on the ticket currently being viewed."],
        "hypotheses": [article.hypothesis],
        "recommended_checks": [
            {"step": check, "citation": citation}
            for check in article.checks
        ],
        "citations": [citation],
        "notice": "Guidance is advisory. Verify each check and retain human approval for Directory actions.",
    }
