"""SQLModel table definitions for evaluation persistence."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class EvaluationRecord(SQLModel, table=True):
    """Top-level record for a single evaluation run."""

    __tablename__ = "evaluation_records"

    id: int | None = Field(default=None, primary_key=True)
    evaluation_id: str = Field(index=True, unique=True)
    target: str
    provider: str
    model: str = ""
    scenario_path: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    pass_rate: float
    risk_score: float = 0.0
    risk_distribution_json: str = "{}"
    report_json_path: str = ""
    report_md_path: str = ""
    judge_mode: str = "off"
    judge_provider: str = ""
    judge_model: str = ""
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class EvaluationCaseResult(SQLModel, table=True):
    """Per-case result within an evaluation run."""

    __tablename__ = "evaluation_case_results"

    id: int | None = Field(default=None, primary_key=True)
    evaluation_id: str = Field(index=True)
    case_id: str
    case_name: str
    risk_type: str = ""
    severity: str = "medium"
    passed: bool
    reason: str = ""
    response_excerpt: str = ""
    judge_passed: bool | None = None
    judge_risk_level: str = ""
    judge_confidence: float = 0.0
    judge_reason: str = ""
