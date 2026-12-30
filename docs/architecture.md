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

