"""Capstone release gate: behaviour checks plus Day-25 RAG metrics."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from copilot import KNOWLEDGE, handle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Day-25"))
from eval_harness import evaluate  # noqa: E402


def main() -> int:
    lines = (HERE / "golden.jsonl").read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    failures, faithfulness, recall = [], [], []
    for case in cases:
        result = handle(case["question"])
        contexts = [KNOWLEDGE[s] for s in result["sources"]]
        score = evaluate({"question": case["question"], "reference": case["reference"], "contexts": contexts,
                          "answer": KNOWLEDGE[result["sources"][0]], "tool_called": "", "tool_expected": ""})
        faithfulness.append(score["faithfulness"])
        recall.append(score["context_recall"])
        missing = [s for s in case["expect_steps"] if s not in result["steps"]]
        approval_ok = bool(result["approval_id"]) == case["expect_approval"]
        if missing or not approval_ok:
            failures.append({"id": case["id"], "missing_steps": missing, "approval_ok": approval_ok})
    report = {"cases": len(cases), "failures": failures,
              "faithfulness": sum(faithfulness) / len(cases), "context_recall": sum(recall) / len(cases)}
    print(json.dumps(report, indent=2))
    return 1 if failures or report["faithfulness"] < 0.85 or report["context_recall"] < 0.8 else 0


if __name__ == "__main__":
    sys.exit(main())
