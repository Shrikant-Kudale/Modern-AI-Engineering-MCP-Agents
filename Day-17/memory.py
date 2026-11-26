"""Four memory types, partitioned per user by instantiating one MemoryStore each."""
from __future__ import annotations

import math
import re
import time
from collections import Counter, deque
from dataclasses import dataclass, field


def vec(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))


def cosine(a: Counter, b: Counter) -> float:
    dot = sum(a[k] * b[k] for k in a.keys() & b.keys())
    norm = math.hypot(*a.values()) * math.hypot(*b.values()) if a and b else 0.0
    return dot / norm if norm else 0.0


class ShortTerm:
    def __init__(self, max_tokens: int = 500) -> None:
        self.max_tokens, self.turns = max_tokens, deque()

    def add(self, turn: str) -> None:
        self.turns.append(turn)
        while len(self.turns) > 1 and sum(len(t) // 4 for t in self.turns) > self.max_tokens:
            self.turns.popleft()


@dataclass
class Episode:
    text: str
    at: float


class Episodic:
    def __init__(self, half_life_s: float = 7 * 86400) -> None:
        self.half_life, self.items = half_life_s, []

    def add(self, text: str, at: float | None = None) -> None:
        self.items.append(Episode(text, time.time() if at is None else at))

    def recall(self, query: str, k: int = 3, now: float | None = None) -> list[str]:
        now = time.time() if now is None else now
        score = lambda e: 0.7 * cosine(vec(query), vec(e.text)) + 0.3 * 0.5 ** (max(0, now - e.at) / self.half_life)
        return [e.text for e in sorted(self.items, key=score, reverse=True)[:k]]


class Semantic:
    def __init__(self) -> None:
        self.facts: dict[tuple[str, str], list[tuple[str, str]]] = {}

    def assert_fact(self, entity: str, attribute: str, value: str, source: str) -> None:
        self.facts.setdefault((entity, attribute), []).append((value, source))

    def get(self, entity: str, attribute: str) -> str | None:
        history = self.facts.get((entity, attribute))
        return history[-1][0] if history else None

    def forget(self, entity: str) -> None:
        self.facts = {k: v for k, v in self.facts.items() if k[0] != entity}


@dataclass
class Skill:
    steps: list[str]
    wins: int = 0
    runs: int = 0

    @property
    def score(self) -> float:
        return (self.wins + 1) / (self.runs + 2)


@dataclass
class Procedural:
    active: dict[str, Skill] = field(default_factory=dict)
    candidates: dict[str, Skill] = field(default_factory=dict)

    def propose(self, name: str, steps: list[str]) -> None:
        if name in self.active:
            self.candidates[name] = Skill(steps)
        else:
            self.active[name] = Skill(steps)

    def record(self, name: str, success: bool, candidate: bool = False) -> None:
        skill = (self.candidates if candidate else self.active)[name]
        skill.runs += 1
        skill.wins += success

    def promote(self, name: str, approved_by: str, min_runs: int = 5) -> bool:
        challenger, current = self.candidates.get(name), self.active.get(name)
        if approved_by and challenger and challenger.runs >= min_runs and challenger.score > current.score:
            self.active[name] = self.candidates.pop(name)
            return True
        return False


@dataclass
class MemoryStore:
    short: ShortTerm = field(default_factory=ShortTerm)
    episodic: Episodic = field(default_factory=Episodic)
    semantic: Semantic = field(default_factory=Semantic)
    procedural: Procedural = field(default_factory=Procedural)

    def context_for(self, query: str) -> dict:
        return {"recent": list(self.short.turns), "episodes": self.episodic.recall(query)}


if __name__ == "__main__":
    memory = MemoryStore()
    memory.episodic.add("VPN reset failed because MFA device was lost")
    memory.semantic.assert_fact("asha", "contact", "email", "ticket-9")
    memory.short.add("User: my VPN is broken again")
    print(memory.context_for("VPN reset"), memory.semantic.get("asha", "contact"))
