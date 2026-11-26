"""Corrective RAG with claim-level citation verification."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

STOP = {"the", "a", "an", "is", "are", "of", "to", "and", "in", "on", "for", "do", "i", "how", "what"}


@dataclass(frozen=True)
class Passage:
    id: str
    text: str


Retriever = Callable[[str], list[Passage]]
Generator = Callable[[str, list[Passage]], str]


def terms(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


def support(claim: str, evidence: str) -> float:
    c = terms(claim)
    if not c:
        return 0.0
    numbers = {t for t in c if t.isdigit()}
    if not numbers <= terms(evidence):
        return 0.0  # every number must appear in the evidence
    return len(c & terms(evidence)) / len(c)


def grade(query: str, passages: list[Passage], high: float = 0.6, low: float = 0.25) -> tuple[str, list[Passage]]:
    scored = [(support(query, p.text), p) for p in passages]
    best = max((s for s, _ in scored), default=0.0)
    verdict = "correct" if best >= high else "ambiguous" if best >= low else "incorrect"
    return verdict, [p for s, p in scored if s >= low]


def verify(draft: str, passages: list[Passage], threshold: float = 0.6) -> tuple[str, list[str]]:
    by_id = {p.id: p.text for p in passages}
    kept, dropped = [], []
    for sentence in re.split(r"(?<=[.!?\]])\s+(?=[A-Z])", draft.strip()):
        cited = re.findall(r"\[([\w-]+)\]", sentence)
        claim = re.sub(r"\[[\w-]+\]", "", sentence)
        ok = any(support(claim, by_id[c]) >= threshold for c in cited if c in by_id)
        (kept if ok else dropped).append(sentence)
    return " ".join(kept), dropped


def answer(query: str, retrieve: Retriever, fallback: Retriever, generate: Generator) -> dict:
    verdict, good = grade(query, retrieve(query))
    if verdict != "correct":
        extra = grade(query, fallback(query))[1]
        good = extra if verdict == "incorrect" else good + extra
    if not good:
        return {"verdict": verdict, "answer": "I don't have enough evidence to answer.", "dropped": []}
    text, dropped = verify(generate(query, good), good)
    return {"verdict": verdict, "answer": text or "I don't have enough evidence to answer.", "dropped": dropped}


if __name__ == "__main__":
    primary = lambda q: [Passage("p1", "Card disputes must be filed within 60 days of the statement date.")]
    backup = lambda q: []
    draft = lambda q, ps: ("Card disputes must be filed within 60 days of the statement date [p1]. "
                           "Fees are always refunded within 2 days [p1].")
    print(answer("How many days to file card disputes?", primary, backup, draft))
