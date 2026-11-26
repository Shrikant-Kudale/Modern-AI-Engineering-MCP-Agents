"""MRTR elicitation with signed requestState, plus durable polling Tasks."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import sys
import threading
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Day-11"))
from mcp_core import (INVALID_PARAMS, MISSING_CAPABILITY, Context, McpError, McpServer,  # noqa: E402
                      ToolError, complete)

SECRET = os.environ.get("MRTR_SECRET", "").encode() or secrets.token_bytes(32)
DB = Path(__file__).with_name("tasks.db")
TASKS_EXT = "io.modelcontextprotocol/tasks"
used_nonces: set[str] = set()
nonce_lock = threading.Lock()


def sign_state(payload: dict) -> str:
    raw = base64.urlsafe_b64encode(json.dumps(payload, sort_keys=True).encode()).decode()
    return raw + "." + hmac.new(SECRET, raw.encode(), hashlib.sha256).hexdigest()


def open_state(token: str, binding: str) -> dict:
    raw, _, mac = str(token).partition(".")
    if not hmac.compare_digest(mac.encode(), hmac.new(SECRET, raw.encode(), hashlib.sha256).hexdigest().encode()):
        raise McpError(INVALID_PARAMS, "invalid requestState")
    state = json.loads(base64.urlsafe_b64decode(raw))
    if state["exp"] < time.time() or state["binding"] != binding:
        raise McpError(INVALID_PARAMS, "expired or mismatched requestState")
    with nonce_lock:
        if state["nonce"] in used_nonces:
            raise McpError(INVALID_PARAMS, "requestState already used")
        used_nonces.add(state["nonce"])
    return state


def binding_for(ctx: Context) -> str:
    material = [str(ctx.principal), ctx.params["name"], ctx.params.get("arguments", {})]
    return hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()


def db(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    with closing(sqlite3.connect(DB, timeout=5)) as con, con:
        con.row_factory = sqlite3.Row
        return con.execute(sql, params).fetchall()


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


db("CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, owner TEXT, status TEXT, args TEXT,"
   " result TEXT, created TEXT, updated TEXT)")


def run_export(task_id: str) -> None:
    try:
        rows = db("SELECT args FROM tasks WHERE id=?", (task_id,))
        month = json.loads(rows[0]["args"])["month"]
        time.sleep(2)  # stands in for real work
        result = complete(content=[{"type": "text", "text": f"export for {month} ready"}], isError=False)
        db("UPDATE tasks SET status='completed', result=?, updated=? WHERE id=? AND status='working'",
           (json.dumps(result), now(), task_id))
    except Exception as exc:  # record the failure so pollers terminate
        db("UPDATE tasks SET status='failed', result=?, updated=? WHERE id=? AND status='working'",
           (json.dumps({"code": -32603, "message": type(exc).__name__}), now(), task_id))


def spawn(task_id: str) -> None:
    threading.Thread(target=run_export, args=(task_id,), daemon=True).start()


server = McpServer("ops-tasks")
server.extensions[TASKS_EXT] = {}


@server.tool("purge_records", "Delete stale records after confirmation", {
    "type": "object", "properties": {"older_than_days": {"type": "integer", "minimum": 30}},
    "required": ["older_than_days"], "additionalProperties": False})
def purge_records(args, ctx):
    if "elicitation" not in ctx.capabilities:
        raise McpError(MISSING_CAPABILITY, "elicitation capability required", 400,
                       {"requiredCapabilities": {"elicitation": {"form": {}}}})
    responses = ctx.params.get("inputResponses")
    if responses is None:
        state = {"binding": binding_for(ctx), "exp": time.time() + 300, "nonce": secrets.token_hex(8)}
        return {"resultType": "input_required", "requestState": sign_state(state), "inputRequests": {
            "confirm": {"method": "elicitation/create", "params": {
                "mode": "form",
                "message": f"Permanently delete records older than {args['older_than_days']} days?",
                "requestedSchema": {"type": "object", "properties": {"confirm": {"type": "boolean"}},
                                    "required": ["confirm"]}}}}}
    open_state(ctx.params.get("requestState", ""), binding_for(ctx))
    answer = responses.get("confirm", {})
    if answer.get("action") != "accept" or answer.get("content", {}).get("confirm") is not True:
        raise ToolError("purge declined by user; nothing was deleted")
    return {"deleted": 0, "note": "simulation: connect your repository here"}


@server.tool("export_month", "Start a month-end export", {
    "type": "object", "properties": {"month": {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}$"}},
    "required": ["month"], "additionalProperties": False})
def export_month(args, ctx):
    if TASKS_EXT not in ctx.capabilities.get("extensions", {}):
        raise McpError(MISSING_CAPABILITY, "tasks extension required", 400,
                       {"requiredCapabilities": {"extensions": {TASKS_EXT: {}}}})
    task_id, created = secrets.token_urlsafe(24), now()
    db("INSERT INTO tasks VALUES (?,?,?,?,?,?,?)",
       (task_id, str(ctx.principal), "working", json.dumps(args), None, created, created))
    spawn(task_id)
    return {"resultType": "task", "taskId": task_id, "status": "working", "createdAt": created,
            "lastUpdatedAt": created, "ttlMs": 3_600_000, "pollIntervalMs": 1000}


def owned(ctx: Context) -> sqlite3.Row:
    rows = db("SELECT * FROM tasks WHERE id=? AND owner=?", (ctx.params.get("taskId"), str(ctx.principal)))
    if not rows:
        raise McpError(INVALID_PARAMS, "task not found")
    return rows[0]


@server.method("tasks/get")
def tasks_get(ctx):
    row = owned(ctx)
    task = complete(taskId=row["id"], status=row["status"], createdAt=row["created"],
                    lastUpdatedAt=row["updated"], ttlMs=3_600_000, pollIntervalMs=1000)
    if row["result"]:
        task["result" if row["status"] == "completed" else "error"] = json.loads(row["result"])
    return task


@server.method("tasks/update")
def tasks_update(ctx):
    owned(ctx)
    raise McpError(INVALID_PARAMS, "task has no outstanding input requests")


@server.method("tasks/cancel")
def tasks_cancel(ctx):
    row = owned(ctx)
    db("UPDATE tasks SET status='cancelled', updated=? WHERE id=? AND status='working'", (now(), row["id"]))
    return complete()


for pending in db("SELECT id FROM tasks WHERE status='working'"):
    spawn(pending["id"])

app = server.create_app()
