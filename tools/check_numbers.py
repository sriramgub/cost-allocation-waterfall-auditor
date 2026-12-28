from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    metrics_path = ROOT / "docs" / "metrics.json"
    readme_path = ROOT / "README.md"
    if not metrics_path.exists():
        print("FAIL: docs/metrics.json missing.")
        return 1
    if not readme_path.exists():
        print("FAIL: README.md missing.")
        return 1

    m = json.loads(metrics_path.read_text(encoding="utf-8"))
    readme = readme_path.read_text(encoding="utf-8")

    q = m["quality"]
    s = m["scope"]
    p = m["phantom_shock"]
    ms = m["method_sensitivity"]

    required_tokens = [
        f"{q['tests_passed']}",
        f"{q['line_coverage_pct']:.2f}%",
        f"${s['total_shared_cost_usd']:,.2f}",
        f"${s['max_conservation_drift_usd']:.2f}",
        f"{s['resolution_floor_pct']:.2f}%",
        f"${p['total_phantom_shock_abs_usd']:,.2f}",
        f"${abs(p['payments_peer_shock_usd']):,.2f}",
        f"${abs(p['wealth_peer_shock_usd']):,.2f}",
        f"${abs(p['treasury_peer_shock_usd']):,.2f}",
        f"${ms['max_method_spread_usd']:,.2f}",
        f"{ms['sign_flip_ratio']}",
    ]

    missing = [tok for tok in required_tokens if tok not in readme]
    if missing:
        print("FAIL: README.md is missing anchored metric token(s):")
        for tok in missing:
            print(f"  - {tok}")
        return 1

    print(f"PASS: all {len(required_tokens)} anchored metrics verified in README.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
