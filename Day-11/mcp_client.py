"""Stateless MCP client: every request is self-describing."""
from __future__ import annotations

import base64
import itertools

import httpx

from mcp_core import META, NAME_FIELD, PROTOCOL_VERSION


def encode_header(value: str) -> str:
    safe = all(32 <= ord(c) <= 126 for c in value) and value == value.strip()
    if safe and not (value.startswith("=?base64?") and value.endswith("?=")):
        return value
    return f"=?base64?{base64.b64encode(value.encode()).decode()}?="


class McpClient:
    def __init__(self, url: str, http: httpx.Client | None = None, capabilities: dict | None = None,
                 token: str | None = None) -> None:
        self.url, self.http = url, http or httpx.Client(timeout=15)
        self.capabilities, self.token = capabilities or {}, token
        self._ids = itertools.count(1)

    def request(self, method: str, params: dict | None = None, extra_meta: dict | None = None) -> dict:
        params = dict(params or {})
        params["_meta"] = {**(extra_meta or {}), META + "protocolVersion": PROTOCOL_VERSION,
                           META + "clientInfo": {"name": "sprint-client", "version": "1.0.0"},
                           META + "clientCapabilities": self.capabilities}
        headers = {"Accept": "application/json, text/event-stream",
                   "MCP-Protocol-Version": PROTOCOL_VERSION, "Mcp-Method": method}
        if method in NAME_FIELD:
            headers["Mcp-Name"] = encode_header(params[NAME_FIELD[method]])
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        body = {"jsonrpc": "2.0", "id": next(self._ids), "method": method, "params": params}
        reply = self.http.post(self.url, json=body, headers=headers).json()
        if "error" in reply:
            raise RuntimeError(f"MCP error {reply['error']['code']}: {reply['error']['message']}")
        return reply["result"]

    def call_tool(self, name: str, arguments: dict, **extra: object) -> dict:
        return self.request("tools/call", {"name": name, "arguments": arguments, **extra})


if __name__ == "__main__":
    client = McpClient("http://localhost:8000/mcp")
    print(client.request("server/discover"))
    print(client.call_tool("add", {"a": 2, "b": 3}))
