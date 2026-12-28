"""SQLite store executing sql/schema.sql and sql/allocation_views.sql."""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from pathlib import Path

from allocation_auditor.models import BusinessUnitRecord, SharedPoolRecord

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


class AllocationSQLStore:
    """Offline SQLite store backing pre-allocation P&L and shared-pool SQL views."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
        self._conn.executescript((SQL_DIR / "allocation_views.sql").read_text(encoding="utf-8"))

    def load_snapshot(
        self,
        bus: Sequence[BusinessUnitRecord],
        pools: Sequence[SharedPoolRecord],
    ) -> tuple[int, int]:
        """Insert BU P&L rows and shared-service pool rows into SQLite."""
        with self._conn:
            self._conn.executemany(
                """
                INSERT OR REPLACE INTO business_unit_pnl (
                    quarter, bu_code, revenue_usd, direct_cost_usd,
                    headcount, compute_units, risk_events
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        b.quarter, b.bu_code, b.revenue_usd, b.direct_cost_usd,
                        b.headcount, b.compute_units, b.risk_events,
                    )
                    for b in bus
                ],
            )
            self._conn.executemany(
                """
                INSERT OR REPLACE INTO shared_service_pools (
                    quarter, pool_code, driver_key, pool_cost_usd
                ) VALUES (?, ?, ?, ?)
                """,
                [(p.quarter, p.pool_code, p.driver_key, p.pool_cost_usd) for p in pools],
            )
        return len(bus), len(pools)

    def fetch_pre_allocation_pnl(self) -> list[dict[str, object]]:
        """Query v_bu_pre_allocation_pnl."""
        cur = self._conn.execute(
            "SELECT * FROM v_bu_pre_allocation_pnl ORDER BY quarter, bu_code"
        )
        return [dict(r) for r in cur.fetchall()]

    def fetch_shared_pool_totals(self) -> list[dict[str, object]]:
        """Query v_shared_pool_totals."""
        cur = self._conn.execute("SELECT * FROM v_shared_pool_totals ORDER BY quarter")
        return [dict(r) for r in cur.fetchall()]

    def close(self) -> None:
        """Close the SQLite connection."""
        self._conn.close()
