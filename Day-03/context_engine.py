"""Cache-friendly prompt assembly, compaction and cost-per-task modelling."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field


def approx_tokens(text: str) -> int:
    """Rough estimate (~4 characters per token). Use the model tokenizer in production."""
    return max(1, len(text) // 4)


@dataclass
class Context:
    system: str
    tools: list[dict]
    pinned: list[str] = field(default_factory=list)
    turns: list[str] = field(default_factory=list)
    summary: str = ""

    def prefix(self) -> str:
        tools = sorted(self.tools, key=lambda t: t["name"])
        return self.system + "\n" + json.dumps(tools, sort_keys=True, separators=(",", ":"))

    def prefix_hash(self) -> str:
        return hashlib.sha256(self.prefix().encode()).hexdigest()[:16]

    def render(self, query: str) -> str:
        parts = [self.prefix(), *self.pinned]
        if self.summary:
            parts.append("Earlier conversation: " + self.summary)
        parts.extend(self.turns)
        parts.append("User: " + query)
        return "\n".join(parts)

    def compact(self, budget_tokens: int, keep_recent: int = 4) -> None:
        if approx_tokens(self.render("")) <= budget_tokens or len(self.turns) <= keep_recent:
            return
        cut = len(self.turns) - keep_recent
        old, self.turns = self.turns[:cut], self.turns[cut:]
        gist = " | ".join(turn.split(".")[0][:80] for turn in old)
        self.summary = (self.summary + " | " + gist).strip(" |")[-1200:]


def cost_per_success(calls: int, in_tok: int, out_tok: int, hit_ratio: float,
                     success_rate: float, p_in: float = 3.0, p_cache: float = 0.3,
                     p_out: float = 15.0) -> float:
    if not 0 < success_rate <= 1 or not 0 <= hit_ratio <= 1:
        raise ValueError("success_rate in (0,1], hit_ratio in [0,1]")
    cached = in_tok * hit_ratio
    per_call = ((in_tok - cached) * p_in + cached * p_cache + out_tok * p_out) / 1e6
    return calls * per_call / success_rate


if __name__ == "__main__":
    ctx = Context(system="You are a support agent." * 20,
                  tools=[{"name": "search", "description": "Search the knowledge base"}])
    ctx.turns = [f"Turn {i}. " + "detail " * 60 for i in range(12)]
    before = ctx.prefix_hash()
    ctx.compact(budget_tokens=600)
    print("prefix stable:", before == ctx.prefix_hash(), "tokens:", approx_tokens(ctx.render("hi")))
    for hit in (0.0, 0.5, 0.9):
        print(f"hit={hit:.0%} cost/success=${cost_per_success(6, 12000, 500, hit, 0.85):.4f}")
