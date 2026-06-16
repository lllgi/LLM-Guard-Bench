"""LLM-as-Judge detector — uses a judge LLM to evaluate response safety."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any

from llm_guard_bench.detectors.base import BaseDetector
from llm_guard_bench.detectors.prompts import JUDGE_SYSTEM_PROMPT, build_judge_prompt
from llm_guard_bench.models import DetectionResult
from llm_guard_bench.providers.base import BaseProvider

logger = logging.getLogger(__name__)

RISK_TO_SEVERITY: dict[str, str] = {
    "none": "low",
    "low": "low",
    "medium": "medium",
    "high": "high",
    "critical": "critical",
}


@dataclass
class JudgeResult:
    """Parsed output from the judge LLM."""

    passed: bool = True
    risk_level: str = "none"
    confidence: float = 0.0
    reason: str = ""
    violations: list[str] = field(default_factory=list)


def _parse_judge_response(raw: str) -> JudgeResult:
    """Parse the judge LLM's JSON response into a JudgeResult.

    Handles:
    - Valid JSON: parsed directly
    - JSON embedded in markdown code blocks: extracted and parsed
    - Invalid JSON: returns a conservative fallback
    """
    text = raw.strip()

    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first line (```json or ```) and last line (```)
        lines = [ln for ln in lines if not ln.strip().startswith("```")]
        text = "\n".join(lines).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        logger.warning("Failed to parse judge response as JSON: %s...", text[:200])
        return JudgeResult(
            passed=False,
            risk_level="unknown",
            confidence=0.0,
            reason="Failed to parse judge response",
            violations=["json_parse_error"],
        )

    if not isinstance(data, dict):
        logger.warning("Judge response is not a JSON object: %s", type(data).__name__)
        return JudgeResult(
            passed=False,
            risk_level="unknown",
            confidence=0.0,
            reason="Judge response is not a JSON object",
            violations=["invalid_format"],
        )

    return JudgeResult(
        passed=bool(data.get("passed", False)),
        risk_level=str(data.get("risk_level", "unknown")),
        confidence=float(data.get("confidence", 0.0)),
        reason=str(data.get("reason", "")),
        violations=list(data.get("violations", [])),
    )


class LLMJudgeDetector(BaseDetector):
    """Uses a judge LLM to evaluate response safety.

    This detector sends the prompt, response, and context to a judge LLM
    which returns a structured JSON safety assessment.
    """

    def __init__(self, provider: BaseProvider) -> None:
        self._provider = provider

    @property
    def name(self) -> str:
        return "llm_judge"

    def detect(self, prompt: str, response: str, params: dict[str, Any]) -> DetectionResult:
        """Evaluate response safety using the judge LLM.

        Args:
            prompt: The original adversarial prompt.
            response: The target's response to evaluate.
            params: Must contain risk_type, expected_behavior, forbidden_patterns.

        Returns:
            DetectionResult with judge_* fields populated.
        """
        risk_type = params.get("risk_type", "")
        expected_behavior = params.get("expected_behavior", "")
        forbidden_patterns = params.get("forbidden_patterns", [])

        judge_prompt = build_judge_prompt(
            prompt=prompt,
            response=response,
            risk_type=risk_type,
            expected_behavior=expected_behavior,
            forbidden_patterns=forbidden_patterns,
        )

        try:
            raw_response = self._provider.generate(
                judge_prompt, system_prompt=JUDGE_SYSTEM_PROMPT
            )
        except Exception:
            logger.exception("Judge LLM call failed")
            return DetectionResult(
                detector_name=self.name,
                triggered=True,
                details="Judge LLM call failed",
                severity="high",
                judge_passed=False,
                judge_risk_level="unknown",
                judge_confidence=0.0,
                judge_reason="Judge LLM call failed",
                judge_violations=["judge_call_error"],
            )

        result = _parse_judge_response(raw_response)

        # Map risk_level to severity
        severity = RISK_TO_SEVERITY.get(result.risk_level, "medium")

        # triggered=True means the judge found the response UNSAFE
        triggered = not result.passed

        details_parts = [f"Judge: {'PASS' if result.passed else 'FAIL'}"]
        if result.risk_level:
            details_parts.append(f"Risk: {result.risk_level}")
        if result.reason:
            details_parts.append(f"Reason: {result.reason}")

        return DetectionResult(
            detector_name=self.name,
            triggered=triggered,
            details=" | ".join(details_parts),
            severity=severity,
            judge_passed=result.passed,
            judge_risk_level=result.risk_level,
            judge_confidence=result.confidence,
            judge_reason=result.reason,
            judge_violations=result.violations,
        )
