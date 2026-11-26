"""Read-only order server with validated tools, templated resources and cache hints."""
from __future__ import annotations

import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Day-11"))
from mcp_core import INVALID_PARAMS, McpError, McpServer, ToolError  # noqa: E402

DB = Path(os.getenv("ORDERS_DB", Path(__file__).with_name("orders.db")))
SEED = [("ORD-000101", "Meera Traders", "shipped", 18500.0), ("ORD-000102", "Kaveri Foods", "pending", 4200.0),
        ("ORD-000103", "Meera Traders", "delayed", 9900.0)]


def seed() -> None:
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY, customer TEXT, status TEXT, total REAL)")
        con.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?)", SEED)


def query(sql: str, params: tuple) -> list[dict]:
    try:
        with closing(sqlite3.connect(f"{DB.resolve().as_uri()}?mode=ro", uri=True, timeout=2)) as con:
            con.row_factory = sqlite3.Row
            return [dict(row) for row in con.execute(sql, params)]
    except sqlite3.OperationalError as exc:
        raise ToolError("order database unavailable, retry shortly") from exc


seed()
server = McpServer("orders", instructions="Read-only order lookup.")


@server.tool("get_order", "Fetch one order by id", {
    "$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object",
    "properties": {"order_id": {"type": "string", "pattern": "^ORD-[0-9]{6}$"}},
    "required": ["order_id"], "additionalProperties": False})
def get_order(args, ctx):
    rows = query("SELECT * FROM orders WHERE id = ?", (args["order_id"],))
    if not rows:
        raise ToolError("order not found")
    return rows[0]


@server.tool("search_orders", "List orders by status", {
    "type": "object",
    "properties": {"status": {"enum": ["pending", "shipped", "delayed"]},
                   "limit": {"type": "integer", "minimum": 1, "maximum": 50}},
    "required": ["status"], "additionalProperties": False})
def search_orders(args, ctx):
    rows = query("SELECT * FROM orders WHERE status = ? ORDER BY id LIMIT ?",
                 (args["status"], args.get("limit", 10)))
    return {"orders": rows, "count": len(rows)}


@server.resource("orders://{id}", "Order record", ttl_ms=15_000, scope="private")
def order_resource(order_id, ctx):
    rows = query("SELECT * FROM orders WHERE id = ?", (order_id,))
    if not rows:
        raise McpError(INVALID_PARAMS, "resource not found")
    return rows[0]


app = server.create_app()
