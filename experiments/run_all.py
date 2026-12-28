"""Run all three deterministic cost-allocation experiments."""

from __future__ import annotations

from experiments import (
    exp01_phantom_margin_shock,
    exp02_allocation_method_sign_flips,
    exp03_essbase_sql_conservation,
)


def main() -> int:
    e1 = exp01_phantom_margin_shock.run()
    e2 = exp02_allocation_method_sign_flips.run()
    e3 = exp03_essbase_sql_conservation.run()
    s = e1["summary"]
    print(f"exp01: phantom erosion=${s['total_phantom_shock_abs_usd']:,.2f} across 2 unchanged BUs")
    spread = e2["max_step_down_order_spread_usd"]
    print(f"exp02: sign flips={e2['sign_flip_count']}/5 | max step spread=${spread:,.2f}")
    print(f"exp03: rules={e3['essbase_rules_parsed']} | drift=${e3['conservation_drift_usd']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
