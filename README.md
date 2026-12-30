# SupportOps

A service desk tool that suggests who should handle a ticket, how urgent it is and what to check first. A technician can review the reasoning and correct the suggestion.

[Download the offline demo](https://github.com/haiderr2004/AI-Ticketing-System/raw/d2f37fa1cbdd15dd64f25d4b8983c2fc1544c50b/demo/SupportOps.html) · [Read a sample investigation](docs/cases.md) · [See the test results](docs/evaluation.md) · [Set up the API](docs/setup.md)

## One VPN issue or an office outage?

| What the user reports | Suggested priority | First check |
|---|---|---|
| “How do I connect to the VPN next week?” | Low | Confirm the device and setup instructions. |
| “My tunnel disconnects every minute.” | Medium | Check whether the local connection also drops. |
| “Everyone in the office lost VPN access.” | Critical | Confirm the scope and check for an existing incident. |

All three go to the Infrastructure Team. The impact changes how quickly someone needs to respond.

## Try it

**In your browser** · Save [SupportOps.html](demo/SupportOps.html) using GitHub’s **Download raw file** button and open it locally. Select **Wrong queue**. The router read “across two teams” as a reference to Microsoft Teams. Check the original message, correct the category to `email_calendar` and export your review before refreshing. This is a replay of 24 synthetic tickets.

**In a terminal** · Enter a new fictional ticket and see the live decision. This path uses Python 3.11+ with no extra packages, model key or network access.

```bash
git clone --branch feature/supportops-review https://github.com/haiderr2004/AI-Ticketing-System.git
cd AI-Ticketing-System
python3 demo/try_ticket.py
```

Try “My tunnel disconnects every minute”. Look for the matching case, priority and guide `KB-NET-001`. Press Enter on an empty line to exit.

## What changed

A request to **download** a guide used to trigger a high-priority infrastructure ticket because a rule matched **down** inside the word. The revised router checks whole phrases, looks for similar tickets using TF-IDF when rules miss, and assesses urgency separately.

On the same 24 synthetic development tickets, **21 matched both expected category and priority, up from 12**. [Inspect the three remaining mistakes](docs/evaluation.md). These cases were used during development. The numbers say nothing about production accuracy or language model performance.

## Where to look

| Path | Contents |
|---|---|
| [demo/](demo/) | Offline review screen, interactive Python CLI and [test cases](demo/cases.json) |
| [backend/](backend/) | FastAPI, database migrations, [routing rules](backend/services/routing.py), worker and [tests](backend/tests/) |
| [frontend/](frontend/) | React application for the full service |
| [docs/](docs/README.md) | Setup, design, troubleshooting cases and recovery procedures |
| [lessons/](lessons/README.md) | Six exercises tracing a ticket through the system |
| [scripts/](scripts/) | Diagram generation and sample data utilities |

The full application can pass a troubleshooting guide to an optional language model for a structured draft. The offline demo never contacts a model, sends a message or changes an account. [Follow the processing flow](docs/architecture.md).

## Reproduce the comparison

From the repository root, rebuild the replay and run its checks. The last command uses Node.js 20+.

```bash
python3 demo/review.py
python3 -m unittest backend.tests.test_review_routing demo.test_replay
node --test demo/review.test.cjs
```

[Backend tests and frontend build](https://github.com/haiderr2004/AI-Ticketing-System/actions/workflows/ci.yml) · [Full lab setup](docs/setup.md)

**Lab use only.** Use fictional tickets and keep the API isolated. Some ticket endpoints lack authentication. Review all suggestions before acting.
