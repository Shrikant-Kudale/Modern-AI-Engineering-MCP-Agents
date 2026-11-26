"""MCP gateway: audience-bound token checks, RBAC allowlist, hash-chained audit."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

import httpx
import jwt
import yaml
from fastapi import Request

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Day-11"))
from mcp_client import McpClient  # noqa: E402
from mcp_core import INVALID_PARAMS, Context, McpError, McpServer, complete  # noqa: E402

POLICY = yaml.safe_load((HERE / "policy.yaml").read_text(encoding="utf-8"))
KEY_FILE = os.getenv("GATEWAY_PUBLIC_KEY_FILE")
METADATA_URL = POLICY["resource"].rsplit("/", 1)[0] + "/.well-known/oauth-protected-resource"


class AuditLog:
    def __init__(self, path: Path) -> None:
        self.path, self.lock, self.prev = path, threading.Lock(), "0" * 64
        if path.exists():
            lines = path.read_text(encoding="utf-8").splitlines()
            if lines:
                self.prev = json.loads(lines[-1])["hash"]

    def write(self, **event: object) -> None:
        with self.lock:
            record = {"ts": time.time(), "prev": self.prev, **event}
            record["hash"] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record) + "\n")
            self.prev = record["hash"]


def unauthorized(reason: str) -> McpError:
    return McpError(-32600, reason, 401,
                    headers={"WWW-Authenticate": f'Bearer resource_metadata="{METADATA_URL}"'})


def authenticate(request: Request) -> dict:
    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise unauthorized("bearer token required")
    if not KEY_FILE:
        raise unauthorized("gateway has no verification key configured")
    try:
        return jwt.decode(token, Path(KEY_FILE).read_text(), algorithms=["RS256", "ES256"],
                          audience=POLICY["resource"], issuer=POLICY["issuer"],
                          options={"require": ["exp", "aud", "iss", "sub"]})
    except jwt.PyJWTError as exc:
        raise unauthorized("invalid token") from exc


def allowed(claims: dict) -> set[str]:
    return {tool for role in claims.get("roles", []) for tool in POLICY["roles"].get(role, [])}


audit = AuditLog(HERE / "audit.jsonl")
server = McpServer("enterprise-gateway", authenticator=authenticate)
http = httpx.Client(timeout=10)


def upstream(name: str, capabilities: dict) -> McpClient:
    cfg = POLICY["upstreams"][name]
    return McpClient(cfg["url"], http=http, capabilities=capabilities, token=os.getenv(cfg["token_env"]))


@server.method("server/discover")
def discover(ctx: Context) -> dict:
    return complete(supportedVersions=["2026-07-28"], capabilities={"tools": {}},
                    ttlMs=60_000, cacheScope="private")


@server.method("tools/list")
def list_tools(ctx: Context) -> dict:
    permitted, tools = allowed(ctx.principal), []
    for prefix in sorted({name.split(".")[0] for name in permitted}):
        for tool in upstream(prefix, ctx.capabilities).request("tools/list")["tools"]:
            full = f"{prefix}.{tool['name']}"
            if full in permitted:
                tools.append({**tool, "name": full})
    return complete(tools=tools, ttlMs=30_000, cacheScope="private")


@server.method("tools/call")
def call_tool(ctx: Context) -> dict:
    name, subject = ctx.params["name"], ctx.principal["sub"]
    if name not in allowed(ctx.principal):
        audit.write(sub=subject, tool=name, decision="deny")
        raise McpError(INVALID_PARAMS, "tool not permitted", 403)
    prefix, tool = name.split(".", 1)
    extra = {k: ctx.params[k] for k in ("inputResponses", "requestState") if k in ctx.params}
    audit.write(sub=subject, tool=name, decision="allow")
    try:
        return upstream(prefix, ctx.capabilities).call_tool(tool, ctx.params.get("arguments", {}), **extra)
    except (httpx.HTTPError, RuntimeError, ValueError) as exc:
        audit.write(sub=subject, tool=name, decision="upstream_error", error=type(exc).__name__)
        return complete(content=[{"type": "text", "text": "upstream unavailable"}], isError=True)


app = server.create_app(allowed_origins=("http://localhost:8100",))


@app.get("/.well-known/oauth-protected-resource")
def protected_resource() -> dict:
    return {"resource": POLICY["resource"], "authorization_servers": [POLICY["issuer"]],
            "bearer_methods_supported": ["header"]}
