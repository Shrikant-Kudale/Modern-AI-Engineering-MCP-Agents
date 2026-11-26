"""Synthetic data filtering, DPO pair construction and DPO loss."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Callable

LABELS = {"billing", "access", "hardware"}


def valid(label: str) -> bool:
    return label in LABELS


def distill(prompts: list[str], teacher: Callable[[str], str], check: Callable[[str], bool] = valid) -> list[dict]:
    seen, rows = set(), []
    for prompt in prompts:
        key = " ".join(prompt.lower().split())
        if key in seen:
            continue
        seen.add(key)
        output = teacher(prompt).strip().lower()
        if check(output):
            rows.append({"prompt": prompt, "completion": output})
    return rows


def split(rows: list[dict], holdout_pct: int = 20) -> tuple[list[dict], list[dict]]:
    train, held = [], []
    for row in rows:
        bucket = int(hashlib.sha256(row["prompt"].lower().encode()).hexdigest(), 16) % 100
        (held if bucket < holdout_pct else train).append(row)
    return train, held


def dpo_pair(prompt: str, chosen: str, rejected: str) -> dict | None:
    if chosen.strip() == rejected.strip():
        return None
    return {"prompt": prompt, "chosen": chosen, "rejected": rejected}


def dpo_loss(logp_w: float, ref_w: float, logp_l: float, ref_l: float, beta: float = 0.1) -> float:
    z = beta * ((logp_w - ref_w) - (logp_l - ref_l))
    return math.log1p(math.exp(-z)) if z > 0 else -z + math.log1p(math.exp(z))


def lora_params(layer_shapes: list[tuple[int, int]], rank: int) -> int:
    return sum(rank * (inp + out) for inp, out in layer_shapes)


if __name__ == "__main__":
    lines = Path(__file__).with_name("seed_tasks.jsonl").read_text(encoding="utf-8").splitlines()
    seeds = [json.loads(line) for line in lines if line.strip()]
    teacher = {s["prompt"]: s["teacher_label"] for s in seeds}
    data = distill([s["prompt"] for s in seeds], teacher.__getitem__)
    print(split(data))
    print(dpo_loss(-5, -6, -9, -8), lora_params([(4096, 4096)] * 32, 16))
