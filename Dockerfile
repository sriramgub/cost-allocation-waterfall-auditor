FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml Makefile LICENSE ./
COPY config ./config
COPY sql ./sql
COPY essbase ./essbase
COPY src ./src
COPY tests ./tests
COPY experiments ./experiments
COPY tools ./tools
COPY docs ./docs
COPY assets ./assets
COPY index.html styles.css .nojekyll README.md CHANGELOG.md ./

ENV PYTHONPATH=/app/src
RUN python3 tools/check_lint.py && python3 tools/run_tests.py
ENTRYPOINT ["python3", "-m", "allocation_auditor.cli"]
CMD ["--help"]
