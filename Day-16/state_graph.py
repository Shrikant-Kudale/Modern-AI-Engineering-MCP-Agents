"""Typed state graph with reducers, conditional edges, checkpoints and replay."""
from __future__ import annotations

import json
import sqlite3
from typing import Any, Callable

END = "__end__"
State = dict[str, Any]
Node = Callable[[State], State]


def append(old: list | None, new: list) -> list:
    return (old or []) + new


class Checkpointer:
    def __init__(self, path: str = ":memory:") -> None:
        self.con = sqlite3.connect(path)
        self.con.execute("CREATE TABLE IF NOT EXISTS cp(thread TEXT, step INTEGER, next TEXT, state TEXT,"
                         " PRIMARY KEY(thread, step))")

    def save(self, thread: str, step: int, nxt: str, state: State) -> None:
        with self.con:
            self.con.execute("INSERT INTO cp VALUES (?,?,?,?)", (thread, step, nxt, json.dumps(state)))

    def load(self, thread: str, step: int | None = None) -> tuple[int, str, State] | None:
        sql, args = "SELECT step,next,state FROM cp WHERE thread=?", [thread]
        if step is not None:
            sql, args = sql + " AND step=?", args + [step]
        row = self.con.execute(sql + " ORDER BY step DESC LIMIT 1", args).fetchone()
        return (row[0], row[1], json.loads(row[2])) if row else None


class StateGraph:
    def __init__(self, reducers: dict[str, Callable] | None = None) -> None:
        self.reducers = reducers or {}
        self.nodes: dict[str, Node] = {}
        self.edges: dict[str, Callable[[State], str]] = {}
        self.entry = ""

    def node(self, name: str, fn: Node) -> None:
        self.nodes[name] = fn
        self.entry = self.entry or name

    def edge(self, source: str, target: str) -> None:
        self.edges[source] = lambda _state: target

    def branch(self, source: str, route: Callable[[State], str]) -> None:
        self.edges[source] = route

    def merge(self, state: State, update: State) -> State:
        merged = dict(state)
        for key, value in update.items():
            merged[key] = self.reducers[key](merged.get(key), value) if key in self.reducers else value
        return merged

    def run(self, saver: Checkpointer, thread: str, initial: State | None = None, limit: int = 25) -> State:
        saved = saver.load(thread)
        if saved:
            step, current, state = saved
        else:
            step, current, state = 0, self.entry, self.merge({}, initial or {})
            saver.save(thread, step, current, state)
        for _ in range(limit):
            if current == END:
                return state
            state = self.merge(state, self.nodes[current](state))
            current = self.edges[current](state)
            if current != END and current not in self.nodes:
                raise KeyError(f"unknown node {current}")
            step += 1
            saver.save(thread, step, current, state)
        if current == END:
            return state
        raise RecursionError("graph step limit reached")

    def fork(self, saver: Checkpointer, thread: str, step: int, new_thread: str, patch: State | None = None) -> State:
        saved = saver.load(thread, step)
        if not saved:
            raise KeyError("checkpoint not found")
        _, nxt, state = saved
        saver.save(new_thread, step, nxt, {**state, **(patch or {})})
        return self.run(saver, new_thread)


def build_review_graph() -> StateGraph:
    graph = StateGraph(reducers={"log": append})
    graph.node("draft", lambda s: {"revision": s.get("revision", 0) + 1, "log": ["draft"]})
    graph.node("review", lambda s: {"approved": s["revision"] >= s.get("required", 2), "log": ["review"]})
    graph.edge("draft", "review")
    graph.branch("review", lambda s: END if s["approved"] else "draft")
    return graph


if __name__ == "__main__":
    store, app = Checkpointer(), build_review_graph()
    print(app.run(store, "t1", {"required": 2}))
    print(app.fork(store, "t1", 1, "t1-fork", {"required": 3}))
