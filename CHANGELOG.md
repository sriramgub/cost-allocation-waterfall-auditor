# Changelog

All notable changes to `cost-allocation-waterfall-auditor` are documented in this file.

## [1.0.0] - 2026-12-28
### Added
- Full `README.md` with anchored experimental findings, architecture overview, CLI quickstart, and impossibility boundaries.
- Architecture Decision Records (`ADR-001`, `ADR-002`, `ADR-003`) documenting reciprocal solver selection, offline Essbase rule contracts, and measurement boundaries.
- Verified `make verify` and Windows `verify.bat` release pipelines.

## [0.3.0] - 2026-12-28
### Added
- Verification tooling (`tools/collect_metrics.py`, `tools/check_numbers.py`, `tools/check_repo_hygiene.py`).
- GitHub Actions CI matrix across Python 3.11, 3.12, and 3.13 with CLI exit-code checks.
- Blush Buttercream visual evidence (`docs/banner.svg`, `docs/architecture.svg`, `docs/charts/*.png`, `assets/social-preview.png`, `docs/video/demo.mp4`, `docs/video/demo.gif`).
- Dual-published interactive GitHub Pages Evidence Explorer (`/` and `docs/`).

## [0.2.0] - 2026-12-28
### Added
- 77-test deterministic suite achieving 99.49% line coverage (390/392 lines).
- Line-length and AST lint gate (`tools/check_lint.py`).
- Three reproducible allocation experiments (`exp01`, `exp02`, `exp03`) with JSON outputs under `docs/experiments/`.

## [0.1.0] - 2026-12-28
### Added
- Core allocation engine (`Direct`, `Step-Down`, `Reciprocal` Gaussian elimination solver), phantom margin shock isolator, offline Essbase `.csc` parser, SQLite ledger views, and CLI gate (`audit`, `compare`, `shocks`).
