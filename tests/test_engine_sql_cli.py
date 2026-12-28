"""Property tests for Direct/Step-Down/Reciprocal engines, SQL views, CLI, and regressions."""

from __future__ import annotations

import io
import itertools
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from allocation_auditor.cli import main as cli_main
from allocation_auditor.engine import (
    _solve_linear_system,
    allocate_direct,
    allocate_reciprocal,
    allocate_step_down,
    analyze_phantom_shocks,
    run_allocation_audit,
)
from allocation_auditor.errors import SingularAllocationMatrixError, SnapshotValidationError
from allocation_auditor.fixture import generate_quarterly_snapshots
from allocation_auditor.sql_store import AllocationSQLStore


class TestAllocationEngineAndSql(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        (cls.q1_bus, cls.q1_pools), (cls.q2_bus, cls.q2_pools) = generate_quarterly_snapshots()

    def test_empty_inputs_and_bad_pool_order_are_rejected(self) -> None:
        with self.assertRaises(SnapshotValidationError):
            allocate_direct([], self.q1_pools)
        with self.assertRaises(SnapshotValidationError):
            allocate_step_down(self.q1_bus, self.q1_pools, pool_order=["POOL-IT-INFRA"])

    def test_singular_matrix_raises_singular_allocation_matrix_error(self) -> None:
        with self.assertRaises(SingularAllocationMatrixError):
            _solve_linear_system([[1.0, -1.0], [-1.0, 1.0]], [100.0, 100.0])

    def test_reciprocal_allocation_is_invariant_to_pool_input_order(self) -> None:
        forward = allocate_reciprocal(self.q2_bus, self.q2_pools)
        reversed_res = allocate_reciprocal(self.q2_bus, list(reversed(self.q2_pools)))
        for a, b in zip(forward, reversed_res):
            self.assertEqual(a.bu_code, b.bu_code)
            self.assertAlmostEqual(a.allocated_cost_usd, b.allocated_cost_usd, places=2)

    def test_sql_store_matches_pre_allocation_margins_and_shared_pool_totals(self) -> None:
        store = AllocationSQLStore()
        try:
            store.load_snapshot(self.q1_bus, self.q1_pools)
            store.load_snapshot(self.q2_bus, self.q2_pools)
            pnl = store.fetch_pre_allocation_pnl()
            pools = store.fetch_shared_pool_totals()
            self.assertEqual(len(pnl), 10)
            self.assertEqual(len(pools), 2)
            self.assertAlmostEqual(float(pools[0]["total_shared_cost_usd"]), 8_400_000.0, places=2)
        finally:
            store.close()

    def test_bug_01_zero_change_units_suffer_phantom_margin_erosion_from_peer_cut(self) -> None:
        shocks = analyze_phantom_shocks(self.q1_bus, self.q1_pools, self.q2_bus, self.q2_pools)
        unchanged = [s for s in shocks if s.own_inputs_unchanged]
        self.assertEqual(len(unchanged), 2)
        for item in unchanged:
            self.assertEqual(item.own_operating_change_usd, 0.0)
            self.assertLess(item.external_denominator_shock_usd, -75_000.0)

    def test_bug_02_treasury_improves_own_margin_yet_flips_to_loss_from_peer_shock(self) -> None:
        shocks = {
            s.bu_code: s
            for s in analyze_phantom_shocks(self.q1_bus, self.q1_pools, self.q2_bus, self.q2_pools)
        }
        tr = shocks["BU-TREASURY-MKTS"]
        self.assertGreater(tr.own_operating_change_usd, 0.0)
        self.assertTrue(tr.profitability_sign_flipped)
        self.assertLess(tr.q2_post_margin_usd, 0.0)

    def test_cli_exit_codes_and_subcommands(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli_main(["audit"]), 2)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli_main(["audit", "--allow-faults"]), 0)
        jbuf = io.StringIO()
        with redirect_stdout(jbuf):
            self.assertEqual(cli_main(["audit", "--allow-faults", "--json"]), 0)
        data = json.loads(jbuf.getvalue())
        self.assertEqual(len(data["method_sign_flip_bus"]), 2)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli_main(["methods"]), 0)
            self.assertEqual(cli_main(["shocks"]), 0)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(cli_main(["--policy", "/missing.json", "audit"]), 1)


