"""Anti-corruption layer over a legacy-style database, exposed through MCP."""
from __future__ import annotations

import sqlite3
import sys
import threading
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Day-11"))
from mcp_core import McpServer, ToolError  # noqa: E402

DB = HERE / "legacy.db"
STATUS = {"A": "active", "H": "credit_hold", "X": "closed"}


def seed() -> None:
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS CUSTMAST(CUSTNO TEXT PRIMARY KEY, CNAME TEXT, STS TEXT,"
                    " BALPAISE INTEGER, LSTORD TEXT)")
        con.executemany("INSERT OR IGNORE INTO CUSTMAST VALUES (?,?,?,?,?)", [
            ("0000042", "KAVERI FOODS      ", "H", 1250050, "20260814"),
            ("0000043", "MEERA TRADERS     ", "A", 0, "00000000")])


class Breaker:
    def __init__(self, failures: int = 3, reset_s: float = 30) -> None:
        self.limit, self.reset, self.count, self.opened = failures, reset_s, 0, 0.0
        self.lock = threading.Lock()

    def call(self, fn):
        with self.lock:
            if self.count >= self.limit and time.monotonic() - self.opened < self.reset:
                raise ToolError("legacy system temporarily unavailable")
        try:
            result = fn()
        except sqlite3.Error as exc:
            with self.lock:
                self.count, self.opened = self.count + 1, time.monotonic()
            raise ToolError("legacy read failed") from exc
        with self.lock:
            self.count = 0
        return result


def parse_date(raw: str) -> str | None:
    try:
        return datetime.strptime(raw, "%Y%m%d").date().isoformat()
    except ValueError:
        return None


def to_domain(row: tuple) -> dict:
    number, name, status, paise, last = row
    return {"customer_id": number, "name": name.strip().title(), "status": STATUS.get(status, "unknown"),
            "balance_inr": f"{paise // 100}.{paise % 100:02d}" if paise >= 0 else f"-{-paise // 100}.{-paise % 100:02d}",
            "last_order": parse_date(last)}


breaker = Breaker()


def fetch(customer_id: str) -> dict:
    def read() -> tuple | None:
        with closing(sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True, timeout=2)) as con:
            return con.execute("SELECT * FROM CUSTMAST WHERE CUSTNO=?", (customer_id,)).fetchone()
    row = breaker.call(read)
    if not row:
        raise ToolError("customer not found")
    return to_domain(row)


seed()
server = McpServer("legacy-erp")


@server.tool("get_customer", "Look up a customer account", {
    "type": "object", "properties": {"customer_id": {"type": "string", "pattern": "^[0-9]{7}$"}},
    "required": ["customer_id"], "additionalProperties": False})
def get_customer(args, ctx):
    return fetch(args["customer_id"])


app = server.create_app()

if __name__ == "__main__":
    print(fetch("0000042"))
