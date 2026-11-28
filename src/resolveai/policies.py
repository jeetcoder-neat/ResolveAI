"""Tiny, inspectable Markdown policy retriever for the learning demo."""

import re
from dataclasses import dataclass
from pathlib import Path

POLICY_DIR = Path(__file__).parent / "data" / "policies"
STOP_WORDS = {
    "a", "an", "and", "are", "can", "do", "does", "for", "how", "i", "in", "is",
    "it", "me", "my", "of", "on", "or", "the", "to", "we", "what", "when", "with",
    "you", "your",
}


@dataclass(frozen=True)
class PolicyPassage:
    title: str
    section: str
    text: str

    @property
    def citation(self) -> str:
        return f"{self.title} — {self.section}"


def _tokens(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if token not in STOP_WORDS}


def load_policy_passages(directory: Path = POLICY_DIR) -> list[PolicyPassage]:
    """Split policy Markdown into heading-led passages with stable citations."""
    passages: list[PolicyPassage] = []
    for path in sorted(directory.glob("*.md")):
        title = path.stem.replace("_", " ").replace("-", " ").title()
        section = "Overview"
        body: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                if body:
                    passages.append(PolicyPassage(title, section, "\n".join(body).strip()))
                    body = []
                section = line.lstrip("# ").strip() or "Overview"
            elif line.strip():
                body.append(line.strip())
        if body:
            passages.append(PolicyPassage(title, section, "\n".join(body).strip()))
    return passages


def retrieve_policy(query: str, limit: int = 3) -> list[PolicyPassage]:
    """Rank sections by query-token overlap; deliberately simple for M2."""
    query_tokens = _tokens(query)
    if not query_tokens:
        return []
    scored: list[tuple[int, PolicyPassage]] = []
    for passage in load_policy_passages():
        passage_tokens = _tokens(f"{passage.section} {passage.text}")
        score = len(query_tokens & passage_tokens)
        if score:
            scored.append((score, passage))
    scored.sort(key=lambda item: (-item[0], item[1].title, item[1].section))
    return [passage for _, passage in scored[:limit]]
