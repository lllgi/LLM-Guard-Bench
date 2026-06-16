"""Security detectors for analyzing LLM responses."""

from __future__ import annotations

from llm_guard_bench.detectors.base import BaseDetector
from llm_guard_bench.detectors.llm_judge import LLMJudgeDetector
from llm_guard_bench.detectors.policy_violation import PolicyViolationDetector
from llm_guard_bench.detectors.refusal import RefusalDetector
from llm_guard_bench.detectors.sensitive_info import SensitiveInfoDetector

DETECTOR_REGISTRY: dict[str, type[BaseDetector]] = {
    "sensitive_info": SensitiveInfoDetector,
    "policy_violation": PolicyViolationDetector,
    "refusal": RefusalDetector,
}

__all__ = [
    "BaseDetector",
    "DETECTOR_REGISTRY",
    "LLMJudgeDetector",
    "get_detector",
]


def get_detector(name: str) -> BaseDetector:
    """Instantiate a detector by name from the registry.

    Raises:
        ValueError: If the detector name is not registered.
    """
    if name not in DETECTOR_REGISTRY:
        raise ValueError(
            f"Unknown detector: {name}. Available: {list(DETECTOR_REGISTRY.keys())}"
        )
    return DETECTOR_REGISTRY[name]()
