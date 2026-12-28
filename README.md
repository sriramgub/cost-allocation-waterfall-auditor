<p align="center">
  <img src="docs/banner.svg" alt="Cost Allocation Waterfall Auditor Banner" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/sriramgubbala/cost-allocation-waterfall-auditor/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-Python_3.11--3.13-9D3C66?style=for-the-badge" alt="CI Python 3.11-3.13" /></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Tests-77_Passed-7D294E?style=for-the-badge" alt="77 Tests Passed" /></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Coverage-99.49%25-C97B4B?style=for-the-badge" alt="99.49% Coverage" /></a>
  <a href="https://sriramgubbala.github.io/cost-allocation-waterfall-auditor/"><img src="https://img.shields.io/badge/Live_Explorer-GitHub_Pages-3B2330?style=for-the-badge" alt="GitHub Pages Explorer" /></a>
</p>

# Cost Allocation Waterfall Auditor

Audits **Direct**, **Step-Down**, and **Reciprocal** shared-service cost allocations across banking business units, parses offline **Oracle Hyperion Essbase** allocation rule contracts (`.csc`), verifies **SQLite** conservation parity, and isolates **phantom margin shocks** caused by peer denominator changes before P&L decks reach leadership.

> **Interactive Evidence Explorer:** Open the dual-published GitHub Pages report at `index.html` (or `docs/index.html`) to inspect method-spread tables, phantom-shock decompositions, charts, and the recorded CLI walkthrough.

## The Allocation Impossibility & Uncomfortable Numbers

Every allocation method tested in this repository conserves 100% of the **$8,400,000.00** shared-service cost pool within **$0.01** rounding drift. Conservation alone does not guarantee trustworthy business-unit P&Ls:

- **Method-Induced Profitability Sign Flips (`2/5` BUs):** Switching between Direct, Step-Down (all 6 pool closure orders), and Reciprocal allocation shifts business-unit post-allocation margin by up to **$407,497.00** and flips profitability signs on **2/5** business units (`BU-PAYMENTS-MERCH` and `BU-TREASURY-MKTS`).
- **Phantom Margin Erosion (`$253,611.31` on Unchanged BUs):** When `BU-RETAIL-BANK` reduces headcount (`420` to `260`) and compute usage (`320` to `240`) in Q2 while shared pools stay fixed at **$8,400,000.00**, two operationally unchanged peers absorb **$253,611.31** in extra allocated cost:
  - `BU-PAYMENTS-MERCH` (zero own change): margin drops by **$153,821.74** (`+$251,274.38` to `+$97,452.64`).
  - `BU-WEALTH-MGMT` (zero own change): margin drops by **$99,789.57** (`+$307,612.42` to `+$207,822.85`).
- **False Loss Signal on an Improving Unit:** `BU-TREASURY-MKTS` improves its own operating margin by `+$50,000.00` in Q2, yet flips from profitable (`+$18,501.69`) to unprofitable (`-$51,188.81`) because of a **$119,690.50** peer denominator shock.
- **Measurement Floor:** On a 5-BU banking cohort, each business unit represents a **20.00%** (`1/5`) resolution floor. All ratios are reported alongside exact counts rather than smoothed percentages.

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="Cost Allocation Waterfall Auditor Architecture" width="100%" />
</p>

1. **Offline Essbase Contract (`essbase/allocation_rules.csc`):** Declares the 3 shared service pools (`POOL-IT-INFRA` `$3,600,000.00`, `POOL-RISK-COMPLIANCE` `$2,200,000.00`, `POOL-CORP-OPS` `$2,600,000.00`), their allocation drivers, and inter-pool transfer weights. Validated offline by `src/allocation_auditor/essbase_adapter.py`.
2. **SQLite Ledger Parity (`sql/schema.sql`, `sql/allocation_views.sql`):** Stores Q1 and Q2 business-unit revenue, direct costs, driver shares, and shared-pool balances, cross-checking SQL pool totals (`$8,400,000.00`) against Python solver outputs.
3. **Three-Method Allocation Engine (`src/allocation_auditor/engine.py`):**
   - `allocate_direct()` ignores inter-pool service loops.
   - `allocate_step_down()` runs across all 6 pool closure permutations to quantify order sensitivity (`$407,497.00` max spread).
   - `allocate_reciprocal()` solves `(I - A)x = b` via exact Gaussian elimination with partial pivoting, conserving `$8,400,000.00` within `$0.01`.
