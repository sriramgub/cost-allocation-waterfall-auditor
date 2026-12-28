# ADR-002: Offline Oracle Hyperion Essbase Allocation Rule Contract

## Status
Accepted

## Context
Enterprise FP&A teams maintain allocation drivers and inter-pool transfer weights inside Oracle Hyperion Essbase calc scripts (`.csc`). Requiring a live Essbase server connection for automated regression testing or CI gating makes allocation audits brittle, slow, and impossible to reproduce offline.

## Decision
We define a strict offline contract in `essbase/allocation_rules.csc` parsed by `src/allocation_auditor/essbase_adapter.py`. Each rule block declares `SOURCE`, `DRIVER`, `INTER_POOL`, and `METHOD` attributes. The parser validates:

- Every pool listed in `config/policy.json` has a matching Essbase rule.
- Inter-pool weights are strictly bounded in `[0.0, 1.0)` and sum to strictly less than `1.0` per source pool so the spectral radius of the transfer matrix `A` stays below `1.0` and `(I - A)` remains nonsingular.
- SQLite ledger views (`sql/schema.sql`, `sql/allocation_views.sql`) independently aggregate shared pool totals ($8,400,000.00 in Q2) so SQL and Python conservation totals are cross-checked on every audit run.

## Consequences
- **Positive**: Changes to Essbase allocation rules can be code-reviewed in Git and gated in CI before deployment to production planning cubes.
- **Trade-off**: The offline `.csc` parser supports the structured `RULE ... ENDRULE` subset used for allocation contracts rather than arbitrary Essbase MDX or procedural calc-script macros.
