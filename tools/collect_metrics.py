from __future__ import annotations

import argparse
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_tests_if_needed(skip_tests: bool) -> None:
    if not skip_tests:
        subprocess.run([sys.executable, str(ROOT / "tools" / "run_tests.py")], check=True)


def parse_junit(junit_path: Path) -> dict[str, int]:
    tree = ET.parse(junit_path)
    suite = tree.getroot()
    tests = int(suite.attrib.get("tests", 0))
    failures = int(suite.attrib.get("failures", 0))
    errors = int(suite.attrib.get("errors", 0))
    return {
        "tests_total": tests,
        "tests_passed": tests - failures - errors,
        "tests_failed": failures + errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect verified repository metrics.")
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args()

    run_tests_if_needed(args.skip_tests)

    junit_info = parse_junit(ROOT / "junit.xml")
    cov_data = json.loads((ROOT / "coverage.json").read_text(encoding="utf-8"))
    cov = cov_data["totals"]
    exp01 = json.loads(
        (ROOT / "docs" / "experiments" / "exp01_phantom_margin_shock.json").read_text(
            encoding="utf-8"
        )
    )
    exp02 = json.loads(
        (ROOT / "docs" / "experiments" / "exp02_allocation_method_sign_flips.json").read_text(
            encoding="utf-8"
        )
    )
    exp03 = json.loads(
        (ROOT / "docs" / "experiments" / "exp03_essbase_sql_conservation.json").read_text(
            encoding="utf-8"
        )
    )

    by_bu_e1 = {row["bu_code"]: row for row in exp01["shocks"]}
    summary = exp01["summary"]
    metrics = {
        "project": "cost-allocation-waterfall-auditor",
        "quality": {
            "tests_total": junit_info["tests_total"],
            "tests_passed": junit_info["tests_passed"],
            "tests_failed": junit_info["tests_failed"],
            "line_coverage_pct": cov["percent_covered"],
            "covered_lines": cov["covered_lines"],
            "total_lines": cov["executable_lines"],
        },
        "scope": {
            "business_unit_count": summary["bu_count"],
            "shared_pool_count": summary["pool_count"],
            "total_shared_cost_usd": exp03["sql_q2_shared_pool_usd"],
            "essbase_rules_parsed": exp03["essbase_rules_parsed"],
            "max_conservation_drift_usd": exp03["conservation_drift_usd"],
            "resolution_floor_pct": exp01["resolution_floor_pct"],
        },
        "phantom_shock": {
            "unchanged_bu_count": len(summary["phantom_shock_bus"]),
            "total_phantom_shock_abs_usd": summary["total_phantom_shock_abs_usd"],
            "payments_peer_shock_usd": by_bu_e1["BU-PAYMENTS-MERCH"][
                "external_denominator_shock_usd"
            ],
            "wealth_peer_shock_usd": by_bu_e1["BU-WEALTH-MGMT"][
                "external_denominator_shock_usd"
            ],
            "treasury_peer_shock_usd": by_bu_e1["BU-TREASURY-MKTS"][
                "external_denominator_shock_usd"
            ],
            "treasury_own_change_usd": by_bu_e1["BU-TREASURY-MKTS"][
                "own_operating_change_usd"
            ],
        },
        "method_sensitivity": {
            "sign_flip_count": exp02["sign_flip_count"],
            "sign_flip_ratio": f"{exp02['sign_flip_count']}/5",
            "max_method_spread_usd": summary["max_method_spread_usd"],
            "max_step_down_order_spread_usd": exp02["max_step_down_order_spread_usd"],
            "step_down_orders_tested": 6,
        },
    }

    out = ROOT / "docs" / "metrics.json"
    out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {out} ({junit_info['tests_passed']}/{junit_info['tests_total']} tests, "
        f"{cov['percent_covered']:.2f}% coverage)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
