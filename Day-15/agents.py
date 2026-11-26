"""ReAct, Plan-and-Execute and Reflection loops with an injectable model."""
from __future__ import annotations

import ast
import json
import operator
from typing import Callable

LLM = Callable[[str], str]
Tools = dict[str, Callable[[str], str]]
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def calculator(expression: str) -> str:
    def walk(node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.left), walk(node.right))
        raise ValueError("unsupported expression")
    if len(expression) > 200:
        raise ValueError("expression too long")
    return str(walk(ast.parse(expression, mode="eval").body))


def execute(tools: Tools, name: str, arg: str) -> tuple[bool, str]:
    if name not in tools:
        return False, f"unknown tool '{name}'; available: {sorted(tools)}"
    try:
        return True, tools[name](arg)
    except Exception as exc:  # surfaced to the agent as an observation
        return False, f"tool error: {exc}"


def react(llm: LLM, tools: Tools, goal: str, max_steps: int = 6) -> dict:
    trace: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for _ in range(max_steps):
        prompt = json.dumps({"goal": goal, "tools": sorted(tools), "trace": trace,
                             "reply_with": {"thought": "", "action": "", "input": ""}})
        try:
            step = json.loads(llm(prompt))
            action, arg = step["action"], str(step["input"])
        except (ValueError, KeyError, TypeError):
            trace.append({"observation": "reply was not valid JSON with action and input"})
            continue
        if action == "finish":
            return {"status": "done", "answer": arg, "trace": trace}
        if (action, arg) in seen:
            return {"status": "loop_detected", "answer": None, "trace": trace}
        seen.add((action, arg))
        trace.append({**step, "observation": execute(tools, action, arg)[1]})
    return {"status": "step_limit", "answer": None, "trace": trace}


def plan_and_execute(planner: LLM, tools: Tools, goal: str, max_replans: int = 2) -> dict:
    done: list[dict] = []
    failure = ""
    for attempt in range(max_replans + 1):
        plan = json.loads(planner(json.dumps({"goal": goal, "completed": done, "last_failure": failure})))
        for step in plan:
            ok, output = execute(tools, step["tool"], step["input"])
            if not ok:
                failure = output
                break
            done.append({**step, "output": output})
        else:
            return {"status": "done", "steps": done, "replans": attempt}
    return {"status": "failed", "steps": done, "reason": failure}


def reflect(generator: LLM, critic: Callable[[str], list[str]], task: str, rounds: int = 3) -> tuple[str, list[str]]:
    draft = generator(task)
    for _ in range(rounds):
        issues = critic(draft)
        if not issues:
            return draft, []
        draft = generator(f"{task}\nPrevious draft:\n{draft}\nFix:\n" + "\n".join(issues))
    return draft, critic(draft)


if __name__ == "__main__":
    script = iter(['{"thought": "compute", "action": "calculator", "input": "1499*3"}',
                   '{"thought": "done", "action": "finish", "input": "4497"}'])
    print(react(lambda _: next(script), {"calculator": calculator}, "Cost of 3 units at 1499?"))
