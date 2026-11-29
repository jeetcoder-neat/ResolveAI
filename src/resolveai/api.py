"""HTTP API entry point for the ResolveAI demo."""

import re

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from resolveai.assistant import ModelUnavailable, generate_reply
from resolveai.policies import PolicyPassage, retrieve_policy
from resolveai.orders import lookup_orders
from resolveai.store import ConversationStore

app = FastAPI(title="ResolveAI", version="0.1.0")
store = ConversationStore()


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
        handoff = "I couldn’t find a supporting policy passage for that question. Please contact support."
        store.add_message(conversation_id, "assistant", handoff)
        return ChatResponse(
            conversation_id=conversation_id,
            message=handoff,
            status="handoff",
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