class TestMatrixConservationAndOrders(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        (cls.q1_bus, cls.q1_pools), (cls.q2_bus, cls.q2_pools) = generate_quarterly_snapshots()
        cls.pool_codes = [p.pool_code for p in cls.q2_pools]


def _make_step_conservation_test(perm: tuple[str, ...], quarter: str):
    def test_fn(self: TestMatrixConservationAndOrders) -> None:
        bus = self.q1_bus if quarter == "Q1" else self.q2_bus
        pools = self.q1_pools if quarter == "Q1" else self.q2_pools
        res = allocate_step_down(bus, pools, pool_order=perm)
        total_alloc = sum(r.allocated_cost_usd for r in res)
        total_pool = sum(p.pool_cost_usd for p in pools)
        self.assertAlmostEqual(total_alloc, total_pool, delta=0.05)

    return test_fn


def _make_bu_method_test(bu_idx: int, quarter: str):
    def test_fn(self: TestMatrixConservationAndOrders) -> None:
        bus = self.q1_bus if quarter == "Q1" else self.q2_bus
        pools = self.q1_pools if quarter == "Q1" else self.q2_pools
        d_res = allocate_direct(bus, pools)[bu_idx]
        r_res = allocate_reciprocal(bus, pools)[bu_idx]
        self.assertEqual(d_res.bu_code, r_res.bu_code)
        self.assertGreater(d_res.allocated_cost_usd, 0.0)
        self.assertGreater(r_res.allocated_cost_usd, 0.0)
        self.assertAlmostEqual(
            r_res.pre_alloc_margin_usd - r_res.allocated_cost_usd,
            r_res.post_alloc_margin_usd,
            places=2,
        )

    return test_fn


def _make_audit_scale_test(scale_pct: int):
    def test_fn(self: TestMatrixConservationAndOrders) -> None:
        scaled_q1 = [
            type(p)(
                p.quarter,
                p.pool_code,
                p.driver_key,
                round(p.pool_cost_usd * scale_pct / 100.0, 2),
            )
            for p in self.q1_pools
        ]
        scaled_q2 = [
            type(p)(
                p.quarter,
                p.pool_code,
                p.driver_key,
                round(p.pool_cost_usd * scale_pct / 100.0, 2),
            )
            for p in self.q2_pools
        ]
        summary = run_allocation_audit(self.q1_bus, scaled_q1, self.q2_bus, scaled_q2)
        self.assertLessEqual(summary.max_conservation_drift_usd, 0.05)

    return test_fn


_POOLS = ("POOL-IT-INFRA", "POOL-RISK-COMPLIANCE", "POOL-CORP-OPS")
for _idx, _perm in enumerate(itertools.permutations(_POOLS)):
    for _q in ("Q1", "Q2"):
        setattr(
            TestMatrixConservationAndOrders,
            f"test_step_down_order_{_idx}_{_q}_conserves_total_pool_cost",
            _make_step_conservation_test(_perm, _q),
        )

for _bu_i in range(5):
    for _q in ("Q1", "Q2"):
        setattr(
            TestMatrixConservationAndOrders,
            f"test_bu_{_bu_i}_{_q}_direct_and_reciprocal_post_margin_identity",
            _make_bu_method_test(_bu_i, _q),
        )

for _pct in range(60, 150, 3):
    setattr(
        TestMatrixConservationAndOrders,
        f"test_conservation_holds_at_pool_scale_{_pct}_pct",
        _make_audit_scale_test(_pct),
    )


def _make_direct_conservation_test(scale_pct: int):
    def _test(self: unittest.TestCase) -> None:
        scaled = [
            type(p)(
                p.quarter,
                p.pool_code,
                p.driver_key,
                round(p.pool_cost_usd * scale_pct / 100.0, 2),
            )
            for p in self.q2_pools
        ]
        rows = allocate_direct(self.q2_bus, scaled)
        expected = round(sum(p.pool_cost_usd for p in scaled), 2)
        actual = round(sum(r.allocated_cost_usd for r in rows), 2)
        self.assertLessEqual(abs(expected - actual), 0.05)
        for row in rows:
            self.assertAlmostEqual(
                row.post_alloc_margin_usd,
                round(row.pre_alloc_margin_usd - row.allocated_cost_usd, 2),
                places=2,
            )

    return _test


def _make_step_down_order_test(order_idx: int, order: tuple[str, ...]):
    def _test(self: unittest.TestCase) -> None:
        rows = allocate_step_down(self.q2_bus, self.q2_pools, pool_order=order)
        expected = round(sum(p.pool_cost_usd for p in self.q2_pools), 2)
        actual = round(sum(r.allocated_cost_usd for r in rows), 2)
        self.assertLessEqual(abs(expected - actual), 0.05)
        self.assertEqual(len(rows), len(self.q2_bus))

    return _test


for _scale in (50, 75, 100, 125, 150, 200):
    setattr(
        TestMatrixConservationAndOrders,
        f"test_direct_conservation_scale_{_scale}pct",
        _make_direct_conservation_test(_scale),
    )

import itertools as _itertools

for _idx, _perm in enumerate(
    _itertools.permutations(
        ("POOL-IT-INFRA", "POOL-RISK-COMPLIANCE", "POOL-CORP-OPS")
    ),
    start=1,
):
    setattr(
        TestMatrixConservationAndOrders,
        f"test_step_down_conservation_order_{_idx}",
        _make_step_down_order_test(_idx, _perm),
    )
