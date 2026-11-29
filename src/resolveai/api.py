"""HTTP API entry point for the ResolveAI demo."""

import re
import logging
import time
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi import Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from resolveai.assistant import ModelUnavailable, generate_reply
from resolveai.policies import PolicyPassage, retrieve_policy
from resolveai.orders import lookup_orders
from resolveai.store import ConversationStore

app = FastAPI(title="ResolveAI", version="0.1.0")
store = ConversationStore()
logger = logging.getLogger("resolveai.requests")


@app.middleware("http")
async def request_trace(request: Request, call_next) -> Response:
    trace_id = uuid4().hex[:12]
    started = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - started) * 1000
    response.headers["X-Request-ID"] = trace_id
    logger.info(
        "request_complete trace_id=%s method=%s path=%s status=%s elapsed_ms=%.1f",
        trace_id,
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


class ChatRequest(BaseModel):
    customer_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    status: str = "answered"
    sources: list[dict[str, str]] = Field(default_factory=list)
    tool_events: list[str] = Field(default_factory=list)


class ConversationResponse(BaseModel):
    conversation_id: str
    messages: list[dict[str, str]]


class SupportItemDecision(BaseModel):
    decision: str = Field(pattern="^(approve|reject)$")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "resolveai"}


@app.post("/api/v1/chat", response_model=ChatResponse, tags=["chat"])
def chat(request: ChatRequest) -> ChatResponse:
    """Create or continue a demo conversation and persist its messages."""
    conversation_id = request.conversation_id
    if conversation_id:
        history = store.get_messages(conversation_id, request.customer_id)
        if history is None:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation_id = store.create_conversation(request.customer_id)
        history = []

    store.add_message(conversation_id, "user", request.message)
    history.append({"role": "user", "content": request.message})

    order_id_match = re.search(r"\bord_[a-z0-9_]+\b", request.message, re.IGNORECASE)
    action_intent = re.search(r"\b(refund|cancel|return request)\b", request.message, re.I)
    if action_intent:
        item_id = store.create_support_item(
            conversation_id,
            request.customer_id,
            "action",
            f"Customer requested: {request.message}",
        )
        answer = f"I’ve sent this request to a support operator for approval (request {item_id})."
        store.add_message(conversation_id, "assistant", answer)
        return ChatResponse(
            conversation_id=conversation_id,
            message=answer,
            status="pending_approval",
            tool_events=["approval_requested"],
        )

    order_intent = bool(
        order_id_match
        or re.search(r"\b(order|tracking|shipment|delivery|package)\b", request.message, re.I)
    )
    if order_intent:
        orders = lookup_orders(
            request.customer_id,
            order_id_match.group(0) if order_id_match else None,
        )
        if not orders:
            answer = "I couldn’t find an order for this demo customer. Please check the order ID or contact support."
        else:
            summaries = []
            for order in orders:
                detail = f"{order.id} is {order.status}"
                if order.tracking_number:
                    detail += f" (tracking number: {order.tracking_number})"
                summaries.append(detail)
            answer = "Here’s the order information I found: " + "; ".join(summaries) + "."
        store.add_message(conversation_id, "assistant", answer)
        return ChatResponse(
            conversation_id=conversation_id,
            message=answer,
            status="answered" if orders else "handoff",
            tool_events=["order_lookup"],
        )

    passages: list[PolicyPassage] = retrieve_policy(request.message)
    if not passages:
        item_id = store.create_support_item(
            conversation_id, request.customer_id, "escalation", request.message
        )
        handoff = f"I couldn’t find a supporting policy passage. I’ve sent this to support (request {item_id})."
        store.add_message(conversation_id, "assistant", handoff)
        return ChatResponse(
            conversation_id=conversation_id,
            message=handoff,
            status="handoff",
            tool_events=["support_escalation_created"],
        )
    try:
        answer = generate_reply(
            history,
            policy_evidence=[
                {"citation": passage.citation, "text": passage.text} for passage in passages
            ],
        )
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    store.add_message(conversation_id, "assistant", answer)
    return ChatResponse(
        conversation_id=conversation_id,
        message=answer,
        sources=[{"title": passage.title, "section": passage.section} for passage in passages],
    )


@app.get("/api/v1/conversations/{conversation_id}", response_model=ConversationResponse, tags=["chat"])
def get_conversation(conversation_id: str, customer_id: str) -> ConversationResponse:
    """Resume a conversation for its demo customer identity."""
    messages = store.get_messages(conversation_id, customer_id)
    if messages is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return ConversationResponse(conversation_id=conversation_id, messages=messages)


@app.get("/api/v1/operator/queue", tags=["operator"])
def operator_queue() -> dict[str, list[dict[str, str]]]:
    """Demo operator queue. Production authentication and roles are out of scope."""
    return {"items": store.list_support_items()}


@app.post("/api/v1/operator/queue/{item_id}/decision", tags=["operator"])
def decide_support_item(item_id: str, request: SupportItemDecision) -> dict[str, object]:
    """Approve or reject a simulated support action; approval only marks it executed."""
    matching = next((item for item in store.list_support_items() if item["id"] == item_id), None)
    if matching is None:
        raise HTTPException(status_code=404, detail="Queue item not found")
    if request.decision == "approve" and matching["kind"] != "action":
        raise HTTPException(status_code=400, detail="Escalations cannot execute actions")
    status = "executed" if request.decision == "approve" else "rejected"
    item = store.resolve_support_item(item_id, status)
    if item is None:
        raise HTTPException(status_code=404, detail="Queue item not found")
    if item["status"] != status:
        raise HTTPException(status_code=409, detail="Queue item is already resolved")
    return {"item": item}
