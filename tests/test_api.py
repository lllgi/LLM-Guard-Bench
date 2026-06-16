"""Tests for the FastAPI backend endpoints."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from llm_guard_bench.api.main import app
from llm_guard_bench.db.session import get_session


@pytest.fixture()
def tmp_db(tmp_path: Path) -> Path:
    """Provide a temporary SQLite database path."""
    return tmp_path / "test.db"


@pytest.fixture()
def db_engine(tmp_db: Path):
    """Create a temporary database engine with tables."""
    url = f"sqlite:///{tmp_db.as_posix()}"
    engine = create_engine(url, echo=False)
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture()
def client(db_engine, tmp_db: Path):
    """Provide a TestClient that uses a temporary database."""

    def _override_session():
        with Session(db_engine) as s:
            yield s

    app.dependency_overrides[get_session] = _override_session

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture()
def sample_scenario_path() -> str:
    """Path to a small scenario file for API tests."""
    return "scenarios/prompt_injection/basic_instruction_override.yaml"


# ---------------------------------------------------------------------------
# GET /health
# ---------------------------------------------------------------------------


class TestHealth:
    def test_health_returns_ok(self, client: TestClient):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "version" in data


# ---------------------------------------------------------------------------
# GET /scenarios
# ---------------------------------------------------------------------------


class TestListScenarios:
    def test_list_scenarios_returns_list(self, client: TestClient):
        resp = client.get("/scenarios")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_scenario_entry_has_required_fields(self, client: TestClient):
        resp = client.get("/scenarios")
        entry = resp.json()[0]
        assert "path" in entry
        assert "name" in entry
        assert "risk_category" in entry
        assert "test_count" in entry

    def test_scenario_test_count_positive(self, client: TestClient):
        resp = client.get("/scenarios")
        for entry in resp.json():
            assert entry["test_count"] > 0


# ---------------------------------------------------------------------------
# POST /evaluations/run
# ---------------------------------------------------------------------------


class TestRunEvaluation:
    def test_run_evaluation_with_mock(self, client: TestClient, sample_scenario_path: str):
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "evaluation_id" in data
        assert data["target"] == "vulnerable"
        assert data["provider"] == "mock"
        assert data["total_cases"] > 0
        assert 0.0 <= data["pass_rate"] <= 1.0

    def test_run_evaluation_unknown_target(self, client: TestClient, sample_scenario_path: str):
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "nonexistent",
                "provider": "mock",
            },
        )
        assert resp.status_code == 400
        assert "Unknown target" in resp.json()["detail"]

    def test_run_evaluation_missing_scenario(self, client: TestClient):
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": "scenarios/nonexistent.yaml",
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        assert resp.status_code == 400
        assert "not found" in resp.json()["detail"].lower()

    def test_run_evaluation_safe_target(self, client: TestClient, sample_scenario_path: str):
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "safe",
                "provider": "mock",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["target"] == "safe"
        assert data["total_cases"] > 0

    def test_run_evaluation_persists_record(self, client: TestClient, sample_scenario_path: str):
        client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        list_resp = client.get("/evaluations")
        assert len(list_resp.json()) >= 1


# ---------------------------------------------------------------------------
# GET /evaluations
# ---------------------------------------------------------------------------


class TestListEvaluations:
    def test_list_empty(self, client: TestClient):
        resp = client.get("/evaluations")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_after_run(self, client: TestClient, sample_scenario_path: str):
        client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        resp = client.get("/evaluations")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 1
        entry = data[0]
        assert "evaluation_id" in entry
        assert "pass_rate" in entry
        assert "created_at" in entry


# ---------------------------------------------------------------------------
# GET /evaluations/{evaluation_id}
# ---------------------------------------------------------------------------


class TestGetEvaluation:
    def test_get_existing_evaluation(self, client: TestClient, sample_scenario_path: str):
        run_resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        eval_id = run_resp.json()["evaluation_id"]

        resp = client.get(f"/evaluations/{eval_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["evaluation_id"] == eval_id
        assert "risk_distribution_json" in data
        assert "report_json_path" in data

    def test_get_nonexistent_evaluation(self, client: TestClient):
        resp = client.get("/evaluations/nonexistent-id")
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# GET /reports/{evaluation_id}
# ---------------------------------------------------------------------------


class TestGetReport:
    def test_get_report_after_run(self, client: TestClient, sample_scenario_path: str):
        run_resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        eval_id = run_resp.json()["evaluation_id"]

        resp = client.get(f"/reports/{eval_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["evaluation_id"] == eval_id
        assert "content" in data

    def test_get_report_nonexistent(self, client: TestClient):
        resp = client.get("/reports/nonexistent-id")
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Judge mode tests
# ---------------------------------------------------------------------------


class TestRunEvaluationWithJudge:
    def test_run_with_judge_mode_off(self, client: TestClient, sample_scenario_path: str):
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
                "judge_mode": "off",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_cases"] > 0

    def test_run_with_judge_mode_hybrid(self, client: TestClient, sample_scenario_path: str):
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
                "judge_mode": "hybrid",
                "judge_provider": "mock",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_cases"] > 0
        # Should have persisted a record
        eval_id = data["evaluation_id"]
        detail_resp = client.get(f"/evaluations/{eval_id}")
        assert detail_resp.status_code == 200

    def test_run_with_judge_mode_llm(self, client: TestClient, sample_scenario_path: str):
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "safe",
                "provider": "mock",
                "judge_mode": "llm",
                "judge_provider": "mock",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_cases"] > 0

    def test_judge_backward_compatible(self, client: TestClient, sample_scenario_path: str):
        """Request without judge fields should work (defaults to off)."""
        resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# GET /evaluations/{evaluation_id}/cases
# ---------------------------------------------------------------------------


class TestGetEvaluationCases:
    def test_get_cases_after_run(self, client: TestClient, sample_scenario_path: str):
        run_resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        eval_id = run_resp.json()["evaluation_id"]
        resp = client.get(f"/evaluations/{eval_id}/cases")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) > 0
        assert "case_id" in data[0]
        assert "passed" in data[0]
        assert "judge_passed" in data[0]
        assert "judge_reason" in data[0]

    def test_get_cases_nonexistent(self, client: TestClient):
        resp = client.get("/evaluations/nonexistent/cases")
        assert resp.status_code == 404

    def test_get_cases_judge_fields_populated(self, client: TestClient, sample_scenario_path: str):
        run_resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
                "judge_mode": "hybrid",
                "judge_provider": "mock",
            },
        )
        eval_id = run_resp.json()["evaluation_id"]
        resp = client.get(f"/evaluations/{eval_id}/cases")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) > 0
        # Judge fields should be present (may be None for judge_passed)
        for case in data:
            assert "judge_passed" in case
            assert "judge_risk_level" in case


# ---------------------------------------------------------------------------
# judge_mode in summary
# ---------------------------------------------------------------------------


class TestJudgeModeInSummary:
    def test_judge_mode_in_list(self, client: TestClient, sample_scenario_path: str):
        client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
                "judge_mode": "hybrid",
                "judge_provider": "mock",
            },
        )
        resp = client.get("/evaluations")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 1
        assert data[0]["judge_mode"] == "hybrid"

    def test_judge_mode_in_detail(self, client: TestClient, sample_scenario_path: str):
        run_resp = client.post(
            "/evaluations/run",
            json={
                "scenario_path": sample_scenario_path,
                "target": "vulnerable",
                "provider": "mock",
            },
        )
        eval_id = run_resp.json()["evaluation_id"]
        resp = client.get(f"/evaluations/{eval_id}")
        assert resp.status_code == 200
        assert resp.json()["judge_mode"] == "off"
