.PHONY: hygiene lint test experiments receipts verify clean

hygiene:
	python3 tools/check_repo_hygiene.py

lint:
	python3 tools/check_lint.py

test:
	PYTHONPATH=src python3 tools/run_tests.py

experiments:
	PYTHONPATH=src:. python3 experiments/run_all.py

receipts:
	PYTHONPATH=src:. python3 tools/collect_metrics.py --skip-tests
	python3 tools/check_numbers.py

verify: hygiene lint test
	python3 tools/check_numbers.py

clean:
	rm -rf junit.xml coverage.json reports/ .pytest_cache/ .ruff_cache/
