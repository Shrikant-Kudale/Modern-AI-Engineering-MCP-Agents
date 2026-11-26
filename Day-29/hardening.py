"""Token-bucket limits, fallback tiers and unit economics."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Callable


class TokenBucket:
    def __init__(self, rate_per_s: float, capacity: float, clock: Callable[[], float] = time.monotonic) -> None:
        self.rate, self.capacity, self.clock = rate_per_s, capacity, clock
        self.tokens, self.last, self.lock = capacity, clock(), threading.Lock()

    def allow(self, cost: float = 1) -> bool:
        with self.lock:
            now = self.clock()
            self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
            self.last = now
            if cost > self.tokens:
                return False
            self.tokens -= cost
            return True


@dataclass
class Tier:
    name: str
    call: Callable[[str], str]
    failures: int = 0
    open_until: float = 0.0


def with_fallback(tiers: list[Tier], query: str, threshold: int = 3, cooldown_s: float = 30) -> dict:
    for index, tier in enumerate(tiers):
        if tier.open_until > time.monotonic():
            continue
        try:
            answer = tier.call(query)
        except (TimeoutError, ConnectionError):
            tier.failures += 1
            if tier.failures >= threshold:
                tier.open_until = time.monotonic() + cooldown_s
            continue
        tier.failures = 0
        return {"answer": answer, "tier": tier.name, "degraded": index > 0}
    return {"answer": "We have queued this for a person.", "tier": "human_queue", "degraded": True}


def unit_economics(ledger: list[dict]) -> dict:
    spend = sum(r["cost_usd"] for r in ledger)
    resolved = sum(bool(r["resolved"]) for r in ledger)
    return {"requests": len(ledger), "spend_usd": round(spend, 4), "resolved": resolved,
            "cost_per_resolved_usd": round(spend / resolved, 4) if resolved else None}


def error_budget_remaining(target: float, requests: int, failures: int) -> float:
    allowed = (1 - target) * requests
    return 1 - failures / allowed if allowed else 0.0


if __name__ == "__main__":
    def down(_: str) -> str:
        raise TimeoutError

    print(with_fallback([Tier("primary", down), Tier("secondary", lambda q: "ok")], "help"))
    print(unit_economics([{"cost_usd": 0.02, "resolved": True}, {"cost_usd": 0.05, "resolved": False}]))
    print(error_budget_remaining(0.995, 100_000, 200))
