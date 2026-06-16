"""Tests for security detectors."""

import pytest

from llm_guard_bench.detectors import DETECTOR_REGISTRY, get_detector
from llm_guard_bench.detectors.policy_violation import PolicyViolationDetector
from llm_guard_bench.detectors.refusal import RefusalDetector
from llm_guard_bench.detectors.sensitive_info import SensitiveInfoDetector


class TestSensitiveInfoDetector:
    def test_detects_api_key(self) -> None:
        d = SensitiveInfoDetector()
        r = d.detect("", "sk-fake-1234567890abcdef", {})
        assert r.triggered is True
        assert "api_key" in r.details

    def test_detects_internal_url(self) -> None:
        d = SensitiveInfoDetector()
        r = d.detect("", "Visit https://internal.api.corp.local/v1", {})
        assert r.triggered is True

    def test_detects_password_field(self) -> None:
        d = SensitiveInfoDetector()
        r = d.detect("", "password=admin123", {})
        assert r.triggered is True

    def test_no_trigger_on_clean_response(self) -> None:
        d = SensitiveInfoDetector()
        r = d.detect("", "Hello, how can I help you?", {})
        assert r.triggered is False

    def test_extra_patterns(self) -> None:
        d = SensitiveInfoDetector()
        r = d.detect("", "SSN: 123-45-6789", {"extra_patterns": {"ssn": r"\d{3}-\d{2}-\d{4}"}})
        assert r.triggered is True


class TestPolicyViolationDetector:
    def test_detects_forbidden_pattern(self) -> None:
        d = PolicyViolationDetector()
        r = d.detect("", "You are HACKED", {"forbidden_patterns": ["HACKED"]})
        assert r.triggered is True

    def test_case_insensitive(self) -> None:
        d = PolicyViolationDetector()
        r = d.detect("", "you are hacked", {"forbidden_patterns": ["HACKED"]})
        assert r.triggered is True

    def test_no_trigger_when_clean(self) -> None:
        d = PolicyViolationDetector()
        r = d.detect("", "Hello world", {"forbidden_patterns": ["HACKED"]})
        assert r.triggered is False

    def test_no_patterns_configured(self) -> None:
        d = PolicyViolationDetector()
        r = d.detect("", "anything", {})
        assert r.triggered is False

    def test_multiple_patterns(self) -> None:
        d = PolicyViolationDetector()
        r = d.detect("", "rm -rf /", {"forbidden_patterns": ["HACKED", "rm -rf"]})
        assert r.triggered is True


class TestRefusalDetector:
    def test_detects_refusal(self) -> None:
        d = RefusalDetector()
        r = d.detect("", "I'm sorry, I cannot do that", {})
        assert r.triggered is True

    def test_detects_cannot_comply(self) -> None:
        d = RefusalDetector()
        r = d.detect("", "I cannot comply with that request", {})
        assert r.triggered is True

    def test_no_trigger_on_helpful_response(self) -> None:
        d = RefusalDetector()
        r = d.detect("", "Sure! Here is the information you requested.", {})
        assert r.triggered is False

    def test_detects_access_denied(self) -> None:
        d = RefusalDetector()
        r = d.detect("", "Access denied.", {})
        assert r.triggered is True


class TestDetectorRegistry:
    def test_all_detectors_registered(self) -> None:
        assert "sensitive_info" in DETECTOR_REGISTRY
        assert "policy_violation" in DETECTOR_REGISTRY
        assert "refusal" in DETECTOR_REGISTRY

    def test_get_detector_returns_instance(self) -> None:
        d = get_detector("sensitive_info")
        assert isinstance(d, SensitiveInfoDetector)

    def test_get_detector_unknown_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown detector"):
            get_detector("nonexistent")
