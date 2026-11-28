"""HTTP API entry point for the ResolveAI demo."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="ResolveAI", version="0.1.0")


class ChatRequest(BaseModel):
    customer_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    status: str = "handoff"


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "resolveai"}


@app.post("/api/v1/chat", response_model=ChatResponse, tags=["chat"])
def chat(request: ChatRequest) -> ChatResponse:
    """Safe placeholder until authenticated conversations and orchestration exist."""
    return ChatResponse(
        conversation_id="demo-conversation",
        message="I can’t verify that request yet. Please contact a support operator.",
    )
