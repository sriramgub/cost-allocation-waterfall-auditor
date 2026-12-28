"""Direct, Step-Down, and Reciprocal cost-allocation engines plus phantom shock attribution."""

from __future__ import annotations

import itertools
from collections.abc import Sequence

from allocation_auditor.config import AllocationPolicy, load_policy
from allocation_auditor.errors import SingularAllocationMatrixError, SnapshotValidationError
from allocation_auditor.essbase_adapter import parse_essbase_rules
from allocation_auditor.models import (
    AllocationAuditSummary,
    BusinessUnitRecord,
    EssbaseRule,
    PhantomShockReport,
    SharedPoolRecord,
    UnitAllocationResult,
)


def _validate_inputs(
    bus: Sequence[BusinessUnitRecord],
    pools: Sequence[SharedPoolRecord],
) -> None:
    if not bus or not pools:
        raise SnapshotValidationError("Both business units and shared pools must be non-empty")


def _bu_shares(bus: Sequence[BusinessUnitRecord], driver_key: str) -> dict[str, float]:
    vals = {bu.bu_code: bu.driver_value(driver_key) for bu in bus}
    total = sum(vals.values())
    return {code: val / total for code, val in vals.items()}


def _build_results(
    bus: Sequence[BusinessUnitRecord],
    alloc_map: dict[str, float],
    method: str,
) -> list[UnitAllocationResult]:
    out: list[UnitAllocationResult] = []
    for bu in bus:
        alloc = round(alloc_map[bu.bu_code], 2)
        post = round(bu.pre_alloc_margin_usd - alloc, 2)
        out.append(
            UnitAllocationResult(
                bu_code=bu.bu_code,
                method=method,
                pre_alloc_margin_usd=bu.pre_alloc_margin_usd,
                allocated_cost_usd=alloc,
                post_alloc_margin_usd=post,
                profitable=post >= 0.0,
            )
        )
    return out


def allocate_direct(
    bus: Sequence[BusinessUnitRecord],
    pools: Sequence[SharedPoolRecord],
) -> list[UnitAllocationResult]:
    """Direct allocation: distributes each shared pool directly to BUs, ignoring inter-pool use."""
    _validate_inputs(bus, pools)
    totals = {bu.bu_code: 0.0 for bu in bus}
    for pool in pools:
        shares = _bu_shares(bus, pool.driver_key)
        for code, share in shares.items():
            totals[code] += pool.pool_cost_usd * share
    return _build_results(bus, totals, "direct")


def allocate_step_down(
    bus: Sequence[BusinessUnitRecord],
    pools: Sequence[SharedPoolRecord],
    rules: dict[str, EssbaseRule] | None = None,
    pool_order: Sequence[str] | None = None,
) -> list[UnitAllocationResult]:
    """Step-down allocation: closes pools one by one in pool_order, passing to downstream pools."""
    _validate_inputs(bus, pools)
    rule_map = rules if rules is not None else parse_essbase_rules()
    pool_by_code = {p.pool_code: p for p in pools}
    order = list(pool_order) if pool_order is not None else [p.pool_code for p in pools]
    if sorted(order) != sorted(pool_by_code):
        raise SnapshotValidationError("pool_order must contain every shared pool exactly once")

    running = {p.pool_code: p.pool_cost_usd for p in pools}
    bu_totals = {bu.bu_code: 0.0 for bu in bus}
    closed: set[str] = set()

    for pool_code in order:
        cost_to_alloc = running[pool_code]
        closed.add(pool_code)
        rule = rule_map[pool_code]
        downstream = {
            target: weight
            for target, weight in rule.inter_pool_shares.items()
            if target not in closed and target in running
        }
        downstream_sum = sum(downstream.values())
        bu_fraction = 1.0 - downstream_sum

        for target, weight in downstream.items():
            running[target] += cost_to_alloc * weight

        shares = _bu_shares(bus, pool_by_code[pool_code].driver_key)
        for code, share in shares.items():
            bu_totals[code] += (cost_to_alloc * bu_fraction) * share

    return _build_results(bus, bu_totals, f"step_down:{'>'.join(order)}")


