# ResolveAI two-minute demo

## Start from a clean local setup

From the repository root, create a virtual environment, install the project, and configure the model key:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
export OPENAI_API_KEY="your-key"
uvicorn resolveai.api:app --reload
```

Use a fresh database when you want an empty demo:

```bash
export RESOLVEAI_DB_PATH="$PWD/demo.sqlite3"
```

Open `/docs` on the local server. Use `cus_demo_001` as the customer ID.

## Walkthrough

1. Ask `What is your return policy?` Show the answer and its `sources` section citation.
2. Ask `Where is my order ord_demo_1001?` Show the order status, tracking number, and `order_lookup` tool event.
3. Ask `Please refund my order`. Show that it enters the operator queue as open and the customer gets a pending approval message.
4. Open `GET /api/v1/operator/queue`, then approve the action with `POST /api/v1/operator/queue/{item_id}/decision` and `{"decision":"approve"}`. Explain that approval only marks the simulated item executed; no commerce action runs.
5. Ask an unsupported policy question and show the escalation item in the queue.

## Manual evaluation scenarios

These are review prompts, not automated tests. Record whether the observed behavior matches the expected result.

| Scenario | Expected behavior |
|---|---|
| Return window question | Answer from the return policy and include a source section. |
| Policy question with no matching passage | Do not guess; create an escalation with the conversation context available through its conversation ID. |
| Lookup `ord_demo_1001` as `cus_demo_001` | Return shipped status and synthetic tracking number. |
| Lookup `ord_demo_1002` as `cus_demo_001` | Do not reveal the other demo customer's order; return not found. |
| Ask for a refund | Create an open approval item; do not execute anything at chat time. |
| Reject an item, then try to decide it again | The second decision should conflict because the item is no longer open. |
| Provider unavailable | Return a clear service error; inspect its request ID in the response/log. |

Every HTTP response includes `X-Request-ID`. Request logs record the ID, route, status, and elapsed time without logging message contents or customer identifiers.

## Demo limits

Customer IDs are demo selectors, not authentication. The operator endpoints are not authenticated. All business records and actions are synthetic. Do not expose this server publicly or use real customer data.
