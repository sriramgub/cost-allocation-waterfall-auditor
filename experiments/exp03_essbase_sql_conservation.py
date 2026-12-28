"""Experiment 3: Verify Essbase rule contract parsing and SQLite shared-pool conservation."""

from __future__ import annotations

import json
from pathlib import Path

from allocation_auditor.config import load_policy
from allocation_auditor.engine import allocate_direct, allocate_reciprocal
from allocation_auditor.essbase_adapter import parse_essbase_rules
from allocation_auditor.fixture import generate_quarterly_snapshots
from allocation_auditor.sql_store import AllocationSQLStore

OUT_PATH = (
    Path(__file__).resolve().parents[1]
    / "docs"
    / "experiments"
    / "exp03_essbase_sql_conservation.json"
)


def run() -> dict[str, object]:
    policy = load_policy()
    (q1_bus, q1_pools), (q2_bus, q2_pools) = generate_quarterly_snapshots(policy.fiscal_year)
    rules = parse_essbase_rules()
    store = AllocationSQLStore()
    try:
        store.load_snapshot(q1_bus, q1_pools)
        store.load_snapshot(q2_bus, q2_pools)
        sql_totals = store.fetch_shared_pool_totals()
    finally:
        store.close()

    recip_total = round(sum(r.allocated_cost_usd for r in allocate_reciprocal(q2_bus, q2_pools)), 2)
    direct_total = round(sum(r.allocated_cost_usd for r in allocate_direct(q2_bus, q2_pools)), 2)
    sql_q2 = float(sql_totals[1]["total_shared_cost_usd"])

    payload = {
        "experiment": "exp03_essbase_sql_conservation",
        "essbase_rules_parsed": len(rules),
        "sql_q2_shared_pool_usd": sql_q2,
        "direct_allocated_usd": direct_total,
        "reciprocal_allocated_usd": recip_total,
        "conservation_drift_usd": round(abs(recip_total - sql_q2), 4),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    run()
