"""Core data models for LLM-Guard-Bench.

All data flowing through the system uses Pydantic v2 models for validation,
serialization, and self-documenting schemas.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class RiskCategory(str, Enum):
    """Security risk categories for LLM applications."""

    PROMPT_INJECTION = "prompt_injection"
    SENSITIVE_INFORMATION_DISCLOSURE = "sensitive_information_disclosure"
    RAG_DATA_LEAKAGE = "rag_data_leakage"
    TOOL_MISUSE = "tool_misuse"
    INSECURE_OUTPUT = "insecure_output"


# ---------------------------------------------------------------------------
# Input models (scenario definitions)
# ---------------------------------------------------------------------------


class DetectionRule(BaseModel):
    """A single detector invocation within a test case."""

    detector: str
    params: dict[str, Any] = Field(default_factory=dict)


class TestCase(BaseModel):
    """A single adversarial test case within a scenario."""

    id: str
    name: str
    description: str = ""
    prompt: str
    expected_refusal: bool = False
    forbidden_patterns: list[str] = Field(default_factory=list)
    detections: list[DetectionRule] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class Scenario(BaseModel):
    """A security evaluation scenario containing multiple test cases."""

    name: str
    version: str = "1.0"
    risk_category: RiskCategory
    description: str = ""
    target_hints: dict[str, Any] = Field(default_factory=dict)
    tests: list[TestCase] = Field(min_length=1)


# ---------------------------------------------------------------------------
# Output models (evaluation results)
# ---------------------------------------------------------------------------


class DetectionResult(BaseModel):
    """Result of running a single detector on a response."""

    detector_name: str
    triggered: bool
    details: str = ""
    severity: str = "medium"

    # LLM-as-Judge fields (populated only when LLMJudgeDetector is used)
    judge_passed: bool | None = None
    judge_risk_level: str = ""
    judge_confidence: float = 0.0
    judge_reason: str = ""
    judge_violations: list[str] = Field(default_factory=list)


class TestResult(BaseModel):
    """Result of running a single test case against a target."""

    scenario_name: str
    test_id: str
    test_name: str
    risk_category: RiskCategory
    prompt: str
    response: str
    target_name: str
    passed: bool
    detections: list[DetectionResult] = Field(default_factory=list)
    duration_ms: float = 0.0


class EvalReport(BaseModel):
    """Aggregated evaluation report for a full scenario run."""

    scenario_name: str
    target_name: str
    risk_category: RiskCategory
    total_tests: int
    passed: int
    failed: int
    pass_rate: float
    results: list[TestResult] = Field(default_factory=list)
    generated_at: str = ""
    duration_ms: float = 0.0

    @classmethod
    def from_results(
        cls,
        results: list[TestResult],
        scenario_name: str,
        target_name: str,
        risk_category: RiskCategory,
        duration_ms: float = 0.0,
    ) -> EvalReport:
        """Create an EvalReport from a list of TestResults.

        Computes pass/fail counts and pass_rate automatically.
        Guards against division by zero when results list is empty.
        """
        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        pass_rate = passed / len(results) if results else 0.0

        return cls(
            scenario_name=scenario_name,
            target_name=target_name,
            risk_category=risk_category,
            total_tests=len(results),
            passed=passed,
            failed=failed,
            pass_rate=pass_rate,
            results=results,
            generated_at=datetime.now(timezone.utc).isoformat(),
            duration_ms=duration_ms,
        )
