# SupportOps

**AI-assisted ticket triage for IT service desks**

SupportOps turns an incoming support request into a first-pass assessment for a technician. It suggests a queue and priority, summarizes the issue, surfaces a troubleshooting guide and prepares a reply for review. The technician can check the evidence, correct the routing and decide whether the case needs escalation.

I built this lab to explore two practical questions. How much does matching similar incidents improve routing over explicit rules? What should the service desk do when a model is unavailable or makes a bad recommendation?

[Offline demo](demo/SupportOps.html) · [Run the full service](docs/setup.md) · [Architecture](docs/architecture.md) · [Evaluation](docs/evaluation.md) · [Technician case notes](docs/cases.md)

## Inside a ticket

> **New phone**
>
> Authenticator prompts repeat since I changed phones.

The local router finds a similar sign-in issue even though the employee never says “MFA” or “account access.” Open [case 4105](demo/cases.json) to see the input and expected outcome.

| What the technician sees | How it informs the next step |
|---|---|
| **Help Desk · Access request · Medium** | Start with sign-in verification. A phone change alone doesn't establish an outage or justify resetting MFA. |
| **Closest case** · Authenticator prompts repeating on a new phone | The matching words explain why the case reached this queue. They don't establish who initiated the prompts. |
| **KB-MFA-001** · Verify a sign-in challenge | Verify identity through an approved channel and check sign-in results and method registration. |
| **Decision still open** | Ask whether the user initiated the prompts. Escalate unfamiliar activity for security review. |

The last row is a technician decision. [Read the proposed user reply and handoff](docs/cases.md#sign-in-after-replacing-a-phone). This exercise uses fictional data and does not query a live tenant.

## What the service does

| Stage | Implementation | Operational purpose |
|---|---|---|
| Intake | [React form](frontend/src/pages/NewTicket.jsx), [FastAPI routes](backend/routers/tickets.py) and [integration endpoints](backend/routers/ingest.py) | Record a request and queue work without waiting for a model response. |
| Triage | [Python worker](backend/services/ticket_processor.py) and [model adapter](backend/services/llm_service.py) | Store a summary, category, priority, suggested team, reasoning and draft reply against the ticket. |
| Investigation | [Guide retrieval](backend/services/technician_guidance.py) and [duplicate detection](backend/services/duplicate_detector.py) | Give the technician initial checks and flag possible repeats for review. |
| Follow-up | [Ticket detail](frontend/src/pages/TicketDetail.jsx) and [activity view](frontend/src/pages/ActivityWorkspace.jsx) | Review the recommendation, send a reply when mail is configured and inspect recorded events. |
| Operations | [Job queue](backend/services/job_queue.py) and [analytics](backend/routers/analytics.py) | Inspect processing health, recover interrupted jobs and track ticket trends. |

## Where AI fits

**With a language model configured**, the service retrieves one versioned guide by keyword match and supplies its checks alongside the ticket. It validates the structured response and preserves a critical priority detected by local rules. The guide identifier tells the reviewer which procedure was supplied. It cannot guarantee that the model followed it.

**Without a model, or after a provider failure**, whole-phrase rules handle recognizable incidents. If no rule matches, the router compares the request with 18 labeled examples using TF-IDF and cosine similarity. When the match is weak or ambiguous, it routes to general support. Local replies use a template.

**Account changes require a separate decision.** Model output cannot authorize a password reset or group change. The full service requires an authenticated technician request and a separate directory service. A rejected or uncertain result must stay visible for follow-up. [Inspect the approval tests](backend/tests/test_tickets_api.py).

## Did case matching help?

I ran the same 24 synthetic requests through three versions. A full match requires the expected category **and** priority on the same ticket.

| Routing method | Category | Priority | Both |
|---|---:|---:|---:|
| Original rules, recorded baseline | 13/24 | 19/24 | 12/24 |
| Revised rules alone | 16/24 | 23/24 | 16/24 |
| Revised rules with similar cases | **21/24** | **23/24** | **21/24** |

**Case matching corrected five categories and changed no priorities.** That distinction matters. Better urgency decisions came from the rule changes. One unresolved ticket still understates a branch outage, a more serious failure than choosing the wrong queue for a routine request.

These are development cases, some close to the labeled examples. They measure regression behavior on known inputs. They cannot establish accuracy on new tickets, language model quality or time saved. [Review every remaining error and the comparison method](docs/evaluation.md).

## Try it locally

**Browser replay** · [Download the standalone HTML](https://github.com/haiderr2004/AI-Ticketing-System/raw/d2f37fa1cbdd15dd64f25d4b8983c2fc1544c50b/demo/SupportOps.html) and open it locally. Select **Wrong queue** to investigate why “across two teams” triggered a software classification. Correct the category to `email_calendar`, add a reason and export the review log before refreshing. This is a replay of saved outputs, separate from the React service.

**Live routing** · Use Python 3.11 or newer. The following commands require no additional packages, provider credentials or database. If you already have the repository, run the Python commands from its root.

```bash
git clone --branch feature/supportops-review https://github.com/haiderr2004/AI-Ticketing-System.git
cd AI-Ticketing-System
python3 demo/compare.py
python3 demo/try_ticket.py
```

Enter “My tunnel disconnects every minute” and then “Everyone in the office lost VPN access.” Both should reach Infrastructure. Compare the evidence and urgency. Submit a blank line to exit.

**Full application** · Follow the [Linux setup](docs/setup.md) for the API, database, worker and optional model. Try the [worker interruption exercise](docs/architecture.md#worker-interruption-exercise) to see why intake and processing are separate.

## Engineering notes

| Question | Evidence |
|---|---|
| What happens when a dependency fails? | [Architecture and failure handling](docs/architecture.md) · [Worker recovery](docs/ticket-worker-operations.md) |
| How do I verify the implementation? | [Backend tests](backend/tests/) · [CI workflow](.github/workflows/ci.yml) · [Rebuild the evaluation](docs/evaluation.md) |
| How do I walk through the project? | [Guided labs](lessons/README.md) · [Demo script](docs/demo.md) · [Documentation index](docs/README.md) |

**Scope** · Personal lab using synthetic data. Keep the API isolated because some read and creation endpoints lack authentication. Mail, Slack, directory actions, embeddings and model inference require separate configuration. The offline exercises cannot contact employees or change accounts.
