#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH=src
python3 tools/check_repo_hygiene.py
python3 tools/check_lint.py
python3 tools/run_tests.py
python3 tools/check_numbers.py
python3 -m allocation_auditor.cli audit >/dev/null || test $? -eq 2
python3 -m allocation_auditor.cli audit --allow-faults >/dev/null
echo "CI verification suite completed cleanly."
