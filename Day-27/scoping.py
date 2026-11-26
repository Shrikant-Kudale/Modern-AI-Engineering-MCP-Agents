"""Use-case scoring, data-readiness gate and KPI value model."""
from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class KPI(BaseModel):
    name: str
    monthly_volume: int = Field(gt=0)
    baseline_minutes: float = Field(gt=0)
    target_minutes: float = Field(ge=0)
    loaded_cost_per_hour: float = Field(gt=0)
    adoption: float = Field(ge=0, le=1)
    run_cost_per_case: float = Field(ge=0)
    guardrail: str

    def monthly_net_value(self) -> float:
        handled = self.monthly_volume * self.adoption
        saved = handled * (self.baseline_minutes - self.target_minutes) / 60 * self.loaded_cost_per_hour
        return saved - handled * self.run_cost_per_case


class Readiness(BaseModel):
    access: int = Field(ge=0, le=5)
    coverage: int = Field(ge=0, le=5)
    quality: int = Field(ge=0, le=5)
    freshness: int = Field(ge=0, le=5)
    permissions: int = Field(ge=0, le=5)

    def blockers(self) -> list[str]:
        return [name for name, score in self.model_dump().items() if score < 3]


def assess(spec: dict) -> dict:
    kpi, data = KPI(**spec["kpi"]), Readiness(**spec["data_readiness"])
    blockers, value = data.blockers(), kpi.monthly_net_value()
    decision = "fix-data-first" if blockers else "build" if value > spec["min_monthly_value"] else "decline"
    return {"decision": decision, "monthly_net_value": round(value), "blockers": blockers}


if __name__ == "__main__":
    print(assess(yaml.safe_load(Path(__file__).with_name("discovery.yaml").read_text(encoding="utf-8"))))
