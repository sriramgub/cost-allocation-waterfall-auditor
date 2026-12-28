# ADR-001: Reciprocal Linear Solver over Direct and Step-Down Allocation

## Status
Accepted

## Context
Banking and payments FP&A teams routinely allocate shared technology, risk, and corporate operations pools across revenue-generating business units. Two shortcuts dominate spreadsheet and ERP implementations:

1. **Direct allocation** ignores inter-pool service consumption (for example, IT Infrastructure serving Risk & Compliance and Corporate Operations).
2. **Step-down allocation** closes shared pools sequentially in an arbitrary order, zeroing out downstream feedback loops once a pool closes.

On our Q2 $8,400,000.00 shared-pool dataset, all three methods conserve 100% of total shared cost within $0.01, yet the choice of method shifts individual business unit post-allocation margin by up to **$407,497.00** and flips profitability signs on **2/5** business units (`BU-PAYMENTS-MERCH` and `BU-TREASURY-MKTS`). Even within Step-Down alone, permuting the 6 possible pool closure orders creates a **$407,497.00** spread.

## Decision
We adopt the **Reciprocal Linear Solver** (`(I - A)x = b`, solved via exact Gaussian elimination with partial pivoting in pure Python) as the canonical reference allocation, while retaining Direct and Step-Down (across all pool permutations) inside `engine.py` purely as diagnostic comparators.

## Consequences
- **Positive**: Eliminates arbitrary step-down ordering bias and captures mutual inter-pool consumption exactly.
- **Positive**: Zero external numeric dependencies are required for the core solver, keeping the engine portable across Python 3.11 through 3.13.
- **Trade-off**: Reciprocal allocation still cannot eliminate peer-denominator shocks when one business unit shrinks headcount or compute while shared pools remain fixed; therefore, `analyze_phantom_shocks()` is required alongside the reciprocal solver to separate own operating changes from peer-induced cost shifts.
