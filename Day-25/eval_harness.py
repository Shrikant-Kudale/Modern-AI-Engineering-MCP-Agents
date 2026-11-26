"""RAG and agent evaluation with an injectable judge and threshold gate."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from statistics import mean
from typing import Callable

import yaml

Judge = Callable[[str, str], bool]
STOP = {"the", "a", "an", "is", "are", "of", "to", "and", "in", "on", "for", "what", "how", "do", "does", "be"}


def terms(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


def lexical_judge(claim: str, evidence: str) -> bool:
    c, e = terms(claim), terms(evidence)
    return bool(c) and {t for t in c if t.isdigit()} <= e and len(c & e) / len(c) >= 0.6


def claims(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def share(items: list[str], evidence: str, judge: Judge) -> float:
    return mean(judge(i, evidence) for i in items) if items else 0.0


def context_precision(reference: str, contexts: list[str], judge: Judge) -> float:
    hits, scores = 0, []
    for k, context in enumerate(contexts, 1):
        if any(judge(claim, context) for claim in claims(reference)):
            hits += 1
            scores.append(hits / k)
    return mean(scores) if scores else 0.0


def evaluate(row: dict, judge: Judge = lexical_judge) -> dict:
    evidence = " ".join(row["contexts"])
    q = terms(row["question"])
    return {
        "context_precision": context_precision(row["reference"], row["contexts"], judge),
        "context_recall": share(claims(row["reference"]), evidence, judge),
        "faithfulness": share(claims(row["answer"]), evidence, judge),
        "answer_relevance": len(q & terms(row["answer"])) / len(q) if q else 0.0,
        "tool_accuracy": float(row["tool_called"] == row["tool_expected"])}


def run(dataset: Path, thresholds: dict, judge: Judge = lexical_judge) -> tuple[dict, list[str]]:
    rows = [json.loads(l) for l in dataset.read_text(encoding="utf-8").splitlines() if l.strip()]
    if not rows:
        raise ValueError("empty dataset")
    results = [evaluate(r, judge) for r in rows]
    summary = {m: round(mean(r[m] for r in results), 3) for m in results[0]}
    return summary, [m for m, floor in thresholds.items() if summary[m] < floor]


if __name__ == "__main__":
    here = Path(__file__).parent
    limits = yaml.safe_load((here / "eval.yaml").read_text(encoding="utf-8"))["thresholds"]
    report, failed = run(here / "golden.jsonl", limits)
    print(json.dumps({"metrics": report, "failed": failed}, indent=2))
    sys.exit(1 if failed else 0)
