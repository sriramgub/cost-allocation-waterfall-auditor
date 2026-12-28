"""Command-line interface for corporate cost-allocation waterfall audits.

Exit codes:
  0: Audit clean, or --allow-faults explicitly supplied.
  1: Invalid arguments, missing policy file, or Essbase contract error.
  2: Phantom margin shocks or method-induced profitability sign flips detected.
"""

from __future__ import annotations

import argparse
import json
import sys

from allocation_auditor.config import load_policy
from allocation_auditor.engine import (
    allocate_direct,
    allocate_reciprocal,
    analyze_phantom_shocks,
    run_allocation_audit,
)
from allocation_auditor.errors import AllocationAuditorError
from allocation_auditor.fixture import generate_quarterly_snapshots


def _fmt_usd(amount: float, signed: bool = True) -> str:
    if amount < 0:
        return f"-${abs(amount):,.2f}"
    sign = "+" if (signed and amount > 0) else ""
    return f"{sign}${amount:,.2f}"


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="alloc-audit",
        description="Audit Direct, Step-Down, and Reciprocal cost allocations.",
    )
    parser.add_argument("--policy", default=None, help="Optional policy.json override.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Run phantom-shock and method sign-flip audit.")
    p_audit.add_argument("--allow-faults", action="store_true", help="Exit 0 even on faults.")
    p_audit.add_argument("--json", action="store_true", help="Emit audit summary as JSON.")

    sub.add_parser("methods", help="Compare Direct vs. Reciprocal Q2 post-allocation margins.")
    sub.add_parser("shocks", help="Show Q2 vs. Q1 own-change vs. peer-denominator shock.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        policy = load_policy(args.policy)
        (q1_bus, q1_pools), (q2_bus, q2_pools) = generate_quarterly_snapshots(
            fiscal_year=policy.fiscal_year
        )

        if args.command == "audit":
            summary = run_allocation_audit(q1_bus, q1_pools, q2_bus, q2_pools, policy=policy)
            if args.json:
                print(json.dumps(summary.__dict__, indent=2))
            else:
                print("COST ALLOCATION WATERFALL AUDITOR (DIRECT VS. STEP-DOWN VS. RECIPROCAL)")
                print("=" * 78)
                shared = _fmt_usd(summary.total_shared_cost_q2_usd, signed=False)
                print(
                    f"Scope: {summary.bu_count} BUs | {summary.pool_count} shared pools | "
                    f"Shared Pool Total: {shared} | "
                    f"Max Drift: ${summary.max_conservation_drift_usd:.2f}"
                )
                print("-" * 78)
                print(
                    f"Max Direct/Step-Down/Reciprocal Spread: "
                    f"{_fmt_usd(summary.max_method_spread_usd, signed=False)}"
                )
                print(
                    f"Max Step-Down Order Spread (6 orders):  "
                    f"{_fmt_usd(summary.max_step_down_order_spread_usd, signed=False)}"
                )
                print(
                    f"Method-Induced Profitability Sign Flips: "
                    f"{len(summary.method_sign_flip_bus)}/{summary.bu_count} "
                    f"({', '.join(summary.method_sign_flip_bus) or 'none'})"
                )
                print(
                    f"Zero-Change BUs Hit by Phantom Shock:   "
                    f"{len(summary.phantom_shock_bus)}/{summary.bu_count} "
                    f"({', '.join(summary.phantom_shock_bus) or 'none'})"
                )
                print(
                    f"Zero-Change BUs Flipping to Loss:       "
                    f"{len(summary.phantom_sign_flip_bus)}/{summary.bu_count} "
                    f"({', '.join(summary.phantom_sign_flip_bus) or 'none'})"
                )
                print(
                    f"Total Phantom Margin Erosion (Unchanged BUs): "
                    f"{_fmt_usd(summary.total_phantom_shock_abs_usd, signed=False)}"
                )
            if summary.fault_count > 0 and not args.allow_faults:
                return 2
            return 0

        if args.command == "methods":
            d_map = {r.bu_code: r for r in allocate_direct(q2_bus, q2_pools)}
            r_map = {r.bu_code: r for r in allocate_reciprocal(q2_bus, q2_pools)}
            hdr = (
                f"{'Business Unit':<22} {'Pre-Alloc':>14} "
                f"{'Direct Post':>15} {'Recip Post':>15} {'Delta':>13}"
            )
            print(hdr)
            print("-" * 82)
            for bu in q2_bus:
                d_res, r_res = d_map[bu.bu_code], r_map[bu.bu_code]
                diff = r_res.post_alloc_margin_usd - d_res.post_alloc_margin_usd
                print(
                    f"{bu.bu_code:<22} {_fmt_usd(bu.pre_alloc_margin_usd):>14} "
                    f"{_fmt_usd(d_res.post_alloc_margin_usd):>15} "
                    f"{_fmt_usd(r_res.post_alloc_margin_usd):>15} {_fmt_usd(diff):>13}"
                )
            return 0

        if args.command == "shocks":
            shocks = analyze_phantom_shocks(q1_bus, q1_pools, q2_bus, q2_pools)
            hdr = (
                f"{'Business Unit':<22} {'Q1 Margin':>14} "
                f"{'Q2 Margin':>14} {'Own Chg':>13} {'Peer Shock':>14}"
            )
            print(hdr)
            print("-" * 80)
            for s in shocks:
                print(
                    f"{s.bu_code:<22} {_fmt_usd(s.q1_post_margin_usd):>14} "
                    f"{_fmt_usd(s.q2_post_margin_usd):>14} "
                    f"{_fmt_usd(s.own_operating_change_usd):>13} "
                    f"{_fmt_usd(s.external_denominator_shock_usd):>14}"
                )
            return 0

        return 0
    except AllocationAuditorError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
