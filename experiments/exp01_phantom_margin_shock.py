"""Experiment 1: Quantify cross-unit phantom margin erosion on unchanged BUs."""

from __future__ import annotations

import json
from pathlib import Path

from allocation_auditor.config import load_policy
from allocation_auditor.engine import analyze_phantom_shocks, run_allocation_audit
from allocation_auditor.fixture import generate_quarterly_snapshots

OUT_PATH = (
    Path(__file__).resolve().parents[1]
    / "docs"
    / "experiments"
    / "exp01_phantom_margin_shock.json"
)


def run() -> dict[str, object]:
    policy = load_policy()
    (q1_bus, q1_pools), (q2_bus, q2_pools) = generate_quarterly_snapshots(policy.fiscal_year)
    summary = run_allocation_audit(q1_bus, q1_pools, q2_bus, q2_pools, policy=policy)
    shocks = analyze_phantom_shocks(q1_bus, q1_pools, q2_bus, q2_pools)
    payload = {
        "experiment": "exp01_phantom_margin_shock",
        "summary": summary.__dict__,
        "shocks": [s.__dict__ for s in shocks],
        "resolution_floor_pct": round(100.0 / len(shocks), 2),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    run()
