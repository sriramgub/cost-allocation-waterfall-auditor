-- Canonical corporate P&L and shared-service allocation driver schema (SQLite / ANSI SQL).

CREATE TABLE IF NOT EXISTS business_unit_pnl (
    quarter TEXT NOT NULL,
    bu_code TEXT NOT NULL,
    revenue_usd REAL NOT NULL CHECK (revenue_usd >= 0.0),
    direct_cost_usd REAL NOT NULL CHECK (direct_cost_usd >= 0.0),
    headcount INTEGER NOT NULL CHECK (headcount > 0),
    compute_units REAL NOT NULL CHECK (compute_units > 0.0),
    risk_events INTEGER NOT NULL CHECK (risk_events > 0),
    PRIMARY KEY (quarter, bu_code)
);

CREATE TABLE IF NOT EXISTS shared_service_pools (
    quarter TEXT NOT NULL,
    pool_code TEXT NOT NULL,
    driver_key TEXT NOT NULL,
    pool_cost_usd REAL NOT NULL CHECK (pool_cost_usd >= 0.0),
    PRIMARY KEY (quarter, pool_code)
);
