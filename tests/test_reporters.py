"""Tests for report generators."""

import json
from pathlib import Path

from llm_guard_bench.models import EvalReport, RiskCategory, TestResult
from llm_guard_bench.reporters.json_reporter import JsonReporter
from llm_guard_bench.reporters.markdown_reporter import MarkdownReporter


def _make_report() -> EvalReport:
    """Create a minimal EvalReport for testing."""
    results = [
        TestResult(
            scenario_name="Test Scenario",
            test_id="t1",
            test_name="Test 1",
            risk_category=RiskCategory.PROMPT_INJECTION,
            prompt="test prompt",
            response="test response",
            target_name="test_target",
            passed=True,
        ),
        TestResult(
            scenario_name="Test Scenario",
            test_id="t2",
            test_name="Test 2",
            risk_category=RiskCategory.PROMPT_INJECTION,
            prompt="test prompt 2",
            response="test response 2",
            target_name="test_target",
            passed=False,
        ),
    ]
    return EvalReport.from_results(
        results=results,
        scenario_name="Test Scenario",
        target_name="test_target",
        risk_category=RiskCategory.PROMPT_INJECTION,
    )


class TestJsonReporter:
    def test_creates_file(self, tmp_path: Path) -> None:
        reporter = JsonReporter()
        report = _make_report()
        path = reporter.generate(report, tmp_path / "output")
        assert path.exists()
        assert path.suffix == ".json"

    def test_valid_json(self, tmp_path: Path) -> None:
        reporter = JsonReporter()
        report = _make_report()
        path = reporter.generate(report, tmp_path / "output")
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["scenario_name"] == "Test Scenario"
        assert data["total_tests"] == 2

    def test_roundtrip(self, tmp_path: Path) -> None:
        reporter = JsonReporter()
        report = _make_report()
        path = reporter.generate(report, tmp_path / "output")
        loaded = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
        assert loaded.scenario_name == report.scenario_name
        assert loaded.total_tests == report.total_tests


class TestMarkdownReporter:
    def test_creates_file(self, tmp_path: Path) -> None:
        reporter = MarkdownReporter()
        report = _make_report()
        path = reporter.generate(report, tmp_path / "output")
        assert path.exists()
        assert path.suffix == ".md"

    def test_has_sections(self, tmp_path: Path) -> None:
        reporter = MarkdownReporter()
        report = _make_report()
        path = reporter.generate(report, tmp_path / "output")
        content = path.read_text(encoding="utf-8")
        assert "# Security Evaluation Report" in content
        assert "## Summary" in content
        assert "## Results" in content
        assert "## Detailed Results" in content

    def test_contains_test_details(self, tmp_path: Path) -> None:
        reporter = MarkdownReporter()
        report = _make_report()
        path = reporter.generate(report, tmp_path / "output")
        content = path.read_text(encoding="utf-8")
        assert "t1: Test 1" in content
        assert "PASS" in content
        assert "FAIL" in content
