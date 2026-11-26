"""Supervisor, swarm, hierarchical and debate orchestration with bounded turns."""
from __future__ import annotations

import hashlib
from collections import Counter
from dataclasses import dataclass
from typing import Callable


@dataclass
class Reply:
    content: str
    handoff: str | None = None


Agent = Callable[[str, list[str]], Reply]


class LoopDetected(RuntimeError):
    pass


class Budget:
    def __init__(self, max_turns: int = 10, max_repeats: int = 2) -> None:
        self.remaining, self.max_repeats, self.seen = max_turns, max_repeats, Counter()

    def spend(self, agent: str, content: str) -> None:
        if self.remaining <= 0:
            raise LoopDetected("turn budget exhausted")
        self.remaining -= 1
        key = hashlib.sha256(f"{agent}|{content.strip().lower()}".encode()).hexdigest()
        self.seen[key] += 1
        if self.seen[key] > self.max_repeats:
            raise LoopDetected(f"{agent} is repeating itself")


def supervisor(route: Callable[[str, list[str]], str | None], agents: dict[str, Agent], task: str,
               budget: Budget) -> list[str]:
    history: list[str] = []
    while (name := route(task, history)) is not None:
        reply = agents[name](task, history)
        budget.spend(name, reply.content)
        history.append(f"{name}: {reply.content}")
    return history


def swarm(agents: dict[str, Agent], start: str, task: str, budget: Budget) -> list[str]:
    history: list[str] = []
    name: str | None = start
    while name:
        reply = agents[name](task, history)
        budget.spend(name, reply.content)
        history.append(f"{name}: {reply.content}")
        name = reply.handoff
    return history


def as_agent(route: Callable, team: dict[str, Agent], turns: int = 6) -> Agent:
    """Wrap a supervised team so it can sit under a higher-level supervisor."""
    def run(task: str, history: list[str]) -> Reply:
        output = supervisor(route, team, task, Budget(turns))
        return Reply(output[-1] if output else "no result")
    return run


def debate(debaters: dict[str, Agent], judge: Callable[[str, dict[str, str]], str], task: str,
           rounds: int = 2) -> dict:
    budget, history, latest = Budget(len(debaters) * rounds, max_repeats=rounds), [], {}
    for _ in range(rounds):
        snapshot = list(history)  # everyone answers the same view
        for name, agent in debaters.items():
            latest[name] = agent(task, snapshot).content
            budget.spend(name, latest[name])
            history.append(f"{name}: {latest[name]}")
    return {"verdict": judge(task, latest), "transcript": history}


if __name__ == "__main__":
    order = ["researcher", "coder", "reviewer"]
    team = {n: (lambda t, h, n=n: Reply(f"{n} step complete")) for n in order}
    print(supervisor(lambda t, h: order[len(h)] if len(h) < len(order) else None, team, "fix bug", Budget()))
    ping = {"a": lambda t, h: Reply("over to you", "b"), "b": lambda t, h: Reply("no, you", "a")}
    try:
        swarm(ping, "a", "demo", Budget())
    except LoopDetected as exc:
        print("stopped:", exc)
