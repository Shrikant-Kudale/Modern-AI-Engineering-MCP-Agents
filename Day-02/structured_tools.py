"""Schema + Pydantic validation with a bounded repair loop for tool calls."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Literal

from jsonschema import Draft202012Validator
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

SCHEMA = json.loads((Path(__file__).parent / "schemas" / "refund_tool.schema.json").read_text(encoding="utf-8"))
Model = Callable[[str], str]


class Refund(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(pattern=r"^ORD-\d{6}$")
    amount: float = Field(gt=0, le=10_000)
    currency: Literal["INR", "USD", "EUR"]
    reason: str = Field(min_length=5, max_length=300)
    approver: str | None = None

    @model_validator(mode="after")
    def large_refunds_need_approval(self) -> "Refund":
        limit = {"INR": 5000, "USD": 100, "EUR": 100}[self.currency]
        if self.amount > limit and not self.approver:
            raise ValueError(f"amount above {limit} {self.currency} requires an approver")
        return self


def check(raw: str) -> tuple[Refund | None, list[str]]:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        return None, [f"invalid JSON: {exc.msg} at char {exc.pos}"]
    errors = [f"{e.json_path}: {e.message}" for e in Draft202012Validator(SCHEMA).iter_errors(data)]
    if errors:
        return None, errors
    try:
        return Refund.model_validate(data), []
    except ValidationError as exc:
        return None, [err["msg"] for err in exc.errors()]


def call_with_repair(model: Model, prompt: str, max_attempts: int = 3) -> Refund:
    message = prompt
    errors: list[str] = []
    for _ in range(max_attempts):
        parsed, errors = check(model(message))
        if parsed:
            return parsed
        message = f"{prompt}\nYour last output was rejected:\n- " + "\n- ".join(errors)
    raise RuntimeError(f"no valid tool call after {max_attempts} attempts: {errors}")


def scripted_model() -> Model:
    replies = iter([
        '{"order_id": "123", "amount": -4, "currency": "INR", "reason": "damaged"}',
        '{"order_id": "ORD-004211", "amount": 1499, "currency": "INR", "reason": "damaged item"}',
    ])
    return lambda _prompt: next(replies)


if __name__ == "__main__":
    print(call_with_repair(scripted_model(), "Refund the damaged item on order 4211."))
