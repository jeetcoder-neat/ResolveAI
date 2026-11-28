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

This demo identity is only an ownership partition for local learning; it is not authentication. Do not use real customer data. The assistant has no policy or order tools in M1 and is instructed to say so rather than invent answers. The API key must remain in your shell environment and must not be committed.

## Structure

- `src/resolveai/api.py`: FastAPI application and HTTP routes
- `src/resolveai/assistant.py`: small model-call boundary
- `src/resolveai/store.py`: local SQLite conversation persistence
- `src/resolveai/domain/`: typed domain contracts and initial service boundaries
- `src/resolveai/data/`: synthetic demo records
- `tests/`: starter API tests

## Scope

M1 implements local persistence and a single model call. It does not implement real authentication, retrieval, or business actions. Follow the PRD before adding those: enforce ownership and operator roles server-side, require operator approval for consequential actions, and make mutations idempotent.
