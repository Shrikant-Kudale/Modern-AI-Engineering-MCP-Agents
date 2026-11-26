"""Query rewriting strategies with an injectable LLM."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable

from pydantic import BaseModel

LLM = Callable[[str], str]
PROMPTS = json.loads(Path(__file__).with_name("prompts.json").read_text(encoding="utf-8"))
REGIONS = {"india": "IN", "germany": "DE", "united states": "US"}


class SelfQuery(BaseModel):
    text: str
    region: str | None = None
    min_year: int | None = None


def self_query(query: str) -> SelfQuery:
    result = SelfQuery(text=query)
    for name, code in REGIONS.items():
        pattern = rf"\b(?:in|for)\s+{name}\b"
        if re.search(pattern, result.text, re.I):
            result.region = code
            result.text = re.sub(pattern, "", result.text, flags=re.I)
    year = re.search(r"\bsince\s+(20\d{2})\b", result.text, re.I)
    if year:
        result.min_year = int(year.group(1))
        result.text = result.text.replace(year.group(0), "")
    result.text = " ".join(result.text.split())
    return result


def json_list(llm: LLM, prompt: str, limit: int) -> list[str]:
    try:
        items = json.loads(llm(prompt))
    except json.JSONDecodeError:
        return []
    if not isinstance(items, list):
        return []
    return [s.strip() for s in items if isinstance(s, str) and s.strip()][:limit]


def transform(query: str, llm: LLM, strategies: list[str], limit: int = 3) -> dict:
    parsed = self_query(query)
    fanout = [parsed.text]
    if "hyde" in strategies:
        fanout.append(llm(PROMPTS["hyde"].format(q=parsed.text)))
    if "step_back" in strategies:
        fanout.append(llm(PROMPTS["step_back"].format(q=parsed.text)))
    for name in ("multi_query", "decompose"):
        if name in strategies:
            fanout += json_list(llm, PROMPTS[name].format(q=parsed.text, n=limit), limit)
    unique = list(dict.fromkeys(q.strip() for q in fanout if q.strip()))
    return {"filters": parsed.model_dump(exclude={"text"}, exclude_none=True), "queries": unique}


def stub_llm(prompt: str) -> str:
    if "JSON array" in prompt:
        return '["parental leave duration", "parental leave eligibility"]'
    if "broader" in prompt:
        return "What principles govern employee leave?"
    return "Employees are entitled to parental leave after meeting eligibility rules."


if __name__ == "__main__":
    print(transform("parental leave for India since 2025", stub_llm, ["hyde", "step_back", "multi_query"]))