def _solve_linear_system(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve Ax = b via Gaussian elimination with partial pivoting (pure Python stdlib)."""
    n = len(rhs)
    aug = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot_row][col]) < 1e-12:
            raise SingularAllocationMatrixError("Reciprocal allocation matrix is singular")
        aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
        pivot = aug[col][col]
        for j in range(col, n + 1):
            aug[col][j] /= pivot
        for row in range(n):
            if row != col:
                factor = aug[row][col]
                for j in range(col, n + 1):
                    aug[row][j] -= factor * aug[col][j]

    return [aug[i][n] for i in range(n)]


def allocate_reciprocal(
    bus: Sequence[BusinessUnitRecord],
    pools: Sequence[SharedPoolRecord],
    rules: dict[str, EssbaseRule] | None = None,
) -> list[UnitAllocationResult]:
    """Reciprocal allocation: solves (I - A)x = b simultaneously for exact mutual pool services."""
    _validate_inputs(bus, pools)
    rule_map = rules if rules is not None else parse_essbase_rules()
    pool_codes = [p.pool_code for p in pools]
    pool_by_code = {p.pool_code: p for p in pools}
    idx_of = {code: i for i, code in enumerate(pool_codes)}
    n = len(pool_codes)

    # Equation: x_i - sum_j (share_{j -> i} * x_j) = direct_cost_i
    mat = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    rhs = [pool_by_code[code].pool_cost_usd for code in pool_codes]

    for src_code in pool_codes:
        j = idx_of[src_code]
        for dst_code, weight in rule_map[src_code].inter_pool_shares.items():
            if dst_code in idx_of:
                i = idx_of[dst_code]
                mat[i][j] -= weight

    recip_costs = _solve_linear_system(mat, rhs)
    bu_totals = {bu.bu_code: 0.0 for bu in bus}

    for i, src_code in enumerate(pool_codes):
        rule = rule_map[src_code]
        inter_sum = sum(
            w for dst, w in rule.inter_pool_shares.items() if dst in idx_of
        )
        bu_fraction = 1.0 - inter_sum
        shares = _bu_shares(bus, pool_by_code[src_code].driver_key)
        for bu_code, share in shares.items():
            bu_totals[bu_code] += (recip_costs[i] * bu_fraction) * share

    return _build_results(bus, bu_totals, "reciprocal")


def analyze_phantom_shocks(
    q1_bus: Sequence[BusinessUnitRecord],
    q1_pools: Sequence[SharedPoolRecord],
    q2_bus: Sequence[BusinessUnitRecord],
    q2_pools: Sequence[SharedPoolRecord],
    rules: dict[str, EssbaseRule] | None = None,
) -> list[PhantomShockReport]:
    """Separate Q2 vs. Q1 margin change into own-operating change vs. peer denominator shock."""
    r1 = {r.bu_code: r for r in allocate_reciprocal(q1_bus, q1_pools, rules)}
    r2 = {r.bu_code: r for r in allocate_reciprocal(q2_bus, q2_pools, rules)}
    b1_map = {b.bu_code: b for b in q1_bus}
    b2_map = {b.bu_code: b for b in q2_bus}

    reports: list[PhantomShockReport] = []
    for code in sorted(b1_map):
        b1, b2 = b1_map[code], b2_map[code]
        res1, res2 = r1[code], r2[code]
        own_change = round(b2.pre_alloc_margin_usd - b1.pre_alloc_margin_usd, 2)
        total_change = round(res2.post_alloc_margin_usd - res1.post_alloc_margin_usd, 2)
        ext_shock = round(total_change - own_change, 2)
        unchanged = (
            b1.revenue_usd == b2.revenue_usd
            and b1.direct_cost_usd == b2.direct_cost_usd
            and b1.headcount == b2.headcount
            and b1.compute_units == b2.compute_units
            and b1.risk_events == b2.risk_events
        )
        reports.append(
            PhantomShockReport(
                bu_code=code,
                q1_post_margin_usd=res1.post_alloc_margin_usd,
                q2_post_margin_usd=res2.post_alloc_margin_usd,
                total_margin_change_usd=total_change,
                own_operating_change_usd=own_change,
                external_denominator_shock_usd=ext_shock,
                own_inputs_unchanged=unchanged,
                profitability_sign_flipped=(res1.profitable != res2.profitable),
            )
        )
    return reports


def run_allocation_audit(
    q1_bus: Sequence[BusinessUnitRecord],
    q1_pools: Sequence[SharedPoolRecord],
    q2_bus: Sequence[BusinessUnitRecord],
    q2_pools: Sequence[SharedPoolRecord],
    policy: AllocationPolicy | None = None,
) -> AllocationAuditSummary:
    """Run full Direct vs. Step-Down vs. Reciprocal and phantom-shock audit."""
    cfg = policy if policy is not None else load_policy()
    rules = parse_essbase_rules()

    direct_q2 = {r.bu_code: r for r in allocate_direct(q2_bus, q2_pools)}
    recip_q2 = {r.bu_code: r for r in allocate_reciprocal(q2_bus, q2_pools, rules)}

    pool_codes = [p.pool_code for p in q2_pools]
    step_orders = {
        ">".join(perm): {
            r.bu_code: r for r in allocate_step_down(q2_bus, q2_pools, rules, perm)
        }
        for perm in itertools.permutations(pool_codes)
    }

    total_q1 = round(sum(p.pool_cost_usd for p in q1_pools), 2)
    total_q2 = round(sum(p.pool_cost_usd for p in q2_pools), 2)
    drifts = [
        abs(sum(r.allocated_cost_usd for r in direct_q2.values()) - total_q2),
        abs(sum(r.allocated_cost_usd for r in recip_q2.values()) - total_q2),
    ]
    for res_map in step_orders.values():
        drifts.append(abs(sum(r.allocated_cost_usd for r in res_map.values()) - total_q2))

    method_flips: list[str] = []
    max_method_spread = 0.0
    max_step_spread = 0.0
    for bu in q2_bus:
        code = bu.bu_code
        all_margins = [direct_q2[code].post_alloc_margin_usd, recip_q2[code].post_alloc_margin_usd]
        step_margins = [m[code].post_alloc_margin_usd for m in step_orders.values()]
        all_margins.extend(step_margins)
        if any(m >= 0 for m in all_margins) and any(m < 0 for m in all_margins):
            method_flips.append(code)
        max_method_spread = max(max_method_spread, max(all_margins) - min(all_margins))
        max_step_spread = max(max_step_spread, max(step_margins) - min(step_margins))

    shocks = analyze_phantom_shocks(q1_bus, q1_pools, q2_bus, q2_pools, rules)
    phantom_bus = [
        s.bu_code
        for s in shocks
        if s.own_inputs_unchanged
        and abs(s.external_denominator_shock_usd) >= cfg.phantom_shock_alert_usd
    ]
    phantom_flips = [
        s.bu_code
        for s in shocks
        if s.own_inputs_unchanged and s.profitability_sign_flipped
    ]
    total_phantom_abs = round(
        sum(abs(s.external_denominator_shock_usd) for s in shocks if s.own_inputs_unchanged), 2
    )

    faults = len(method_flips) + len(phantom_bus) + len(phantom_flips)
    return AllocationAuditSummary(
        bu_count=len(q2_bus),
        pool_count=len(q2_pools),
        total_shared_cost_q1_usd=total_q1,
        total_shared_cost_q2_usd=total_q2,
        max_conservation_drift_usd=round(max(drifts), 4),
        method_sign_flip_bus=tuple(sorted(method_flips)),
        max_method_spread_usd=round(max_method_spread, 2),
        max_step_down_order_spread_usd=round(max_step_spread, 2),
        phantom_shock_bus=tuple(sorted(phantom_bus)),
        phantom_sign_flip_bus=tuple(sorted(phantom_flips)),
        total_phantom_shock_abs_usd=total_phantom_abs,
        fault_count=faults,
    )
