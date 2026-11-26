"""Hash-bound, single-use approval gate for risky mutations."""
from __future__ import annotations

import hashlib
import json
import secrets
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Request:
    id: str
    digest: str
    requester: str
    expires: float
    status: str = "pending"
    approver: str | None = None


def digest(action: str, args: dict) -> str:
    return hashlib.sha256(json.dumps([action, args], sort_keys=True).encode()).hexdigest()


def risk(action: str, args: dict) -> str:
    if action in {"deploy_prod", "send_email"}:
        return "high"
    if action == "payment" and args.get("amount", float("inf")) > 1000:
        return "high"
    return "low" if action in {"payment", "read"} else "high"  # unknown actions are high risk


class ApprovalGate:
    def __init__(self, ttl_s: float = 900) -> None:
        self.ttl, self.requests, self.lock = ttl_s, {}, threading.Lock()

    def request(self, action: str, args: dict, requester: str) -> Request:
        item = Request(secrets.token_urlsafe(12), digest(action, args), requester, time.time() + self.ttl)
        self.requests[item.id] = item
        return item

    def decide(self, request_id: str, approver: str, approve: bool) -> None:
        with self.lock:
            item = self.requests[request_id]
            if approver == item.requester:
                raise PermissionError("self-approval is not allowed")
            if item.status != "pending" or item.expires < time.time():
                raise PermissionError("request is not pending")
            item.status, item.approver = ("approved" if approve else "rejected"), approver

    def execute(self, action: str, args: dict, handler: Callable[..., Any], request_id: str | None = None) -> Any:
        if risk(action, args) == "high":
            with self.lock:
                item = self.requests.get(request_id or "")
                if not item or item.status != "approved" or item.expires < time.time() \
                        or item.digest != digest(action, args):
                    raise PermissionError("valid approval required")
                item.status = "consumed"
        return handler(**args)


if __name__ == "__main__":
    gate = ApprovalGate()
    payment = {"amount": 25000, "to": "vendor-7"}
    pending = gate.request("payment", payment, requester="agent")
    gate.decide(pending.id, approver="finance.lead", approve=True)
    print(gate.execute("payment", payment, lambda amount, to: f"paid {amount} to {to}", pending.id))
