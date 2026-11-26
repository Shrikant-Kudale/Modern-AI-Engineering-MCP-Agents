"""Complexity router, guarded semantic cache and speculative-decoding estimate."""
from __future__ import annotations

import math
import re
import time
from collections import Counter
from dataclasses import dataclass
from typing import Callable

CUES = re.compile(r"\b(why|prove|compare|design|debug|analy[sz]e|trade-?off|step by step)\b", re.I)


def complexity(query: str) -> float:
    return min(1.0, len(query.split()) / 80 + 0.35 * len(CUES.findall(query))
               + (0.4 if "```" in query or "Traceback" in query else 0))


def route(query: str, threshold: float = 0.35) -> str:
    return "frontier" if complexity(query) >= threshold else "small"


def embed(text: str) -> Counter:
    return Counter(re.findall(r"[a-z]+", text.lower()))


def cosine(a: Counter, b: Counter) -> float:
    dot = sum(a[k] * b[k] for k in a.keys() & b.keys())
    return dot / (math.hypot(*a.values()) * math.hypot(*b.values())) if a and b else 0.0


@dataclass
class Entry:
    vector: Counter
    numbers: tuple
    answer: str
    expires: float


class SemanticCache:
    def __init__(self, threshold: float = 0.92, ttl_s: float = 3600, capacity: int = 1000) -> None:
        self.threshold, self.ttl, self.capacity = threshold, ttl_s, capacity
        self.data: dict[tuple[str, str], list[Entry]] = {}

    def get(self, scope: tuple[str, str], query: str) -> str | None:
        numbers, vector = tuple(re.findall(r"\d+", query)), embed(query)
        live = [e for e in self.data.get(scope, []) if e.expires > time.time()]
        self.data[scope] = live
        best = max((e for e in live if e.numbers == numbers),
                   key=lambda e: cosine(vector, e.vector), default=None)
        return best.answer if best and cosine(vector, best.vector) >= self.threshold else None

    def put(self, scope: tuple[str, str], query: str, answer: str) -> None:
        bucket = self.data.setdefault(scope, [])
        bucket.append(Entry(embed(query), tuple(re.findall(r"\d+", query)), answer, time.time() + self.ttl))
        del bucket[: max(0, len(bucket) - self.capacity)]


def speculative_tokens_per_pass(acceptance: float, k: int) -> float:
    if not 0 <= acceptance <= 1 or k < 0:
        raise ValueError("acceptance in [0,1] and k >= 0")
    return k + 1 if acceptance == 1 else (1 - acceptance ** (k + 1)) / (1 - acceptance)


def serve(tenant: str, query: str, cache: SemanticCache, models: dict[str, Callable[[str], str]]) -> dict:
    tier = route(query)
    scope = (tenant, tier)
    if (hit := cache.get(scope, query)) is not None:
        return {"answer": hit, "tier": tier, "cached": True}
    answer = models[tier](query)
    cache.put(scope, query, answer)
    return {"answer": answer, "tier": tier, "cached": False}


if __name__ == "__main__":
    store = SemanticCache()
    backends = {name: (lambda q, n=name: f"[{n}] answer") for name in ("small", "frontier")}
    for q in ("How do I reset my password?", "how do i reset my password", "Analyse why latency doubled and compare fixes"):
        print(serve("acme", q, store, backends))
    print(speculative_tokens_per_pass(0.7, 5))
