"""Shadow-mode comparison with a Wilson lower-bound promotion gate."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable


def wilson_lower(successes: int, n: int, z: float = 1.96) -> float:
    if n == 0:
        return 0.0
    p = successes / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - margin) / (1 + z * z / n)


def shadow(cases: list[dict], candidate: Callable[[dict], str]) -> dict:
    agree, disagreements = 0, []
    for case in cases:
        try:
            proposed = candidate(case["input"])
        except Exception as exc:  # shadow failures must never affect operators
            proposed = f"error:{type(exc).__name__}"
        if proposed == case["human_decision"]:
            agree += 1
        else:
            disagreements.append({"id": case["id"], "human": case["human_decision"], "model": proposed})
    return {"n": len(cases), "agreement": agree / len(cases) if cases else 0.0,
            "lower_bound": wilson_lower(agree, len(cases)), "disagreements": disagreements}


def promote(report: dict, min_n: int = 200, min_lower: float = 0.95) -> bool:
    return report["n"] >= min_n and report["lower_bound"] >= min_lower


if __name__ == "__main__":
    lines = Path(__file__).with_name("shadow_cases.jsonl").read_text(encoding="utf-8").splitlines()
    data = [json.loads(line) for line in lines if line.strip()]
    result = shadow(data, lambda x: "hold" if x["status"] == "credit_hold" else "release")
    print(result, "promote:", promote(result))
