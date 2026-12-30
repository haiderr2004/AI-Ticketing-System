"""Offline ticket routing shared by the worker and the reproducible review demo."""
import math
import re
from collections import Counter
from functools import lru_cache

CATEGORY_RULES = (
    (("phishing", "malware", "ransomware", "virus", "breach", "hacked", "suspicious email", "suspicious link", "security incident", "unexpected prompts", "unsolicited mfa"), "security", "Security Team"),
    (("password", "reset password", "mfa", "two factor", "locked out", "cannot log in", "can't log in", "login", "log in", "sign in", "account locked", "access denied", "permissions", "no access"), "access_request", "Help Desk"),
    (("print", "printer", "printing", "scanner", "scanning", "scan", "copier", "fax", "toner", "ink cartridge", "paper jam"), "printing", "Help Desk"),
    (("email", "outlook", "calendar", "meeting invite", "teams meeting", "office 365", "o365", "mail", "inbox", "mailbox", "exchange", "send email", "receive email"), "email_calendar", "Help Desk"),
    (("computer", "pc", "desktop", "laptop", "not turning on", "won't turn on", "won't start", "black screen", "blue screen", "bsod", "monitor", "keyboard", "mouse", "screen", "display", "headset", "webcam", "device", "hardware", "battery", "charger", "overheating", "slow computer", "freezing", "frozen"), "hardware", "Help Desk"),
    (("software", "install", "uninstall", "application", "app", "update", "upgrade", "licence", "license", "word", "excel", "powerpoint", "adobe", "chrome", "browser", "teams", "zoom", "program", "crashing", "crash", "error", "not loading", "not opening", "won't open", "bug", "broken", "exception"), "software", "Application Support"),
    (("vpn", "wifi", "wi-fi", "internet", "network", "connectivity", "no connection", "can't connect", "connection dropped", "firewall", "dns", "ip address", "ethernet", "bandwidth", "slow internet", "remote access"), "networking", "Infrastructure Team"),
    (("server", "outage", "down", "database", "sql", "backup", "data centre", "data center", "virtual machine", "vm", "cloud", "storage", "latency", "performance issue", "data issue", "report query"), "infrastructure", "Infrastructure Team"),
    (("feature", "enhancement", "improvement", "new feature", "would like", "request", "suggestion"), "feature_request", "Application Support"),
)


# Fictional previously resolved cases. Classification uses the closest example
# only when no explicit routing rule fires and the match clears both gates.
EXAMPLES = {
    "networking": ("tunnel disconnects every minute remote session", "wireless drops whenever roaming between floors", "names resolve only on site"),
    "printing": ("paper stuck in tray again", "pages coming out blank", "queue paused and jobs stuck"),
    "access_request": ("authenticator prompts repeat on new phone", "credentials rejected after changing phone", "verification codes missing after replacing phone"),
    "email_calendar": ("messages bouncing back from recipients", "appointments missing after sync", "messages delayed in outbox"),
    "hardware": ("dock loses both external displays", "battery drains despite power cable", "keys repeating while typing"),
    "infrastructure": ("scheduled snapshots failing overnight", "nightly snapshots missed recovery window", "virtual hosts unreachable across branches"),
}
TEAMS = {category: team for _, category, team in CATEGORY_RULES}
CRITICAL = ("critical", "outage", "server down", "everyone", "all users", "whole office",
            "security breach", "ransomware", "hacked", "entire company", "business down")
HIGH = ("urgent", "cannot", "can't", "unable", "not working", "won't turn on", "won't start",
        "black screen", "blue screen", "bsod", "locked out", "no internet", "no access",
        "down", "broken", "not turning on", "stopped working", "phishing", "suspicious link")
LOW = ("how do i", "question", "minor", "suggestion", "would like", "enhancement")


def contains(text, term):
    return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text.casefold()) is not None


def words(text):
    stop = {"the", "and", "for", "this", "from", "after", "with", "only", "every", "when", "again"}
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in stop}


@lru_cache(maxsize=1)
def index():
    rows = [(category, example, words(example)) for category, examples in EXAMPLES.items() for example in examples]
    counts = Counter(word for _, _, terms in rows for word in terms)
    weights = {w: (1 + math.log((len(rows)+1)/(n+1))) ** 2 for w, n in counts.items()}
    return rows, weights


def nearest(text):
    """Cosine similarity with binary term frequency and smoothed IDF."""
    rows, weights = index()
    query = words(text) & weights.keys()
    mass = sum(weights[w] for w in sorted(query))
    scores = {}
    for category, example, terms in rows:
        common = sorted(terms & query)
        if len(common) < 2:
            continue
        score = sum(weights[w] for w in common) / math.sqrt(mass * sum(weights[w] for w in sorted(terms)))
        if score > scores.get(category, (0,))[0]:
            scores[category] = (score, category, example, common)
    ranked = sorted(scores.values(), reverse=True)
    if not ranked or ranked[0][0] < 0.55 or (len(ranked) > 1 and ranked[0][0]-ranked[1][0] < 0.20):
        return None
    return ranked[0]


def classify(text):
    ranked = [([w for w in keywords if contains(text, w)], category, team)
              for keywords, category, team in CATEGORY_RULES]
    matches, category, team = max(ranked, key=lambda entry: len(entry[0]))
    if ranked[0][0]:  # Security indicators outrank routine keywords.
        matches, category, team = ranked[0]
    if matches:
        return category, team, matches
    hit = nearest(text)
    if hit:
        score, category, _, shared = hit
        return category, TEAMS[category], [f"nearest case {score:.2f} via " + " + ".join(shared)]
    return "support", "Help Desk", []


def priority(text, category):
    if any(contains(text, w) for w in CRITICAL):
        return "critical"
    if any(contains(text, w) for w in HIGH) or category == "security":
        return "high"
    if category == "feature_request" or any(contains(text, w) for w in LOW):
        return "low"
    return "medium"