4. **Phantom Shock Isolator & Policy Gate (`src/allocation_auditor/cli.py`):** Separates quarter-over-quarter margin changes into own operating performance vs. external peer denominator shocks and exits with code `2` when policy thresholds in `config/policy.json` are breached.

## Verified Experimental Findings

### 1. Method Sensitivity Across Direct, Step-Down, and Reciprocal (Q2)

<p align="center">
  <img src="docs/charts/method_sensitivity.png" alt="Method Sensitivity Chart" width="100%" />
</p>

| Business Unit | Pre-Alloc Margin | Direct Post | Reciprocal Post | Delta (Recip - Direct) | Status |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `BU-RETAIL-BANK` | +$3,700,000.00 | +$1,821,981.22 | +$1,866,029.00 | +$44,047.78 | Stable |
| `BU-CORP-LENDING` | +$2,250,000.00 | +$409,191.11 | +$289,884.31 | -$119,306.80 | Stable |
| `BU-PAYMENTS-MERCH` | +$1,830,000.00 | +$18,393.96 | +$97,452.64 | +$79,058.68 | Sign Flip (across Step-Down) |
| `BU-WEALTH-MGMT` | +$1,230,000.00 | +$193,155.22 | +$207,822.85 | +$14,667.63 | Stable |
| `BU-TREASURY-MKTS` | +$1,800,000.00 | -$32,721.51 | -$51,188.81 | -$18,467.30 | Sign Flip (across Step-Down) |

### 2. Phantom Margin Shock Decomposition (Q2 vs. Q1)

<p align="center">
  <img src="docs/charts/phantom_margin_shock.png" alt="Phantom Margin Shock Chart" width="100%" />
</p>

| Business Unit | Q1 Reciprocal Margin | Q2 Reciprocal Margin | Own Operating Chg | Peer Denominator Shock | Attribution |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `BU-PAYMENTS-MERCH` | +$251,274.38 | +$97,452.64 | $0.00 | -$153,821.74 | Phantom Erosion (Unchanged BU) |
| `BU-WEALTH-MGMT` | +$307,612.42 | +$207,822.85 | $0.00 | -$99,789.57 | Phantom Erosion (Unchanged BU) |
| `BU-TREASURY-MKTS` | +$18,501.69 | -$51,188.81 | +$50,000.00 | -$119,690.50 | Sign Flipped by Peer Shock |

## CLI Demo & Quickstart

<p align="center">
  <img src="docs/video/demo.gif" alt="CLI Audit Walkthrough" width="100%" />
</p>

### Run Locally (Linux / macOS / Windows)

```bash
# Run the full verification gate (lint, 77 tests, 99.49% coverage, anchored numbers, hygiene)
make verify

# Windows PowerShell / CMD equivalent
verify.bat

# Run the CLI policy audit gate (exits 2 on detected sign flips and phantom shocks)
PYTHONPATH=src python3 -m allocation_auditor.cli audit --policy config/policy.json --essbase essbase/allocation_rules.csc

# Inspect Direct vs. Reciprocal Q2 post-allocation margins
PYTHONPATH=src python3 -m allocation_auditor.cli compare

# Isolate Own Operating Change vs. Peer Denominator Shock
PYTHONPATH=src python3 -m allocation_auditor.cli shocks
```

### Verification Summary

- **Test Suite:** **77** deterministic tests passing (`0` failures, `0` errors) across unit, SQL parity, Essbase parser, CLI exit-code, and conservation property suites.
- **Line Coverage:** **99.49%** (`390/392` executable lines covered).
- **Number Integrity:** Every figure in this `README.md` is machine-checked against `docs/metrics.json` by `tools/check_numbers.py`.

## Architecture Decision Records

- [ADR-001: Reciprocal Linear Solver over Direct and Step-Down Allocation](docs/adr/ADR-001-reciprocal-linear-solver-over-direct-and-step-down.md)
- [ADR-002: Offline Oracle Hyperion Essbase Allocation Rule Contract](docs/adr/ADR-002-hyperion-essbase-offline-allocation-rule-contract.md)
- [ADR-003: Measurement Boundaries and Shared-Pool Assumptions](docs/adr/ADR-003-measurement-boundaries-and-shared-pool-assumptions.md)

## License

MIT License. See [LICENSE](LICENSE).
