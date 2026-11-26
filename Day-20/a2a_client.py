"""Discover, verify and delegate to a remote A2A agent."""
from __future__ import annotations

import time
import uuid

import httpx
from cryptography.hazmat.primitives.serialization import load_pem_public_key

from card_signing import verify_card


def delegate(base: str, text: str, trusted_keys: dict, http: httpx.Client, timeout_s: float = 30) -> dict:
    card = http.get(f"{base}/.well-known/agent-card.json").raise_for_status().json()
    verify_card(card, trusted_keys)
    url = next(i["url"] for i in card["supportedInterfaces"] if i["protocolBinding"] == "JSONRPC")

    def rpc(method: str, params: dict) -> dict:
        reply = http.post(url, headers={"A2A-Version": "1.0"}, json={
            "jsonrpc": "2.0", "id": str(uuid.uuid4()), "method": method, "params": params}).json()
        if "error" in reply:
            raise RuntimeError(reply["error"]["message"])
        return reply["result"]

    task = rpc("SendMessage", {"message": {"messageId": str(uuid.uuid4()), "role": "ROLE_USER",
                                           "parts": [{"text": text}]}})["task"]
    deadline = time.monotonic() + timeout_s
    while task["status"]["state"] in {"TASK_STATE_SUBMITTED", "TASK_STATE_WORKING"}:
        if time.monotonic() > deadline:
            rpc("CancelTask", {"id": task["id"]})
            raise TimeoutError("remote task timed out")
        time.sleep(0.5)
        task = rpc("GetTask", {"id": task["id"]})
    return task


if __name__ == "__main__":
    with httpx.Client(timeout=10) as client:
        # Trust-on-first-use is for local development only.
        info = client.get("http://localhost:8200/dev/public-key").json()
        keys = {info["kid"]: load_pem_public_key(info["pem"].encode())}
        print(delegate("http://localhost:8200", "Shadow Exports", keys, client))
