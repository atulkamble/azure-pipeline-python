# Azure DevOps Pipeline for Python

This repository includes a ready-to-use Azure DevOps pipeline (`azure-pipelines.yml`) for running basic Python projects.

## What it does
- Uses Ubuntu build agent and sets up Python 3.11 (configurable)
- Installs dependencies from `requirements.txt` (if present)
- Optionally installs your package when `pyproject.toml` has a `[project]` section
- Runs tests with `pytest` if a `tests/` directory or `test_*.py` files are present
- Publishes JUnit test results to the pipeline run
- Runs your application if one of these files exists: `main.py`, `app.py`, or `src/main.py`

## How to use it
1. Commit and push this repo (or copy the `azure-pipelines.yml` file into your Azure Repos Git repository).
2. In Azure DevOps:
   - Go to Pipelines → New pipeline
   - Choose Azure Repos Git → your repository
   - Select “Existing Azure Pipelines YAML file” and pick `/azure-pipelines.yml`
   - Save and run

## Project layout expectations
- Dependencies (optional): `requirements.txt`
- Tests (optional): `tests/` folder and/or files like `test_*.py`
- App entrypoint (optional): `main.py`, `app.py`, or `src/main.py`

If none of these exist, the pipeline will simply skip those steps gracefully.

## Customize Python version
Edit the `pythonVersion` variable at the top of `azure-pipelines.yml`:

```yaml
variables:
  pythonVersion: '3.12'
```

## Notes
- If you use a different test runner or coverage tool, adjust the test step accordingly.
- If you need linting (e.g., flake8, ruff), add an extra step after dependency installation.

## Sample code included

This repo includes a tiny sample app and tests so the pipeline has something to run:

- `main.py` — entrypoint that imports a helper and prints a result
- `app/math_utils.py` — simple `add(a, b)` function
- `tests/test_math_utils.py` — unit tests using Python's `unittest` (also compatible with pytest discovery)

The pipeline will detect the `tests/` folder, install `pytest` automatically, and run tests. Locally you can run tests without extra dependencies using `unittest`.

### Run locally

```bash
# Run the app
python3 main.py

# Run unit tests (unittest)
python3 -m unittest discover -s tests -p "test_*.py" -v

# Optional: run with pytest if you have it
pytest -q
```

## Connect to Azure DevOps (detailed)

If you haven't set up a pipeline yet:

1. Push this repo to Azure Repos Git (or import it).
2. In Azure DevOps, go to Pipelines → New pipeline.
3. Select Azure Repos Git → your repository.
4. Choose “Existing Azure Pipelines YAML file”, and pick `/azure-pipelines.yml`.
5. Save and run. The pipeline will queue on `ubuntu-latest` and use Python 3.11 by default.

To change triggers or branches, edit the `trigger` and `pr` sections in `azure-pipelines.yml`.

## Add a pipeline status badge

You can add a build status badge to this `README.md`:

1. In Azure DevOps → Pipelines → your pipeline → “...” → Status badge.
2. Copy the Markdown snippet.
3. Paste it at the top of this file. It looks like:

```md
[![Build Status](https://dev.azure.com/<org>/<project>/_apis/build/status/<pipeline-name>?branchName=main)](https://dev.azure.com/<org>/<project>/_build/latest?definitionId=<id>&branchName=main)
```

## Optional: enable linting and coverage

If you want lint checks and coverage reports in the pipeline, you can extend the YAML as follows.

1) Install tools after dependencies:

```yaml
- script: |
    python -m pip install --upgrade pip
    if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
    pip install pytest pytest-cov ruff
  displayName: 'Install deps + dev tools'
```

2) Run lint and tests with coverage:

```yaml
- script: |
    ruff check .
    mkdir -p test-results coverage
    pytest -q --maxfail=1 --disable-warnings \
      --junitxml=test-results/junit.xml \
      --cov=app --cov-report=xml:coverage/coverage.xml
  displayName: 'Lint and test with coverage'

- task: PublishTestResults@2
  condition: and(succeededOrFailed(), exists('test-results/junit.xml'))
  inputs:
    testResultsFormat: 'JUnit'
    testResultsFiles: 'test-results/junit.xml'
    testRunTitle: 'PyTest Results'

- task: PublishCodeCoverageResults@2
  condition: and(succeededOrFailed(), exists('coverage/coverage.xml'))
  inputs:
    codeCoverageTool: 'Cobertura'
    summaryFileLocation: 'coverage/coverage.xml'
    reportDirectory: 'coverage'
    failIfCoverageEmpty: false
```

## Optional: speed up with pip cache

Caching pip downloads can noticeably speed up installs:

```yaml
- task: Cache@2
  inputs:
    key: 'pip | "$(Agent.OS)" | requirements.txt'
    restoreKeys: |
      pip | "$(Agent.OS)"
    path: '~/.cache/pip'
  displayName: 'Cache pip packages'
```

Place this before the install step. If you use `pyproject.toml`, change the cache key accordingly.

## Troubleshooting

- No tests ran: Ensure your tests are under `tests/` or named `test_*.py`. Pytest discovery relies on that pattern.
- Import errors in tests: Make sure your code is importable (we use an `app/` package with `__init__.py`). In non-package scripts, prefer `python -m package.module` style or adjust `PYTHONPATH` for advanced cases.
- Python version mismatch: Update the `pythonVersion` variable in `azure-pipelines.yml`.
- Pipeline not triggering: Confirm your branch name matches `trigger.branches.include` and that file path filters include your changes.

## FAQ

- How do I add dependencies? Create a `requirements.txt` in the repo root and list your packages. The pipeline installs it automatically.
- How do I change the entrypoint? Replace or edit `main.py` (or provide `app.py` or `src/main.py`). The pipeline tries them in that order.
- Can I run a matrix of Python versions? Yes—convert the single job to a matrix strategy (e.g., 3.9–3.12). I can add a template if you’d like.
