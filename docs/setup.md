# Linux setup and model integration

## Quick path

Open demo/SupportOps.html in a browser. Run `python3 demo/try_ticket.py` from the repository root for live local inference. No secrets, network, Docker, directory service or cloud subscription required.

## Full application in an isolated lab

Use a clean checkout, Python 3.11, Node 20 and an isolated environment. Use synthetic data only. Keep external connectors disabled. The following assumes no existing .env or integration credentials. Reserve terminal 1 for the API.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
export DATABASE_URL=sqlite:///./demo-local.db
export LLM_API_KEY='' EMBEDDINGS_ENABLED=false
python -m alembic -c backend/alembic.ini upgrade head
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In terminal 2, activate the same environment and use the same database path. Start one worker only for SQLite.

```bash
source .venv/bin/activate
export DATABASE_URL=sqlite:///./demo-local.db
export LLM_API_KEY='' EMBEDDINGS_ENABLED=false
python -m backend.worker
```

In terminal 3, verify health and submit a synthetic ticket. Replace 1 in the last command with the returned ID. Check the result again after processing.

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/tickets/ -H 'Content-Type: application/json' -d '{"title":"Remote sessions fail","description":"The tunnel disconnects every minute on my home connection."}'
curl -fsS http://127.0.0.1:8000/tickets/1
```

Expect networking, medium priority, Infrastructure Team and a populated completion timestamp. To demonstrate recovery, pause the worker before submission, observe the pending ticket, restart and recheck. Use Ctrl+C to stop the API and worker. Back up any database you value before migrating. See the [worker runbook](ticket-worker-operations.md).

For frontend development, run `cd frontend`, `npm ci`, `npm test` and `npm run build`. The full interface relies on separate Directory Service configuration for authenticated features. Do not bypass access controls. The portable replay is self-contained.

## Optional OpenAI-compatible provider, including Qwen

Confirm permission, server software, private base URL ending in /v1, exact served model ID and authentication requirements with the operator. Use an authorized local endpoint or a protected private connection. Do not expose a home inference service publicly. Never send real support data. An installed model name alone does not establish compatibility.

Use a fresh shell with the Python environment activated. Enter the server values at the prompts. Use only an operator-approved token or non-secret local placeholder if the server explicitly allows that. The client needs a non-empty value. Do not enter a cloud API key for a local endpoint.

```bash
read -r -p 'Approved API base URL: ' LLM_BASE_URL
read -r -p 'Served model ID: ' LLM_MODEL
read -rs -p 'Local API token: ' LLM_API_KEY
echo
export LLM_BASE_URL LLM_MODEL LLM_API_KEY
export LLM_TIMEOUT_SECONDS=60 LLM_MAX_RETRIES=0
python demo/review.py --model
unset LLM_API_KEY LLM_BASE_URL LLM_MODEL
```

This opts into up to 24 synthetic calls. Cost and speed depend on the operator. Open demo/private-model.html privately. Review returned text and compare the model path with the local path. Invalid responses use the fallback and are not credited as model matches. Output is excluded from Git. Do not publish provider responses without review. No live Qwen result has been verified.

If requests fail, check the server's documented chat completions support, model ID, URL and JSON output mode. A reasoning model may use the output budget before producing JSON. Avoid exposing sensitive diagnostics. [Ollama](https://docs.ollama.com/api/openai-chat-completions) and [LM Studio](https://lmstudio.ai/docs/developer/openai-compat) offer compatible endpoints on supported configurations.
