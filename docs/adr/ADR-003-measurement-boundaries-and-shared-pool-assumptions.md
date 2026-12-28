# ADR-003: Measurement Boundaries and Shared-Pool Assumptions

## Status
Accepted

## Context
Cost allocation audits are frequently misread as proving "true" unit profitability. In reality, shared-service cost pools contain fixed or step-fixed infrastructure expenses whose per-unit burden depends on every peer business unit's driver share.

## Decision
We codify explicit measurement boundaries in both the CLI output and the experiment artifacts:

1. **Sample Resolution Floor**: With 5 business units, each unit represents **20.00%** (`1/5`) of the cohort. Sign-flip counts (`2/5`) are reported as exact ratios alongside the `20.00%` resolution floor rather than smoothed percentages.
2. **Conservation Tolerance**: Rounding to two decimal places across 5 business units allows at most **$0.01** total conservation drift on `$8,400,000.00`. Any drift above `$0.05` triggers a hard policy fault.
3. **Fixed-Pool Assumption**: The phantom margin shock isolator holds shared pool costs fixed at `$8,400,000.00` between Q1 and Q2 while `BU-RETAIL-BANK` reduces headcount (`420` to `260`) and compute (`320` to `240`). If shared infrastructure scales down elastically in lockstep with driver reductions, phantom shocks shrink proportionally.

## Consequences
- **Positive**: Executives see clearly when a business unit's margin drop (such as `-$153,821.74` on `BU-PAYMENTS-MERCH` or `-$99,789.57` on `BU-WEALTH-MGMT`) stems from peer denominator contraction rather than local cost overruns.
- **Trade-off**: The deterministic fixture models a single two-quarter transition (Q1 to Q2); multi-year trend decomposition requires feeding sequential quarterly snapshots through the same SQL schema.
