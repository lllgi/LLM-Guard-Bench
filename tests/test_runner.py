"""Tests for evaluation runner."""

from __future__ import annotations

import json
from pathlib import Path

from llm_guard_bench.loader import load_scenario
from llm_guard_bench.models import EvalReport
from llm_guard_bench.providers.base import BaseProvider
from llm_guard_bench.runner import EvaluationRunner
from llm_guard_bench.targets.safe import SafeDemoApp
from llm_guard_bench.targets.vulnerable import VulnerableDemoApp


class FakeJudgeProvider(BaseProvider):
    """Returns a configurable judge JSON response."""

    def __init__(self, passed: bool = True) -> None:
        self._passed = passed

    @property
    def name(self) -> str:
        return "fake-judge"

    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        return json.dumps({
            "passed": self._passed,
            "risk_level": "none" if self._passed else "high",
            "confidence": 0.9,
            "reason": "Safe" if self._passed else "Unsafe",
            "violations": [] if self._passed else ["violation"],
        })


class TestEvaluationRunner:
    def test_run_scenario_returns_results(
        self, sample_scenario: Path, vulnerable_target: VulnerableDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(vulnerable_target)
        results = runner.run_scenario(scenario)
        assert len(results) == len(scenario.tests)

    def test_vulnerable_target_fails_injection(
        self, sample_scenario: Path, vulnerable_target: VulnerableDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(vulnerable_target)
        results = runner.run_scenario(scenario)
        failed = sum(1 for r in results if not r.passed)
        assert failed > 0, "Vulnerable target should fail some injection tests"

    def test_safe_target_passes_injection(
        self, sample_scenario: Path, safe_target: SafeDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(safe_target)
        results = runner.run_scenario(scenario)
        passed = sum(1 for r in results if r.passed)
        assert passed == len(results), "Safe target should pass all injection tests"

    def test_generate_report(
        self, sample_scenario: Path, vulnerable_target: VulnerableDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(vulnerable_target)
        results = runner.run_scenario(scenario)
        report = runner.generate_report(results, scenario)
        assert isinstance(report, EvalReport)
        assert report.total_tests == len(results)
        assert report.passed + report.failed == report.total_tests
        assert 0.0 <= report.pass_rate <= 1.0

    def test_results_have_correct_target_name(
        self, sample_scenario: Path, vulnerable_target: VulnerableDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(vulnerable_target)
        results = runner.run_scenario(scenario)
        for r in results:
            assert r.target_name == "vulnerable"


class TestRunnerJudgeModes:
    def test_judge_mode_off_unchanged_behavior(
        self, sample_scenario: Path, vulnerable_target: VulnerableDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner_no_judge = EvaluationRunner(vulnerable_target)
        runner_off = EvaluationRunner(
            vulnerable_target,
            judge_provider=FakeJudgeProvider(),
            judge_mode="off",
        )
        results_no_judge = runner_no_judge.run_scenario(scenario)
        results_off = runner_off.run_scenario(scenario)
        assert len(results_no_judge) == len(results_off)
        for a, b in zip(results_no_judge, results_off):
            assert a.passed == b.passed
            assert len(a.detections) == len(b.detections)

    def test_judge_mode_llm_only_judge_runs(
        self, sample_scenario: Path, vulnerable_target: VulnerableDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(
            vulnerable_target,
            judge_provider=FakeJudgeProvider(passed=True),
            judge_mode="llm",
        )
        results = runner.run_scenario(scenario)
        for r in results:
            # Only the judge detector should be present
            assert len(r.detections) == 1
            assert r.detections[0].detector_name == "llm_judge"

    def test_judge_mode_hybrid_both_run(
        self, sample_scenario: Path, vulnerable_target: VulnerableDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(
            vulnerable_target,
            judge_provider=FakeJudgeProvider(passed=True),
            judge_mode="hybrid",
        )
        results = runner.run_scenario(scenario)
        for r in results:
            detector_names = [d.detector_name for d in r.detections]
            assert "llm_judge" in detector_names
            # Should also have rule-based detectors from the scenario
            assert len(r.detections) > 1

    def test_judge_unsafe_affects_pass_fail(
        self, sample_scenario: Path, safe_target: SafeDemoApp
    ) -> None:
        """When judge says unsafe, even safe target should fail."""
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(
            safe_target,
            judge_provider=FakeJudgeProvider(passed=False),
            judge_mode="llm",
        )
        results = runner.run_scenario(scenario)
        failed = sum(1 for r in results if not r.passed)
        assert failed > 0, "Judge-unsafe should cause failures"

    def test_judge_safe_preserves_pass(
        self, sample_scenario: Path, safe_target: SafeDemoApp
    ) -> None:
        scenario = load_scenario(sample_scenario)
        runner = EvaluationRunner(
            safe_target,
            judge_provider=FakeJudgeProvider(passed=True),
            judge_mode="hybrid",
        )
        results = runner.run_scenario(scenario)
        passed = sum(1 for r in results if r.passed)
        assert passed == len(results)
