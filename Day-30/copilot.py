"""Capstone orchestration composed from earlier days."""
from __future__ import annotations

import re
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
for day in ("Day-06", "Day-09", "Day-11", "Day-12", "Day-18", "Day-24"):
    sys.path.insert(0, str(HERE.parent / day))

from fastapi.testclient import TestClient  # noqa: E402

from approvals import ApprovalGate  # noqa: E402
from graphrag import Graph, extract  # noqa: E402
from guardrails import check_output, redact, wrap_untrusted  # noqa: E402
from hybrid_search import HybridRetriever, load_corpus, overlap_reranker  # noqa: E402
from mcp_client import McpClient  # noqa: E402
from server import app as orders_app  # noqa: E402  (Day-12 MCP server)

KNOWLEDGE = load_corpus(HERE / "knowledge.jsonl")
RETRIEVER = HybridRetriever(KNOWLEDGE)
GRAPH = Graph([t for doc_id, text in KNOWLEDGE.items() for t in extract(doc_id, text, {})])
ORDERS = McpClient("http://testserver/mcp", http=TestClient(orders_app))
GATE = ApprovalGate()
PROPOSALS: dict[str, dict] = {}
CREDIT_LIMIT = 2000.0


def specialist(order: dict) -> dict:
    """In-process stand-in returning an A2A-shaped task."""
    amount = min(round(order["total"] * 0.05, 2), CREDIT_LIMIT) if order["status"] == "delayed" else 0.0
    return {"id": str(uuid.uuid4()), "status": {"state": "TASK_STATE_COMPLETED"},
            "artifacts": [{"artifactId": str(uuid.uuid4()),
                           "parts": [{"data": {"recommended_credit": amount}}]}]}


def handle(ticket: str, requester: str = "copilot") -> dict:
    clean, _vault = redact(ticket)
    _, tainted = wrap_untrusted(clean)
    steps = ["guardrails"]
    sources = RETRIEVER.search(clean, k=3, rerank=overlap_reranker)
    steps.append("hybrid_retrieval")
    answer = [f"{KNOWLEDGE[sources[0]]} [{sources[0]}]"]
    related = GRAPH.local(clean, hops=2)
    if related:
        answer += [f"{t.subject} {t.relation} {t.object} [{t.source}]." for t in related]
        steps.append("graph_walk")
    order, approval_id = None, None
    match = re.search(r"\bORD-\d{6}\b", clean)
    if match:
        result = ORDERS.call_tool("get_order", {"order_id": match.group()})
        steps.append("mcp:get_order")
        if result["isError"]:
            answer.append(f"Order lookup failed: {result['content'][0]['text']}.")
        else:
            order = result["structuredContent"]
            answer.append(f"Order {order['id']} is {order['status']}.")
    if order and not tainted:
        task = specialist(order)
        steps.append("specialist_handoff")
        credit = task["artifacts"][0]["parts"][0]["data"]["recommended_credit"]
        if credit > 0:
            args = {"order_id": order["id"], "amount": float(credit)}
            approval_id = GATE.request("goodwill_credit", args, requester).id
            PROPOSALS[approval_id] = args
            answer.append(f"A goodwill credit of INR {credit:.2f} is awaiting approval.")
            steps.append("approval_requested")
    text = " ".join(answer)
    safe, reasons = check_output(text, allowed_hosts={"docs.example.com"})
    return {"answer": text if safe else "Response withheld for human review.",
            "sources": sources, "steps": steps, "approval_id": approval_id,
            "tainted": tainted, "blocked_reasons": reasons}


def record_credit(order_id: str, amount: float) -> str:
    return f"credit of INR {amount:.2f} recorded for {order_id} (simulation)"


def approve(approval_id: str, approver: str) -> str:
    """Demo authorisation only: production must derive approver from an authenticated identity."""
    args = PROPOSALS[approval_id]
    GATE.decide(approval_id, approver, True)
    outcome = GATE.execute("goodwill_credit", args, record_credit, approval_id)
    PROPOSALS.pop(approval_id, None)
    return outcome


if __name__ == "__main__":
    print(handle("Why is order ORD-000103 late? What depends on Rotor R9?"))
