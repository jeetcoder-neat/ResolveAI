"""Minimal model adapter using the OpenAI Responses API and standard library."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ModelUnavailable(RuntimeError):
    pass


def generate_reply(history: list[dict[str, str]]) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ModelUnavailable("OPENAI_API_KEY is not configured")

    payload = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "instructions": (
            "You are ResolveAI, a demo e-commerce support assistant. Answer politely. "
            "You do not have access to orders or merchant policies yet; say so clearly. "
            "Do not invent facts or claim to take actions."
        ),
        "input": history,
    }
    request = Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read())
    except (HTTPError, URLError, TimeoutError) as exc:
        raise ModelUnavailable("The AI provider could not be reached") from exc

    for item in result.get("output", []):
        if item.get("type") == "message":
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    return content["text"]
    raise ModelUnavailable("The AI provider returned no text response")
