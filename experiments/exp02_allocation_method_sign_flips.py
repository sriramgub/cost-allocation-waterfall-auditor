"""Experiment 2: Compare Direct, all 6 Step-Down orders, and Reciprocal Q2 margins."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

from allocation_auditor.config import load_policy
from allocation_auditor.engine import allocate_direct, allocate_reciprocal, allocate_step_down
from allocation_auditor.fixture import generate_quarterly_snapshots

OUT_PATH = (
    Path(__file__).resolve().parents[1]
    / "docs"
    / "experiments"
    / "exp02_allocation_method_sign_flips.json"
)


def run() -> dict[str, object]:
    policy = load_policy()
    _, (q2_bus, q2_pools) = generate_quarterly_snapshots(policy.fiscal_year)
    d_map = {r.bu_code: r for r in allocate_direct(q2_bus, q2_pools)}
    r_map = {r.bu_code: r for r in allocate_reciprocal(q2_bus, q2_pools)}
    pool_codes = [p.pool_code for p in q2_pools]
    step_maps = {
        ">".join(perm): {
            r.bu_code: r for r in allocate_step_down(q2_bus, q2_pools, pool_order=perm)
        }
        for perm in itertools.permutations(pool_codes)
    }

    rows = []
    for bu in q2_bus:
        c = bu.bu_code
        step_vals = [m[c].post_alloc_margin_usd for m in step_maps.values()]
        all_vals = [d_map[c].post_alloc_margin_usd, r_map[c].post_alloc_margin_usd] + step_vals
        rows.append(
            {
                "bu_code": c,
                "pre_alloc_margin_usd": bu.pre_alloc_margin_usd,
                "direct_post_margin_usd": d_map[c].post_alloc_margin_usd,
                "reciprocal_post_margin_usd": r_map[c].post_alloc_margin_usd,
                "step_down_min_margin_usd": min(step_vals),
                "step_down_max_margin_usd": max(step_vals),
                "step_down_order_spread_usd": round(max(step_vals) - min(step_vals), 2),
                "all_methods_spread_usd": round(max(all_vals) - min(all_vals), 2),
                "profitability_sign_flipped": any(v >= 0 for v in all_vals)
                and any(v < 0 for v in all_vals),
            }
        )

    payload = {
        "experiment": "exp02_allocation_method_sign_flips",
        "business_units": rows,
        "sign_flip_count": sum(1 for r in rows if r["profitability_sign_flipped"]),
        "max_step_down_order_spread_usd": max(r["step_down_order_spread_usd"] for r in rows),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    run()
