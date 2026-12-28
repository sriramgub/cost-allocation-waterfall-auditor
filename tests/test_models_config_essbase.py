"""Property tests for BU/Pool validation, policy loading, and Essbase .csc parser."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from allocation_auditor.config import load_policy
from allocation_auditor.errors import (
    EssbaseContractError,
    PolicyConfigError,
    SnapshotValidationError,
)
from allocation_auditor.essbase_adapter import parse_essbase_rules
from allocation_auditor.models import BusinessUnitRecord, SharedPoolRecord


class TestModelsAndPolicy(unittest.TestCase):
    def test_valid_bu_record_computes_pre_alloc_margin_and_drivers(self) -> None:
        bu = BusinessUnitRecord("2026-Q1", "BU-A", 1000.0, 600.0, 10, 20.0, 5)
        self.assertEqual(bu.pre_alloc_margin_usd, 400.0)
        self.assertEqual(bu.driver_value("headcount"), 10.0)
        self.assertEqual(bu.driver_value("compute_units"), 20.0)
        self.assertEqual(bu.driver_value("risk_events"), 5.0)

    def test_invalid_bu_inputs_raise_snapshot_validation_error(self) -> None:
        with self.assertRaises(SnapshotValidationError):
            BusinessUnitRecord("", "BU-A", 100.0, 50.0, 1, 1.0, 1)
        with self.assertRaises(SnapshotValidationError):
            BusinessUnitRecord("2026-Q1", "BU-A", -1.0, 50.0, 1, 1.0, 1)
        with self.assertRaises(SnapshotValidationError):
            BusinessUnitRecord("2026-Q1", "BU-A", 100.0, 50.0, 0, 1.0, 1)
        bu = BusinessUnitRecord("2026-Q1", "BU-A", 100.0, 50.0, 1, 1.0, 1)
        with self.assertRaises(SnapshotValidationError):
            bu.driver_value("unknown_driver")

    def test_invalid_shared_pool_inputs_are_rejected(self) -> None:
        with self.assertRaises(SnapshotValidationError):
            SharedPoolRecord("", "P1", "headcount", 100.0)
        with self.assertRaises(SnapshotValidationError):
            SharedPoolRecord("2026-Q1", "P1", "headcount", -10.0)
        with self.assertRaises(SnapshotValidationError):
            SharedPoolRecord("2026-Q1", "P1", "sqft", 100.0)

    def test_policy_loads_and_rejects_bad_files_and_thresholds(self) -> None:
        cfg = load_policy()
        self.assertEqual(cfg.fiscal_year, 2026)
        with self.assertRaises(PolicyConfigError):
            load_policy(Path("/no/such/policy.json"))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text("{bad", encoding="utf-8")
            with self.assertRaises(PolicyConfigError):
                load_policy(p)
            p2 = Path(tmp) / "partial.json"
            p2.write_text(json.dumps({"seed": 1}), encoding="utf-8")
            with self.assertRaises(PolicyConfigError):
                load_policy(p2)
            base = json.loads(Path("config/policy.json").read_text(encoding="utf-8"))
            for k, v in (
                ("conservation_tolerance_usd", -1.0),
                ("phantom_shock_alert_usd", 0.0),
                ("method_spread_alert_usd", 0.0),
            ):
                bad = dict(base)
                bad[k] = v
                p3 = Path(tmp) / f"{k}.json"
                p3.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaises(PolicyConfigError):
                    load_policy(p3)


class TestEssbaseContractParser(unittest.TestCase):
    def test_committed_essbase_contract_parses_all_three_pools(self) -> None:
        rules = parse_essbase_rules()
        self.assertEqual(len(rules), 3)
        self.assertIn("POOL-IT-INFRA", rules)
        self.assertIn("POOL-RISK-COMPLIANCE", rules)
        self.assertIn("POOL-CORP-OPS", rules)

    def test_missing_or_malformed_essbase_contracts_raise_error(self) -> None:
        with self.assertRaises(EssbaseContractError):
            parse_essbase_rules(Path("/no/such/rules.csc"))
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in (
                ("empty.csc", "/* no rules */"),
                ("missing_key.csc", 'RULE R1 SOURCE = "P1" ENDRULE'),
                (
                    "bad_pair.csc",
                    (
                        'RULE R1 SOURCE="P1" DRIVER="headcount" '
                        'INTER_POOL="BADPAIR" METHOD="RECIPROCAL" ENDRULE'
                    ),
                ),
                (
                    "bad_weight.csc",
                    (
                        'RULE R1 SOURCE="P1" DRIVER="headcount" '
                        'INTER_POOL="P2:1.2" METHOD="RECIPROCAL" ENDRULE'
                    ),
                ),
                (
                    "sum_ge_one.csc",
                    (
                        'RULE R1 SOURCE="P1" DRIVER="headcount" '
                        'INTER_POOL="P2:0.6, P3:0.5" METHOD="RECIPROCAL" ENDRULE'
                    ),
                ),
            ):
                p = Path(tmp) / name
                p.write_text(body, encoding="utf-8")
                with self.assertRaises(EssbaseContractError):
                    parse_essbase_rules(p)
