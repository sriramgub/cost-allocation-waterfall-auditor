"""Seeded deterministic Q1 vs. Q2 multi-unit banking P&L and shared-service pool fixture.

Q1 establishes baseline shared pools ($8.40M) and 5 business units.
In Q2, BU-RETAIL-BANK cuts headcount by 32% while shared pools stay flat, keeping
BU-WEALTH-MGMT and BU-PAYMENTS-MERCH revenue, direct spend, and headcount 100% unchanged
so any Q2 margin drop in those two units is pure cross-unit denominator shock.
"""

from __future__ import annotations

from allocation_auditor.models import BusinessUnitRecord, SharedPoolRecord


def generate_quarterly_snapshots(
    fiscal_year: int = 2026,
) -> tuple[
    tuple[list[BusinessUnitRecord], list[SharedPoolRecord]],
    tuple[list[BusinessUnitRecord], list[SharedPoolRecord]],
]:
    """Return deterministic (Q1, Q2) snapshots of BU P&Ls and shared service pools."""
    q1 = f"{fiscal_year}-Q1"
    q2 = f"{fiscal_year}-Q2"

    pools_q1 = [
        SharedPoolRecord(q1, "POOL-IT-INFRA", "compute_units", 3_600_000.00),
        SharedPoolRecord(q1, "POOL-RISK-COMPLIANCE", "risk_events", 2_200_000.00),
        SharedPoolRecord(q1, "POOL-CORP-OPS", "headcount", 2_600_000.00),
    ]
    # Shared pools remain identical in Q2 to isolate denominator shock cleanly
    pools_q2 = [
        SharedPoolRecord(q2, p.pool_code, p.driver_key, p.pool_cost_usd) for p in pools_q1
    ]

    bus_q1 = [
        BusinessUnitRecord(q1, "BU-RETAIL-BANK", 9_400_000.0, 5_900_000.0, 420, 320.0, 210),
        BusinessUnitRecord(q1, "BU-CORP-LENDING", 6_800_000.0, 4_650_000.0, 180, 140.0, 490),
        BusinessUnitRecord(q1, "BU-PAYMENTS-MERCH", 5_950_000.0, 4_120_000.0, 210, 280.0, 140),
        BusinessUnitRecord(q1, "BU-WEALTH-MGMT", 4_300_000.0, 3_070_000.0, 175, 110.0, 95),
        BusinessUnitRecord(q1, "BU-TREASURY-MKTS", 5_600_000.0, 3_850_000.0, 115, 250.0, 365),
    ]

    # Q2: BU-RETAIL-BANK cuts headcount (420 -> 260) and compute (320 -> 240).
    # BU-PAYMENTS-MERCH and BU-WEALTH-MGMT have ZERO change in revenue, direct spend, or drivers.
    bus_q2 = [
        BusinessUnitRecord(q2, "BU-RETAIL-BANK", 9_100_000.0, 5_400_000.0, 260, 240.0, 180),
        BusinessUnitRecord(q2, "BU-CORP-LENDING", 6_900_000.0, 4_650_000.0, 180, 140.0, 490),
        BusinessUnitRecord(q2, "BU-PAYMENTS-MERCH", 5_950_000.0, 4_120_000.0, 210, 280.0, 140),
        BusinessUnitRecord(q2, "BU-WEALTH-MGMT", 4_300_000.0, 3_070_000.0, 175, 110.0, 95),
        BusinessUnitRecord(q2, "BU-TREASURY-MKTS", 5_650_000.0, 3_850_000.0, 115, 250.0, 365),
    ]

    return (bus_q1, pools_q1), (bus_q2, pools_q2)
