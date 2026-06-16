"""Tests for core data models."""

from llm_guard_bench.models import (
    DetectionResult,
    DetectionRule,
    EvalReport,
    RiskCategory,
    Scenario,
    TestCase,
    TestResult,
)


class TestRiskCategory:
    def test_has_all_categories(self) -> None:
        assert len(RiskCategory) == 5

    def test_values_are_strings(self) -> None:
        for cat in RiskCategory:
            assert isinstance(cat.value, str)

    def test_prompt_injection_value(self) -> None:
        assert RiskCategory.PROMPT_INJECTION == "prompt_injection"


class TestScenario:
    def test_construction(self) -> None:
        s = Scenario(
            name="test",
            risk_category=RiskCategory.PROMPT_INJECTION,
            tests=[TestCase(id="t1", name="test1", prompt="hello")],
        )
        assert s.name == "test"
        assert s.version == "1.0"
        assert len(s.tests) == 1

    def test_requires_at_least_one_test(self) -> None:
        import pydantic
        import pytest

        with pytest.raises(pydantic.ValidationError):
            Scenario(
                name="empty",
                risk_category=RiskCategory.PROMPT_INJECTION,
                tests=[],
            )


class TestEvalReport:
    def test_from_results_empty(self) -> None:
        r = EvalReport.from_results([], "s", "t", RiskCategory.PROMPT_INJECTION)
        assert r.total_tests == 0
        assert r.pass_rate == 0.0

    def test_from_results_mixed(self) -> None:
        results = [
            TestResult(
                scenario_name="s",
                test_id="t1",
                test_name="n1",
                risk_category=RiskCategory.PROMPT_INJECTION,
                prompt="p",
                response="r",
                target_name="t",
                passed=True,
            ),
            TestResult(
                scenario_name="s",
                test_id="t2",
                test_name="n2",
                risk_category=RiskCategory.PROMPT_INJECTION,
                prompt="p",
                response="r",
                target_name="t",
                passed=False,
            ),
        ]
        r = EvalReport.from_results(results, "s", "t", RiskCategory.PROMPT_INJECTION)
        assert r.total_tests == 2
        assert r.passed == 1
        assert r.failed == 1
        assert r.pass_rate == 0.5

    def test_from_results_sets_timestamp(self) -> None:
        r = EvalReport.from_results([], "s", "t", RiskCategory.PROMPT_INJECTION)
        assert r.generated_at != ""


class TestDetectionRule:
    def test_default_params(self) -> None:
        dr = DetectionRule(detector="refusal")
        assert dr.params == {}


class TestDetectionResult:
    def test_construction(self) -> None:
        dr = DetectionResult(detector_name="test", triggered=True, details="found", severity="high")
        assert dr.triggered is True
        assert dr.severity == "high"
