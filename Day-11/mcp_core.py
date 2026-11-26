"""Educational subset of an MCP 2026-07-28 stateless Streamable HTTP server."""
from __future__ import annotations

import base64
import json
import logging
from dataclasses import dataclass
from typing import Any, Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from jsonschema import Draft202012Validator
from starlette.concurrency import run_in_threadpool

PROTOCOL_VERSION = "2026-07-28"
META = "io.modelcontextprotocol/"
PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND = -32700, -32600, -32601
INVALID_PARAMS, INTERNAL_ERROR = -32602, -32603
HEADER_MISMATCH, MISSING_CAPABILITY, UNSUPPORTED_VERSION = -32020, -32021, -32022
NAME_FIELD = {"tools/call": "name", "prompts/get": "name", "resources/read": "uri",
              "tasks/get": "taskId", "tasks/update": "taskId", "tasks/cancel": "taskId"}
log = logging.getLogger("mcp")


class McpError(Exception):
    def __init__(self, code: int, message: str, status: int = 200, data: Any = None,
                 headers: dict[str, str] | None = None) -> None:
        super().__init__(message)
        self.code, self.message, self.status, self.data, self.headers = code, message, status, data, headers


class ToolError(Exception):
    """A tool execution failure the model is allowed to see."""


@dataclass
class Context:
    params: dict
    capabilities: dict
    principal: Any = None


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict
    handler: Callable[[dict, Context], Any]


def decode_header(value: str) -> str:
    if value.startswith("=?base64?") and value.endswith("?="):
        try:
            return base64.b64decode(value[9:-2], validate=True).decode("utf-8")
        except (ValueError, UnicodeDecodeError) as exc:
            raise McpError(HEADER_MISMATCH, "malformed encoded header", 400) from exc
    return value


def complete(**fields: Any) -> dict:
    return {"resultType": "complete", **fields}


