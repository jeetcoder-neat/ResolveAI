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

This demo identity is only an ownership partition for local learning; it is not authentication. Do not use real customer data. The M2 policy knowledge base is a few Markdown files in `src/resolveai/data/policies/`. The retriever splits on headings and ranks sections using keyword overlap, so it is easy to inspect but will miss paraphrases; semantic retrieval can be a later learning step. Answers include candidate source sections in the `sources` response field. If nothing matches, the app hands off rather than asking the model to guess. The assistant still has no order access or business actions. The API key must remain in your shell environment and must not be committed.

## Structure

- `src/resolveai/api.py`: FastAPI application and HTTP routes
- `src/resolveai/assistant.py`: small model-call boundary
- `src/resolveai/store.py`: local SQLite conversation persistence
- `src/resolveai/policies.py`: heading-based policy retrieval
- `src/resolveai/data/policies/`: synthetic merchant policy documents
- `src/resolveai/domain/`: typed domain contracts and initial service boundaries
- `src/resolveai/data/`: synthetic demo records
- `tests/`: starter API tests

## Scope

M1 and M2 implement local conversation persistence, a single model call, and simple policy retrieval. The demo does not implement real authentication or business actions. Follow the PRD before adding those: enforce ownership and operator roles server-side, require operator approval for consequential actions, and make mutations idempotent.
