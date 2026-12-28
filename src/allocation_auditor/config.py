"""Loads and validates cost allocation policy thresholds from config/policy.json."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from allocation_auditor.errors import PolicyConfigError

DEFAULT_POLICY_PATH = Path(__file__).resolve().parents[2] / "config" / "policy.json"


@dataclass(frozen=True)
class AllocationPolicy:
    """Validated runtime policy thresholds for allocation waterfall audits."""

    seed: int
    fiscal_year: int
    currency: str
    conservation_tolerance_usd: float
    phantom_shock_alert_usd: float
    method_spread_alert_usd: float
    min_coverage_line_pct: float


def load_policy(path: Path | str | None = None) -> AllocationPolicy:
    """Read and validate policy.json."""
    target = Path(path) if path is not None else DEFAULT_POLICY_PATH
    if not target.exists():
        raise PolicyConfigError(f"Policy file not found: {target}")
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise PolicyConfigError(f"Malformed JSON in policy file: {exc}") from exc

    required = [
        "seed",
        "fiscal_year",
        "currency",
        "conservation_tolerance_usd",
        "phantom_shock_alert_usd",
        "method_spread_alert_usd",
        "min_coverage_line_pct",
    ]
    missing = [k for k in required if k not in raw]
    if missing:
        raise PolicyConfigError(f"Missing policy keys: {', '.join(missing)}")

    if float(raw["conservation_tolerance_usd"]) < 0:
        raise PolicyConfigError("conservation_tolerance_usd cannot be negative")
    if float(raw["phantom_shock_alert_usd"]) <= 0:
        raise PolicyConfigError("phantom_shock_alert_usd must be positive")
    if float(raw["method_spread_alert_usd"]) <= 0:
        raise PolicyConfigError("method_spread_alert_usd must be positive")

    return AllocationPolicy(
        seed=int(raw["seed"]),
        fiscal_year=int(raw["fiscal_year"]),
        currency=str(raw["currency"]),
        conservation_tolerance_usd=float(raw["conservation_tolerance_usd"]),
        phantom_shock_alert_usd=float(raw["phantom_shock_alert_usd"]),
        method_spread_alert_usd=float(raw["method_spread_alert_usd"]),
        min_coverage_line_pct=float(raw["min_coverage_line_pct"]),
    )