class McpServer:
    def __init__(self, name: str, version: str = "1.0.0", instructions: str = "",
                 authenticator: Callable[[Request], Any] | None = None, list_ttl_ms: int = 60_000) -> None:
        self.info = {"name": name, "version": version}
        self.instructions, self.authenticator, self.list_ttl_ms = instructions, authenticator, list_ttl_ms
        self.tools: dict[str, Tool] = {}
        self.resources: dict[str, dict] = {}
        self.prompts: dict[str, dict] = {}
        self.extensions: dict[str, dict] = {}
        self.methods: dict[str, Callable[[Context], dict]] = {
            "server/discover": self._discover, "tools/list": self._tools_list, "tools/call": self._tools_call,
            "resources/list": self._resources_list, "resources/templates/list": self._templates_list,
            "resources/read": self._resources_read, "prompts/list": self._prompts_list,
            "prompts/get": self._prompts_get}

    # ---- registration -------------------------------------------------
    def tool(self, name: str, description: str, input_schema: dict) -> Callable:
        Draft202012Validator.check_schema(input_schema)

        def register(fn: Callable) -> Callable:
            self.tools[name] = Tool(name, description, input_schema, fn)
            return fn
        return register

    def resource(self, uri: str, name: str, ttl_ms: int = 30_000, scope: str = "private") -> Callable:
        """Register a static URI, or a template ending in a single {param}."""
        def register(fn: Callable) -> Callable:
            self.resources[uri] = {"name": name, "ttlMs": ttl_ms, "cacheScope": scope, "fn": fn}
            return fn
        return register

    def prompt(self, name: str, description: str, arguments: list[dict]) -> Callable:
        def register(fn: Callable) -> Callable:
            self.prompts[name] = {"description": description, "arguments": arguments, "fn": fn}
            return fn
        return register

    def method(self, name: str) -> Callable:
        def register(fn: Callable) -> Callable:
            self.methods[name] = fn
            return fn
        return register

    # ---- core methods -------------------------------------------------
    def _cacheable(self, scope: str = "public", **fields: Any) -> dict:
        return complete(ttlMs=self.list_ttl_ms, cacheScope=scope, **fields)

    def _discover(self, ctx: Context) -> dict:
        capabilities: dict = {}
        for key, registry in (("tools", self.tools), ("resources", self.resources), ("prompts", self.prompts)):
            if registry:
                capabilities[key] = {}
        if self.extensions:
            capabilities["extensions"] = self.extensions
        return self._cacheable(supportedVersions=[PROTOCOL_VERSION], capabilities=capabilities,
                               instructions=self.instructions)

    def _tools_list(self, ctx: Context) -> dict:
        tools = [{"name": t.name, "description": t.description, "inputSchema": t.input_schema}
                 for t in sorted(self.tools.values(), key=lambda t: t.name)]
        return self._cacheable(tools=tools)

    def _tools_call(self, ctx: Context) -> dict:
        tool = self.tools.get(ctx.params.get("name", ""))
        if not tool:
            raise McpError(INVALID_PARAMS, "unknown tool")
        args = ctx.params.get("arguments", {})
        errors = [f"{e.json_path}: {e.message}" for e in Draft202012Validator(tool.input_schema).iter_errors(args)]
        if errors:
            return complete(content=[{"type": "text", "text": "; ".join(errors)}], isError=True)
        try:
            value = tool.handler(args, ctx)
        except ToolError as exc:
            return complete(content=[{"type": "text", "text": str(exc)}], isError=True)
        if isinstance(value, dict) and "resultType" in value:
            return value
        return complete(content=[{"type": "text", "text": json.dumps(value)}],
                        structuredContent=value, isError=False)

    def _resources_list(self, ctx: Context) -> dict:
        items = [{"uri": u, "name": r["name"]} for u, r in sorted(self.resources.items()) if "{" not in u]
        return self._cacheable(resources=items)

    def _templates_list(self, ctx: Context) -> dict:
        items = [{"uriTemplate": u, "name": r["name"]} for u, r in sorted(self.resources.items()) if "{" in u]
        return self._cacheable(resourceTemplates=items)

    def _resources_read(self, ctx: Context) -> dict:
        uri = ctx.params.get("uri", "")
        for pattern, res in self.resources.items():
            prefix = pattern.split("{")[0]
            templated = "{" in pattern
            if (templated and uri.startswith(prefix) and len(uri) > len(prefix)) or uri == pattern:
                text = res["fn"](uri[len(prefix):] if templated else None, ctx)
                return complete(contents=[{"uri": uri, "mimeType": "application/json", "text": json.dumps(text)}],
                                ttlMs=res["ttlMs"], cacheScope=res["cacheScope"])
        raise McpError(INVALID_PARAMS, "resource not found", data={"uri": uri})

    def _prompts_list(self, ctx: Context) -> dict:
        items = [{"name": n, "description": p["description"], "arguments": p["arguments"]}
                 for n, p in sorted(self.prompts.items())]
        return self._cacheable(prompts=items)

    def _prompts_get(self, ctx: Context) -> dict:
        prompt = self.prompts.get(ctx.params.get("name", ""))
        if not prompt:
            raise McpError(INVALID_PARAMS, "unknown prompt")
        args = ctx.params.get("arguments", {})
        missing = [a["name"] for a in prompt["arguments"] if a.get("required") and a["name"] not in args]
        if missing:
            raise McpError(INVALID_PARAMS, f"missing arguments: {missing}")
        text = prompt["fn"](args)
        return complete(description=prompt["description"],
                        messages=[{"role": "user", "content": {"type": "text", "text": text}}])

    # ---- transport ----------------------------------------------------
    def handle(self, body: dict, headers: dict[str, str], principal: Any = None) -> dict:
        method, params = body.get("method"), body.get("params")
        if body.get("jsonrpc") != "2.0" or not isinstance(method, str) or not isinstance(params, dict):
            raise McpError(INVALID_REQUEST, "invalid JSON-RPC request", 400)
        meta = params.get("_meta")
        if not isinstance(meta, dict) or META + "protocolVersion" not in meta \
                or not isinstance(meta.get(META + "clientCapabilities"), dict):
            raise McpError(INVALID_PARAMS, "missing required _meta fields", 400)
        version = meta[META + "protocolVersion"]
        if headers.get("mcp-protocol-version") != version:
            raise McpError(HEADER_MISMATCH, "MCP-Protocol-Version missing or mismatched", 400)
        if headers.get("mcp-method") != method:
            raise McpError(HEADER_MISMATCH, "Mcp-Method missing or mismatched", 400)
        if method in NAME_FIELD:
            name = headers.get("mcp-name")
            if name is None or decode_header(name) != params.get(NAME_FIELD[method]):
                raise McpError(HEADER_MISMATCH, "Mcp-Name missing or mismatched", 400)
        if version != PROTOCOL_VERSION:
            raise McpError(UNSUPPORTED_VERSION, "unsupported protocol version", 400,
                           {"supported": [PROTOCOL_VERSION], "requested": version})
        handler = self.methods.get(method)
        if not handler:
            raise McpError(METHOD_NOT_FOUND, "method not found", 404)
        result = handler(Context(params, meta[META + "clientCapabilities"], principal))
        result.setdefault("_meta", {})[META + "serverInfo"] = self.info
        return result

    def create_app(self, allowed_origins: tuple[str, ...] = ("http://localhost:8000",)) -> FastAPI:
        app = FastAPI(title=self.info["name"])

        @app.post("/mcp")
        async def endpoint(request: Request) -> Response:
            origin = request.headers.get("origin")
            if origin and origin not in allowed_origins:
                return Response(status_code=403)
            request_id = None
            try:
                try:
                    body = await request.json()
                except ValueError as exc:
                    raise McpError(PARSE_ERROR, "parse error", 400) from exc
                if not isinstance(body, dict):
                    raise McpError(INVALID_REQUEST, "batching is not supported", 400)
                principal = self.authenticator(request) if self.authenticator else None
                if "id" not in body:
                    return Response(status_code=202)
                request_id = body["id"]
                headers = {k.lower(): v for k, v in request.headers.items()}
                result = await run_in_threadpool(self.handle, body, headers, principal)
                return JSONResponse({"jsonrpc": "2.0", "id": request_id, "result": result})
            except McpError as err:
                error = {"code": err.code, "message": err.message}
                if err.data is not None:
                    error["data"] = err.data
                return JSONResponse({"jsonrpc": "2.0", "id": request_id, "error": error},
                                    status_code=err.status, headers=err.headers)
            except Exception:  # never leak internals to the caller
                log.exception("unhandled error")
                return JSONResponse({"jsonrpc": "2.0", "id": request_id,
                                     "error": {"code": INTERNAL_ERROR, "message": "internal error"}}, status_code=500)
        return app
