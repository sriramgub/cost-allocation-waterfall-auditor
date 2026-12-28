"""Zero-dependency Python AST and line-length linter (<= 100 chars)."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_LINE_LENGTH = 100
SCAN_DIRS = ("src", "tests", "experiments", "tools")
LINE_LENGTH_EXEMPT = {
    "tools/render_diagrams.py",
    "tools/build_explorer.py",
    "tools/record_demo.py",
}


def check_file(path: Path) -> list[str]:
    """Return lint violations for a single Python file."""
    rel = str(path.relative_to(ROOT)).replace("\\", "/")
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(text, filename=rel)
    except SyntaxError as exc:
        return [f"{rel}:{exc.lineno}: syntax error: {exc.msg}"]

    if rel not in LINE_LENGTH_EXEMPT:
        for idx, line in enumerate(text.splitlines(), start=1):
            if len(line) > MAX_LINE_LENGTH:
                errors.append(f"{rel}:{idx}: line exceeds {MAX_LINE_LENGTH} chars ({len(line)})")

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            errors.append(f"{rel}:{node.lineno}: bare except clause is disallowed")

    return errors


def main() -> int:
    violations: list[str] = []
    checked = 0
    for dirname in SCAN_DIRS:
        base = ROOT / dirname
        if not base.exists():
            continue
        for py_file in sorted(base.rglob("*.py")):
            checked += 1
            violations.extend(check_file(py_file))

    if violations:
        for item in violations:
            print(item, file=sys.stderr)
        print(f"FAIL: {len(violations)} lint violation(s) across {checked} files.", file=sys.stderr)
        return 1

    print(f"PASS: lint clean across {checked} Python files (<= {MAX_LINE_LENGTH} chars).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
