"""Subset of an A2A v1.0 JSON-RPC agent."""
from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, load_pem_private_key
from fastapi import BackgroundTasks, FastAPI, Request

from card_signing import sign_card

HERE = Path(__file__).parent
WATCHLIST = {"shadow exports", "northwind shell co"}
TERMINAL = {"TASK_STATE_COMPLETED", "TASK_STATE_FAILED", "TASK_STATE_CANCELED", "TASK_STATE_REJECTED"}

key_file = os.getenv("A2A_SIGNING_KEY_FILE")
KEY = load_pem_private_key(Path(key_file).read_bytes(), None) if key_file else ec.generate_private_key(ec.SECP256R1())
CARD = sign_card(json.loads((HERE / "agent_card.json").read_text(encoding="utf-8")), KEY, "dev-key-1")
tasks: dict[str, dict] = {}
by_message: dict[str, str] = {}
app = FastAPI(title="a2a-compliance")


def status(state: str) -> dict:
    return {"state": state, "timestamp": datetime.now(timezone.utc).isoformat()}


def work(task_id: str) -> None:
    task = tasks[task_id]
    if task["status"]["state"] in TERMINAL:
        return
    task["status"] = status("TASK_STATE_WORKING")
    vendor = " ".join(p.get("text", "") for p in task["history"][0]["parts"]).strip()
    if not vendor:
        task["status"] = status("TASK_STATE_REJECTED")
        return
    flagged = vendor.lower() in WATCHLIST
    task["artifacts"] = [{"artifactId": str(uuid.uuid4()),
                          "parts": [{"data": {"vendor": vendor, "flagged": flagged},
                                     "mediaType": "application/json"}]}]
    task["status"] = status("TASK_STATE_COMPLETED")


def error(request_id: object, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


@app.get("/.well-known/agent-card.json")
def agent_card() -> dict:
    return CARD


@app.get("/dev/public-key")
def dev_public_key() -> dict:
    """Development only. Real clients obtain trusted keys out of band."""
    pem = KEY.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    return {"kid": "dev-key-1", "pem": pem.decode()}


@app.post("/a2a")
async def rpc(request: Request, background: BackgroundTasks) -> dict:
    try:
        body = await request.json()
        request_id, method, params = body.get("id"), body["method"], body.get("params", {})
    except (ValueError, KeyError, AttributeError):
        return error(None, -32600, "invalid request")
    if request.headers.get("a2a-version") != "1.0":
        return error(request_id, -32009, "version not supported")
    if method == "SendMessage":
        message = params.get("message", {})
        if not message.get("messageId") or not isinstance(message.get("parts"), list):
            return error(request_id, -32602, "message requires messageId and parts")
        task_id = by_message.get(message["messageId"])
        if not task_id:
            task_id = str(uuid.uuid4())
            tasks[task_id] = {"id": task_id, "contextId": message.get("contextId") or str(uuid.uuid4()),
                              "status": status("TASK_STATE_SUBMITTED"), "history": [message], "artifacts": []}
            by_message[message["messageId"]] = task_id
            background.add_task(work, task_id)
        return {"jsonrpc": "2.0", "id": request_id, "result": {"task": tasks[task_id]}}
    if method in ("GetTask", "CancelTask"):
        task = tasks.get(params.get("id", ""))
        if not task:
            return error(request_id, -32001, "task not found")
        if method == "CancelTask":
            if task["status"]["state"] in TERMINAL:
                return error(request_id, -32002, "task not cancelable")
            task["status"] = status("TASK_STATE_CANCELED")
        return {"jsonrpc": "2.0", "id": request_id, "result": task}
    return error(request_id, -32601, "method not found")
