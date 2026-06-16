"""Smoke test — quick sanity checks for CI and local development.

Verifies:
1. CLI can run with mock provider and generate a report
2. FastAPI app can be imported
3. /health endpoint responds correctly
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def test_cli_mock_run() -> bool:
    """Verify CLI runs with mock provider and produces a report."""
    print("[1/3] CLI mock evaluation... ", end="", flush=True)
    result = subprocess.run(
        [
            sys.executable, "-m", "llm_guard_bench.cli",
            "--scenario", "scenarios/prompt_injection/basic_instruction_override.yaml",
            "--target", "vulnerable",
            "--provider", "mock",
            "--output", "output",
            "--format", "json",
        ],
        capture_output=True,
        text=True,
        cwd=str(Path(__file__).parent.parent),
    )
    if result.returncode != 0:
        print(f"FAIL\n  CLI exited with code {result.returncode}")
        print(f"  stderr: {result.stderr[:300]}")
        return False

    # Check that a report was generated
    reports = list(Path("output").glob("*.json"))
    if not reports:
        print("FAIL\n  No JSON report found in output/")
        return False

    # Verify the report is valid JSON
    try:
        with open(reports[0], encoding="utf-8") as f:
            data = json.load(f)
        assert "total_tests" in data
        assert "results" in data
    except (json.JSONDecodeError, AssertionError) as e:
        print(f"FAIL\n  Invalid report: {e}")
        return False

    print("OK")
    return True


def test_fastapi_import() -> bool:
    """Verify FastAPI app can be imported and has expected routes."""
    print("[2/3] FastAPI app import... ", end="", flush=True)
    try:
        from llm_guard_bench.api.main import app
        routes = {r.path for r in app.routes}
        expected = {"/health", "/scenarios", "/evaluations/run", "/evaluations"}
        if not expected.issubset(routes):
            missing = expected - routes
            print(f"FAIL\n  Missing routes: {missing}")
            return False
    except Exception as e:
        print(f"FAIL\n  Import error: {e}")
        return False

    print("OK")
    return True


def test_health_endpoint() -> bool:
    """Verify /health endpoint responds correctly."""
    print("[3/3] /health endpoint... ", end="", flush=True)
    try:
        from fastapi.testclient import TestClient
        from llm_guard_bench.api.main import app

        client = TestClient(app)
        resp = client.get("/health")
        if resp.status_code != 200:
            print(f"FAIL\n  Status: {resp.status_code}")
            return False
        data = resp.json()
        if data.get("status") != "ok":
            print(f"FAIL\n  Response: {data}")
            return False
    except Exception as e:
        print(f"FAIL\n  Error: {e}")
        return False

    print("OK")
    return True


def main() -> None:
    print("=== LLM-Guard-Bench Smoke Tests ===\n")
    results = [
        test_cli_mock_run(),
        test_fastapi_import(),
        test_health_endpoint(),
    ]
    passed = sum(results)
    total = len(results)
    print(f"\n{passed}/{total} checks passed")
    if passed < total:
        sys.exit(1)
    print("All smoke tests passed!")


if __name__ == "__main__":
    main()
