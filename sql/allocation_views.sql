-- Analytical SQL views for pre-allocation BU contribution and driver share totals.

CREATE VIEW IF NOT EXISTS v_bu_pre_allocation_pnl AS
SELECT
    quarter,
    bu_code,
    ROUND(revenue_usd, 2) AS revenue_usd,
    ROUND(direct_cost_usd, 2) AS direct_cost_usd,
    ROUND(revenue_usd - direct_cost_usd, 2) AS pre_alloc_margin_usd,
    headcount,
    compute_units,
    risk_events
FROM business_unit_pnl;

CREATE VIEW IF NOT EXISTS v_shared_pool_totals AS
SELECT
    quarter,
    COUNT(*) AS pool_count,
    ROUND(SUM(pool_cost_usd), 2) AS total_shared_cost_usd
FROM shared_service_pools
GROUP BY quarter;
