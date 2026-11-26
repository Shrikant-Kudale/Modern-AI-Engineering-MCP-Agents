"""W3C trace context through MCP _meta, spans and regression detection."""
from __future__ import annotations

import contextlib
import contextvars
import re
import secrets
import time
from dataclasses import dataclass, field
from statistics import quantiles
from typing import Iterator

TRACEPARENT = re.compile(r"^00-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$")


@dataclass
class Span:
    name: str
    trace_id: str
    span_id: str
    parent_id: str | None
    attributes: dict = field(default_factory=dict)
    duration_ms: float = 0.0
    error: str | None = None


current: contextvars.ContextVar[Span | None] = contextvars.ContextVar("span", default=None)
finished: list[Span] = []


def extract(meta: dict) -> tuple[str, str] | None:
    match = TRACEPARENT.match(str(meta.get("traceparent", "")))
    if not match or set(match[1]) == {"0"} or set(match[2]) == {"0"}:
        return None
    return match[1], match[2]


def inject(meta: dict) -> dict:
    span = current.get()
    return {**meta, "traceparent": f"00-{span.trace_id}-{span.span_id}-01"} if span else dict(meta)


@contextlib.contextmanager
def start(name: str, meta: dict | None = None, **attributes: object) -> Iterator[Span]:
    parent = current.get()
    remote = extract(meta) if meta else None
    trace_id, parent_id = remote or ((parent.trace_id, parent.span_id) if parent else (secrets.token_hex(16), None))
    span = Span(name, trace_id, secrets.token_hex(8), parent_id, dict(attributes))
    token, begin = current.set(span), time.perf_counter()
    try:
        yield span
    except Exception as exc:
        span.error = type(exc).__name__
        raise
    finally:
        span.duration_ms = (time.perf_counter() - begin) * 1000
        current.reset(token)
        finished.append(span)


def p95(values: list[float]) -> float:
    return quantiles(values, n=20, method="inclusive")[-1]


def regressions(baseline: dict[str, list[float]], recent: dict[str, list[float]],
                ratio: float = 1.2, min_samples: int = 20) -> list[str]:
    alerts = []
    for metric, base in baseline.items():
        now = recent.get(metric, [])
        if len(base) >= min_samples and len(now) >= min_samples and p95(now) > ratio * p95(base):
            alerts.append(f"{metric}: p95 {p95(base):.0f} -> {p95(now):.0f}")
    return alerts


if __name__ == "__main__":
    with start("agent.run"):
        wire = inject({})
    with start("mcp.server tools/call", meta=wire, tool="get_order") as server_span:
        server_span.attributes.update(input_tokens=812, output_tokens=96)
    print([(s.name, s.trace_id[:8], s.parent_id) for s in finished])
    print(regressions({"latency_ms": [100.0] * 30}, {"latency_ms": [180.0] * 30}))
