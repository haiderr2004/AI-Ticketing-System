# SupportOps | AI-assisted service desk

**Can a technician tell when the suggested queue is wrong?** A request to download a guide was marked high priority because the old router matched “down” inside “download”. This project turns that bug into a reproducible experiment in incident classification, knowledge retrieval and technician review.

[Open the demo file](demo/SupportOps.html) · [Evaluation and limitations](docs/evaluation.md) · [Recording walkthrough](docs/demo.md) · [Guided lab](lessons/README.md)

## Try it in 60 seconds

Open the demo file above on GitHub, select **Download raw file**, then open the downloaded HTML in your browser. No account, package install or model key is required. The standalone review desk replays actual local routing outputs generated from 24 synthetic tickets. It does not contact a server.

1. Compare **False alarm** and **Outage**. The same system should distinguish an ordinary question from a shared failure.
2. Select **Similar case**. Inspect the closest fictional case, its similarity and the versioned network runbook.
3. Choose **Wrong queue**. “Across two teams” was mistaken for the Teams application. Change the category to email_calendar, explain the correction and save. Export the review log as JSON before refreshing.
4. Open **Evaluation** to compare both versions. The reference labels are editable in the source dataset and do not train the classifier.

For a live prediction with your own fictional text, run this from the project root using Python 3.11 or newer.

```bash
python3 demo/try_ticket.py
```

Try “My tunnel disconnects every minute” and then “Everyone lost VPN access”. The first uses a nearest-neighbour classifier. The second uses explicit rules.

## Results on the development set

| Exact agreement with the reference | Original rules | Revised local router |
|---|---:|---:|
| Category | 13/24 | 21/24 |
| Priority | 19/24 | 23/24 |
| Both together | 12/24 | 21/24 |

These are synthetic regression examples used in development. They do not measure real-world accuracy, time savings or an LLM. See [the three disagreements](docs/evaluation.md) before interpreting the results.

## How it works

```mermaid
flowchart TD
  A[React form or ingestion] --> B[FastAPI validation]
  B --> C[Ticket and queued job]
  C --> D[Python worker]
  D --> E[Approved guide lookup]
  E --> F{Provider available?}
  F -->|Yes| G[LLM draft and schema checks]
  F -->|No| H[Rules and nearest case]
  G -->|Invalid or timeout| H
  G --> I[Stored recommendation]
  H --> I
  I --> J[Technician review]
  J --> K[Separate approval for directory actions]
```

- **Service operations.** [Queue](backend/services/job_queue.py) and [worker](backend/services/ticket_processor.py) separate intake from processing. Pending jobs survive restarts. See [recovery procedures](docs/ticket-worker-operations.md).
- **Local inference.** [Routing](backend/services/routing.py) uses phrase boundaries, impact rules and a small TF-IDF nearest-neighbour classifier that can defer an uncertain case.
- **Optional generative AI.** [Guide retrieval](backend/services/technician_guidance.py) supplies a versioned procedure to the [model adapter](backend/services/llm_service.py). The provider returns a structured draft. Parsing does not establish correctness.
- **Human oversight.** A model cannot supply the directory action target. The application derives eligible proposals separately. Actual directory execution requires a separate authorized service and technician approval. The offline demo cannot execute actions.

## Run and verify

See [Linux setup and optional local model](docs/setup.md). For the dependency-free local experiment:

```bash
python3 demo/review.py
python3 -m unittest backend.tests.test_review_routing demo.test_replay
node --test demo/review.test.cjs
```

Node is required only for the last command. The worker and API use additional packages. Run the full backend checks with `python -m pytest backend/tests` after installation. The offline demo and the React application are separate interfaces sharing Python routing logic. The replay does not test live database persistence or send notifications.

**Boundaries.** Lab software for fictional cases. Ticket reads and creation are not uniformly authenticated. Do not expose the application to the internet or use real employee data. The optional model, mail, Slack, embeddings and directory connectors require independent configuration. No live deployment or production performance is claimed.
