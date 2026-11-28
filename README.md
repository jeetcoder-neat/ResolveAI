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

Open <http://127.0.0.1:8000/docs>. `GET /health` confirms the API is running. The chat route is a placeholder and returns a safe handoff message until model orchestration is implemented.

## Structure

- `src/resolveai/api.py`: FastAPI application and HTTP routes
- `src/resolveai/domain/`: typed domain contracts and initial service boundaries
- `src/resolveai/data/`: synthetic demo records
- `tests/`: starter API tests

## Scope

The initial skeleton does not implement persistence, authentication, model calls, retrieval, or real actions. Follow the PRD before adding those: enforce ownership and operator roles server-side, require operator approval for consequential actions, and make mutations idempotent.
