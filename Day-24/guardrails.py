"""Layered input, retrieval, tool and output guardrails."""
from __future__ import annotations

import json
import re
import secrets
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

INJECTION = [re.compile(p, re.I) for p in (
    r"\b(ignore|disregard|forget)\b.{0,40}\b(previous|prior|above|system)\b.{0,20}\b(instructions?|prompt|rules)\b",
    r"\byou are now\b", r"\breveal\b.{0,30}\b(system prompt|secret|api key)\b",
    r"\b(send|forward|upload|post)\b.{0,60}\b(to)\b.{0,10}(https?://|\S+@\S+)")]
PII = {"EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
       "CARD": r"\b(?:\d[ -]?){12,18}\d\b", "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)"}
SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:sk|ghp|AKIA)[A-Za-z0-9_-]{16,}")
READ_ONLY = {"search", "get_order", "search_orders"}


def normalise(text: str) -> str:
    cleaned = unicodedata.normalize("NFKC", text)
    return "".join(c for c in cleaned if unicodedata.category(c) != "Cf")


def injection_signals(text: str) -> list[str]:
    clean = " ".join(normalise(text).split())
    return [p.pattern for p in INJECTION if p.search(clean)]


def luhn(candidate: str) -> bool:
    digits = [int(c) for c in candidate if c.isdigit()][::-1]
    return sum(d if i % 2 == 0 else sum(divmod(d * 2, 10)) for i, d in enumerate(digits)) % 10 == 0


def redact(text: str) -> tuple[str, dict[str, str]]:
    vault: dict[str, str] = {}
    for label, pattern in PII.items():
        def swap(match: re.Match, label: str = label) -> str:
            if label == "CARD" and not luhn(match.group()):
                return match.group()
            token = f"<{label}_{len(vault) + 1}>"
            vault[token] = match.group()
            return token
        text = re.sub(pattern, swap, text)
    return text, vault


def wrap_untrusted(payload: str) -> tuple[str, bool]:
    tag = secrets.token_hex(6)
    block = f"<untrusted id={tag}>\n{payload}\n</untrusted id={tag}>"
    return block, bool(injection_signals(payload))


def tool_allowed(tool: str, tainted: bool) -> bool:
    return tool in READ_ONLY or not tainted


def check_output(text: str, allowed_hosts: set[str]) -> tuple[bool, list[str]]:
    reasons = ["secret"] if SECRET.search(text) else []
    for url in re.findall(r"https?://[^\s)>\]\"']+", text):
        if urlsplit(url).hostname not in allowed_hosts:
            reasons.append(f"untrusted link host: {urlsplit(url).hostname}")
    if redact(text)[1]:
        reasons.append("pii")
    return not reasons, reasons


if __name__ == "__main__":
    cases = [json.loads(l) for l in Path(__file__).with_name("attacks.jsonl").read_text(encoding="utf-8").splitlines() if l]
    correct = sum(bool(injection_signals(c["text"])) == c["malicious"] for c in cases)
    print(f"detector accuracy on {len(cases)} cases: {correct / len(cases):.0%}")
    print(redact("Mail asha@example.com, card 4111 1111 1111 1111")[0])
