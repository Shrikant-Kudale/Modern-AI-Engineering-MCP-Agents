"""Minimal compound AI system: router -> retriever -> generator -> verifier."""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Callable

CORPUS = {
    "kb-1": "VPN resets are handled in the identity portal under Security.",
    "kb-2": "Priority 1 incidents require an on-call page within 5 minutes.",
    "kb-3": "Laptop refresh requests are approved by the cost centre owner.",
}


@dataclass
class RunState:
    query: str
    tier: str = "small"
    passages: list[tuple[str, str]] = field(default_factory=list)
    draft: str = ""
    verified: bool = False
    escalations: int = 0
    telemetry: list[dict] = field(default_factory=list)


Stage = Callable[[RunState], RunState]


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def router(state: RunState) -> RunState:
    hard = {"why", "analyse", "analyze", "compare", "root", "cause"}
    state.tier = "large" if words(state.query) & hard else "small"
    return state


def retriever(state: RunState) -> RunState:
    q = words(state.query)
    scored = sorted(((len(q & words(t)), k, t) for k, t in CORPUS.items()), reverse=True)
    state.passages = [(k, t) for score, k, t in scored[:2] if score > 0]
    return state


def generator(state: RunState) -> RunState:
    """Extractive stand-in for a model call, so the pipeline needs no API key."""
    if not state.passages:
        state.draft = "I could not find this in the knowledge base."
    else:
        key, text = state.passages[0]
        state.draft = f"{text} [{key}]"
    return state


def verifier(state: RunState) -> RunState:
    cited = re.findall(r"\[(kb-\d+)\]", state.draft)
    available = {k for k, _ in state.passages}
    state.verified = bool(cited) and set(cited) <= available
    return state


def timed(name: str, stage: Stage, state: RunState) -> RunState:
    start = time.perf_counter()
    state = stage(state)
    state.telemetry.append({"stage": name, "ms": round((time.perf_counter() - start) * 1000, 3)})
    return state


def run(query: str) -> RunState:
    state = timed("router", router, RunState(query=query))
    for name, stage in (("retriever", retriever), ("generator", generator), ("verifier", verifier)):
        state = timed(name, stage, state)
    if not state.verified and state.tier == "small" and state.escalations < 1:
        state.escalations += 1
        state.tier = "large"
        state = timed("generator", generator, state)
        state = timed("verifier", verifier, state)
    if not state.verified:
        state.draft = "Unable to give a grounded answer; routing to a human."
    return state


if __name__ == "__main__":
    for question in ("How do I reset my VPN?", "What is the weather on Mars?"):
        result = run(question)
        print(question, "->", result.draft, f"(tier={result.tier})")
