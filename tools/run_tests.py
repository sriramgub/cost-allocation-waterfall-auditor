"""Zero-dependency test runner with AST line coverage, JUnit XML, and JSON reporting."""

from __future__ import annotations

import ast
import json
import sys
import trace
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src" / "allocation_auditor"
TESTS_DIR = ROOT / "tests"


def _executable_lines(path: Path) -> set[int]:
    """Collect executable statement line numbers via AST, excluding docstrings."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    lines: set[int] = set()

    docstring_nodes: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                docstring_nodes.add(id(node.body[0]))

    for node in ast.walk(tree):
        if id(node) in docstring_nodes:
            continue
        if isinstance(node, ast.stmt):
            lines.add(node.lineno)

    for node in ast.walk(tree):
        if (
            isinstance(node, ast.If)
            and isinstance(node.test, ast.Compare)
            and isinstance(node.test.left, ast.Name)
            and node.test.left.id == "__name__"
        ):
            for child in ast.walk(node):
                if hasattr(child, "lineno"):
                    lines.discard(child.lineno)
        is_future = isinstance(node, (ast.Import, ast.ImportFrom)) and (
            getattr(node, "module", "") == "__future__"
        )
        if is_future:
            lines.discard(node.lineno)

    return lines


def _write_junit(result: unittest.TestResult, total: int, out_path: Path) -> None:
    suite = ET.Element(
        "testsuite",
        attrib={
            "name": "cost-allocation-waterfall-auditor",
            "tests": str(total),
            "failures": str(len(result.failures)),
            "errors": str(len(result.errors)),
            "skipped": str(len(result.skipped)),
        },
    )
    for test_case, tb in result.failures:
        tc = ET.SubElement(suite, "testcase", attrib={"name": str(test_case)})
        ET.SubElement(tc, "failure").text = tb
    for test_case, tb in result.errors:
        tc = ET.SubElement(suite, "testcase", attrib={"name": str(test_case)})
        ET.SubElement(tc, "error").text = tb
    ET.ElementTree(suite).write(out_path, encoding="utf-8", xml_declaration=True)


def _discover_and_run() -> unittest.TestResult:
    loader = unittest.TestLoader()
    suite = loader.discover(str(TESTS_DIR), pattern="test_*.py")
    return unittest.TextTestRunner(verbosity=1).run(suite)


def main() -> int:
    sys.path.insert(0, str(ROOT / "src"))
    tracer = trace.Trace(count=True, trace=False)
    result = tracer.runfunc(_discover_and_run)
    counts = tracer.results().counts

    file_stats: dict[str, dict[str, object]] = {}
    total_exec = 0
    total_hit = 0

    for py_file in sorted(SRC_DIR.glob("*.py")):
        resolved = py_file.resolve()
        exec_lines = _executable_lines(py_file)
        hit_lines = {
            lineno
            for (fname, lineno), hit_count in counts.items()
            if hit_count > 0 and Path(fname).resolve() == resolved
        }
        covered = exec_lines & hit_lines
        pct = (len(covered) / len(exec_lines) * 100.0) if exec_lines else 100.0
        file_stats[str(py_file.relative_to(ROOT))] = {
            "executable_lines": len(exec_lines),
            "covered_lines": len(covered),
            "line_pct": round(pct, 2),
            "missing_lines": sorted(exec_lines - covered),
        }
        total_exec += len(exec_lines)
        total_hit += len(covered)

    overall_pct = round((total_hit / total_exec * 100.0) if total_exec else 100.0, 2)
    cov_payload = {
        "totals": {
            "tests_total": result.testsRun,
            "failures": len(result.failures),
            "errors": len(result.errors),
            "executable_lines": total_exec,
            "covered_lines": total_hit,
            "percent_covered": overall_pct,
        },
        "files": file_stats,
    }
    (ROOT / "coverage.json").write_text(
        json.dumps(cov_payload, indent=2) + "\n", encoding="utf-8"
    )
    _write_junit(result, result.testsRun, ROOT / "junit.xml")

    print(
        f"Ran {result.testsRun} tests | Line coverage: {overall_pct:.2f}% "
        f"({total_hit}/{total_exec} lines)"
    )
    if not result.wasSuccessful():
        return 1
    if overall_pct < 95.0:
        print(
            f"FAIL: coverage {overall_pct:.2f}% is below required 95.0% floor",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
