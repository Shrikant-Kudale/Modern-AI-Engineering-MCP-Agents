"""Latency and token-budget calculator. Prices come from budget.json (illustrative)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Tier:
    name: str
    input_per_mtok: float
    cached_per_mtok: float
    output_per_mtok: float
    ttft_ms: float
    tokens_per_second: float

    def cost(self, input_tokens: int, output_tokens: int, cached_tokens: int = 0) -> float:
        if cached_tokens > input_tokens:
            raise ValueError("cached_tokens cannot exceed input_tokens")
        uncached = input_tokens - cached_tokens
        return (uncached * self.input_per_mtok + cached_tokens * self.cached_per_mtok
                + output_tokens * self.output_per_mtok) / 1_000_000

    def latency_ms(self, output_tokens: int) -> float:
        return self.ttft_ms + 1000 * output_tokens / self.tokens_per_second


def load_tiers(path: Path) -> tuple[dict[str, Tier], dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    tiers = {name: Tier(name=name, **spec) for name, spec in raw["tiers"].items()}
    return tiers, raw["budget"]


def cascade(small: Tier, large: Tier, p_escalate: float, tokens_in: int, tokens_out: int) -> dict:
    if not 0 <= p_escalate <= 1:
        raise ValueError("p_escalate must be in [0, 1]")
    return {
        "expected_cost_usd": small.cost(tokens_in, tokens_out)
        + p_escalate * large.cost(tokens_in, tokens_out),
        "expected_latency_ms": small.latency_ms(tokens_out)
        + p_escalate * large.latency_ms(tokens_out),
    }


if __name__ == "__main__":
    tiers, budget = load_tiers(Path(__file__).with_name("budget.json"))
    for p in (0.05, 0.2, 0.5):
        result = cascade(tiers["small"], tiers["large"], p, 4000, 400)
        ok = (result["expected_cost_usd"] <= budget["max_cost_usd"]
              and result["expected_latency_ms"] <= budget["max_latency_ms"])
        print(f"escalate={p:.0%} {result} within_budget={ok}")
