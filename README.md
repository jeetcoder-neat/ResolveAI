# ResolveAI

ResolveAI is a local demo of an AI support platform for a small e-commerce merchant. This repository starts with the API and domain boundaries for the PRD; it uses synthetic data and does not connect to real commerce systems.

## Quick start

Requirements: Python 3.11+

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn resolveai.api:app --reload
```

Set `OPENAI_API_KEY` in your shell before starting the app. Optionally set `OPENAI_MODEL`; it defaults to `gpt-4o-mini`. The app uses SQLite at `resolveai.sqlite3` in the current directory; override this with `RESOLVEAI_DB_PATH`.

Open <http://127.0.0.1:8000/docs>. `GET /health` confirms the API is running. `POST /api/v1/chat` creates a conversation, or continues one when `conversation_id` is supplied. `GET /api/v1/conversations/{conversation_id}?customer_id=cus_demo_001` returns its history. Use a stable demo `customer_id` such as `cus_demo_001` while learning.

This demo identity is only an ownership partition for local learning; it is not authentication. Do not use real customer data. The M2 policy knowledge base is a few Markdown files in `src/resolveai/data/policies/`. The retriever splits on headings and ranks sections using keyword overlap, so it is easy to inspect but will miss paraphrases; semantic retrieval can be a later learning step. Answers include candidate source sections in the `sources` response field. If nothing matches, the app hands off rather than asking the model to guess.

M3 adds a read-only simulated order lookup. Try `Where is my order ord_demo_1001?` with `customer_id` set to `cus_demo_001`; the response includes a `tool_events` entry. `ord_demo_1002` belongs to `cus_demo_002`, so looking it up as `cus_demo_001` returns no order. This customer ID remains a demo selector, not real authentication. The API key must remain in your shell environment and must not be committed. The assistant has no business actions.

M4 routes refund/cancellation/return requests to a human approval queue and unsupported policy questions to an escalation queue. The demo operator endpoints are unauthenticated; approval only changes the simulated queue item state. M5 adds request IDs and content-free request logs. Follow [DEMO.md](DEMO.md) for the walkthrough and manual evaluation scenarios.

## Structure

- `src/resolveai/api.py`: FastAPI application and HTTP routes
- `src/resolveai/assistant.py`: small model-call boundary
- `src/resolveai/store.py`: local SQLite conversation persistence
- `src/resolveai/policies.py`: heading-based policy retrieval
- `src/resolveai/orders.py`: customer-scoped read-only order lookup
- `src/resolveai/data/policies/`: synthetic merchant policy documents
- `src/resolveai/domain/`: typed domain contracts and initial service boundaries
- `src/resolveai/data/`: synthetic demo records
- `tests/`: starter API tests

## Scope

This is a local learning demo, not production software. It does not implement real authentication, authenticated operator roles, or real business actions. Do not expose it publicly or use real customer data.
