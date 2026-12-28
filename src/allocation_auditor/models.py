"""Immutable data models for BU P&L, shared-service pools, and phantom shock reports."""

from __future__ import annotations

from dataclasses import dataclass

from allocation_auditor.errors import SnapshotValidationError


@dataclass(frozen=True)
class BusinessUnitRecord:
    """Pre-allocation business unit P&L and cost-driver counts for one quarter."""

    quarter: str
    bu_code: str
    revenue_usd: float
    direct_cost_usd: float
    headcount: int
    compute_units: float
    risk_events: int

    def __post_init__(self) -> None:
        if not self.quarter or not self.bu_code:
            raise SnapshotValidationError("quarter and bu_code are required")
        if self.revenue_usd < 0 or self.direct_cost_usd < 0:
            raise SnapshotValidationError("revenue_usd and direct_cost_usd cannot be negative")
        if self.headcount <= 0 or self.compute_units <= 0 or self.risk_events <= 0:
            raise SnapshotValidationError("allocation drivers must be strictly positive")

    @property
    def pre_alloc_margin_usd(self) -> float:
        """Operating contribution before shared-service allocations."""
        return round(self.revenue_usd - self.direct_cost_usd, 2)

    def driver_value(self, driver_key: str) -> float:
        """Return numeric driver value by key name."""
        if driver_key == "headcount":
            return float(self.headcount)
        if driver_key == "compute_units":
            return float(self.compute_units)
        if driver_key == "risk_events":
            return float(self.risk_events)
        raise SnapshotValidationError(f"Unknown driver_key: {driver_key}")


@dataclass(frozen=True)
class SharedPoolRecord:
    """Shared corporate service pool cost and primary allocation driver."""

    quarter: str
    pool_code: str
    driver_key: str
    pool_cost_usd: float

    def __post_init__(self) -> None:
        if not self.quarter or not self.pool_code:
            raise SnapshotValidationError("quarter and pool_code are required")
        if self.pool_cost_usd < 0:
            raise SnapshotValidationError("pool_cost_usd cannot be negative")
        if self.driver_key not in ("headcount", "compute_units", "risk_events"):
            raise SnapshotValidationError(f"Unsupported driver_key: {self.driver_key}")


@dataclass(frozen=True)
class EssbaseRule:
    """Parsed Hyperion/Essbase allocation rule including inter-pool service shares."""

    rule_name: str
    source_pool: str
    driver_key: str
    inter_pool_shares: dict[str, float]
    method: str


@dataclass(frozen=True)
class UnitAllocationResult:
    """Post-allocation P&L result for one business unit under one allocation method."""

    bu_code: str
    method: str
    pre_alloc_margin_usd: float
    allocated_cost_usd: float
    post_alloc_margin_usd: float
    profitable: bool


@dataclass(frozen=True)
class PhantomShockReport:
    """Decomposes Q2 vs. Q1 post-allocation margin change into own vs. peer-denominator shock."""

    bu_code: str
    q1_post_margin_usd: float
    q2_post_margin_usd: float
    total_margin_change_usd: float
    own_operating_change_usd: float
    external_denominator_shock_usd: float
    own_inputs_unchanged: bool
    profitability_sign_flipped: bool


@dataclass(frozen=True)
class AllocationAuditSummary:
    """Top-level cost allocation waterfall audit summary."""

    bu_count: int
    pool_count: int
    total_shared_cost_q1_usd: float
    total_shared_cost_q2_usd: float
    max_conservation_drift_usd: float
    method_sign_flip_bus: tuple[str, ...]
    max_method_spread_usd: float
    max_step_down_order_spread_usd: float
    phantom_shock_bus: tuple[str, ...]
    phantom_sign_flip_bus: tuple[str, ...]
    total_phantom_shock_abs_usd: float
    fault_count: int
