"""Client that answers elicitations and polls tasks."""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Day-11"))
from mcp_client import McpClient  # noqa: E402

Ask = Callable[[str], bool]


def call_with_input(client: McpClient, name: str, args: dict, ask: Ask, rounds: int = 3) -> dict:
    result = client.call_tool(name, args)
    for _ in range(rounds):
        if result["resultType"] != "input_required":
            return result
        responses = {}
        for key, req in result.get("inputRequests", {}).items():
            approved = ask(req["params"]["message"])
            responses[key] = {"action": "accept" if approved else "decline",
                              **({"content": {"confirm": True}} if approved else {})}
        result = client.call_tool(name, args, inputResponses=responses, requestState=result.get("requestState"))
    raise RuntimeError("too many input rounds")


def wait_for_task(client: McpClient, handle: dict, timeout_s: float = 60) -> dict:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        task = client.request("tasks/get", {"taskId": handle["taskId"]})
        if task["status"] in {"completed", "failed", "cancelled"}:
            return task
        time.sleep(task.get("pollIntervalMs", 1000) / 1000)
    client.request("tasks/cancel", {"taskId": handle["taskId"]})
    raise TimeoutError("task timed out")


if __name__ == "__main__":
    mcp = McpClient("http://localhost:8000/mcp", capabilities={
        "elicitation": {"form": {}}, "extensions": {"io.modelcontextprotocol/tasks": {}}})
    print(call_with_input(mcp, "purge_records", {"older_than_days": 90},
                          lambda m: input(m + " [y/N] ").strip().lower() == "y"))
    print(wait_for_task(mcp, mcp.call_tool("export_month", {"month": "2026-09"})))
