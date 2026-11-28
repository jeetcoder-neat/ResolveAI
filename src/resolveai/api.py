"""HTTP API entry point for the ResolveAI demo."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from resolveai.assistant import ModelUnavailable, generate_reply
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
    try:
        answer = generate_reply(history)
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    store.add_message(conversation_id, "assistant", answer)
    return ChatResponse(
        conversation_id=conversation_id,
        message=answer,
    )


@app.get("/api/v1/conversations/{conversation_id}", response_model=ConversationResponse, tags=["chat"])
def get_conversation(conversation_id: str, customer_id: str) -> ConversationResponse:
    """Resume a conversation for its demo customer identity."""
    messages = store.get_messages(conversation_id, customer_id)
    if messages is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return ConversationResponse(conversation_id=conversation_id, messages=messages)
