"""HTTP surface for the capstone (localhost prototype, no authentication)."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from copilot import approve, handle

app = FastAPI(title="fde-copilot")


class Ticket(BaseModel):
    text: str = Field(min_length=3, max_length=4000)


class Decision(BaseModel):
    approver: str = Field(min_length=2)


@app.post("/tickets")
def create(ticket: Ticket) -> dict:
    return handle(ticket.text)


@app.post("/approvals/{approval_id}")
def decide(approval_id: str, decision: Decision) -> dict:
    try:
        return {"result": approve(approval_id, decision.approver)}
    except KeyError as exc:
        raise HTTPException(404, "unknown approval") from exc
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc


@app.get("/healthz")
def health() -> dict:
    return {"status": "ok"}
