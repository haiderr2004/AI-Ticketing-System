# Ticket processing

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

- **Service operations.** [Queue](../backend/services/job_queue.py) and [worker](../backend/services/ticket_processor.py) separate intake from processing. Pending jobs survive restarts. See [recovery procedures](ticket-worker-operations.md).
- **Local inference.** [Routing](../backend/services/routing.py) uses phrase boundaries, impact rules and a small TF-IDF nearest-neighbour classifier that can defer an uncertain case.
- **Optional generative AI.** [Guide retrieval](../backend/services/technician_guidance.py) supplies a versioned procedure to the [model adapter](../backend/services/llm_service.py). The provider returns a structured draft. Parsing does not establish correctness.
- **Human oversight.** A model cannot supply the directory action target. The application derives eligible proposals separately. Actual directory execution requires a separate authorized service and technician approval. The offline demo cannot execute actions.


## Worker interruption exercise

Use the isolated SQLite setup in [setup.md](setup.md), with integrations disabled. This exercise tests durability separately from prediction quality.

1. Start the API and stop the worker with Ctrl+C. Submit the sample ticket in the setup guide once. Record the returned ID.
2. Read that ticket through the API. Expect an existing ticket with no completion timestamp. A successful submission only confirms intake.
3. Restart the worker against the same database. Read the same ID again. Check that the completion timestamp, category and priority are populated.
4. If the ticket remains pending, check the database path in both terminals and the worker process before submitting another ticket. Use the authenticated processing health endpoint if configured.

The API stores the ticket and job in one transaction. The worker claims a job separately. A crash after a claim can leave a temporary lock. The [queue tests](../backend/tests/test_job_queue.py) cover stale locks and exhausted attempts. A durable queue alone cannot guarantee that an external notification is sent exactly once.

## Failure handling

| Failure | Expected behavior | What to verify |
|---|---|---|
| Provider unavailable or malformed reply | Switch to local triage | Look for the fallback reason, and keep this case out of model-only results. |
| Embedding or duplicate service fails | Continue processing | A missing duplicate flag may reflect a failed check. |
| Slack delivery fails | Preserve the committed result | Verify the ticket separately from the notification. |
| Directory service returns an uncertain result | Avoid marking the ticket resolved | Check the actual directory state before retrying. |

The offline review screen keeps edits in the browser session. Exporting JSON preserves a review record locally. It does not update the service database or retrain the classifier.
