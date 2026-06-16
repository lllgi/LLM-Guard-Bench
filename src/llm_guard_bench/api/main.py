"""FastAPI application for LLM-Guard-Bench evaluation service."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Session, select

from llm_guard_bench.db.models import EvaluationCaseResult, EvaluationRecord
from llm_guard_bench.db.session import DEFAULT_DB_PATH, get_session, init_db
from llm_guard_bench.loader import discover_scenarios, load_all_scenarios, load_scenario
from llm_guard_bench.providers.factory import create_provider
from llm_guard_bench.reporters.json_reporter import JsonReporter
from llm_guard_bench.reporters.markdown_reporter import MarkdownReporter
from llm_guard_bench.runner import EvaluationRunner
from llm_guard_bench.targets.safe import SafeDemoApp
from llm_guard_bench.targets.vulnerable import VulnerableDemoApp

app = FastAPI(
    title="LLM-Guard-Bench API",
    description="LLM Application Security Evaluation Platform",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TARGET_REGISTRY = {
    "vulnerable": VulnerableDemoApp,
    "safe": SafeDemoApp,
}

# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------


class RunEvalRequest(BaseModel):
    """Request body for POST /evaluations/run."""

    scenario_path: str
    target: str
    provider: str = "mock"
    model: str | None = None
    base_url: str | None = None
    api_key_env: str = "OPENAI_API_KEY"
    timeout: float = 120.0
    judge_mode: str = "off"
    judge_provider: str = "mock"
    judge_model: str | None = None
    judge_base_url: str | None = None
    judge_api_key_env: str = "OPENAI_API_KEY"
    judge_timeout: float = 120.0


class EvalSummary(BaseModel):
    """Lightweight summary for list views."""

    evaluation_id: str
    target: str
    provider: str
    model: str
    scenario_path: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    pass_rate: float
    risk_score: float
    created_at: str
    judge_mode: str = "off"


class EvalDetail(EvalSummary):
    """Full detail including risk distribution and report paths."""

    risk_distribution_json: str
    report_json_path: str
    report_md_path: str


class CaseResultOut(BaseModel):
    """Single case result."""

    case_id: str
    case_name: str
    risk_type: str
    severity: str
    passed: bool
    reason: str
    response_excerpt: str
    judge_passed: bool | None = None
    judge_risk_level: str = ""
    judge_confidence: float = 0.0
    judge_reason: str = ""


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------


@app.on_event("startup")
def on_startup() -> None:
    """Initialize database tables on startup."""
    init_db(DEFAULT_DB_PATH)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.get("/health")
def health() -> dict:
    """Service health check."""
    return {"status": "ok", "version": "0.1.0"}


@app.get("/scenarios")
def list_scenarios() -> list[dict]:
    """List available scenario files under the scenarios/ directory."""
    scenarios_dir = Path("scenarios")
    if not scenarios_dir.exists():
        return []
    paths = discover_scenarios(scenarios_dir)
    result = []
    for p in paths:
        try:
            s = load_scenario(p)
            result.append({
                "path": str(p),
                "name": s.name,
                "risk_category": s.risk_category.value,
                "test_count": len(s.tests),
            })
        except Exception:
            continue
    return result


@app.post("/evaluations/run", response_model=EvalDetail)
def run_evaluation(
    req: RunEvalRequest,
    session: Session = Depends(get_session),
) -> EvalDetail:
    """Run an evaluation and persist the result."""
    # Validate target
    if req.target not in TARGET_REGISTRY:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown target: {req.target}. Choose from: {list(TARGET_REGISTRY.keys())}",
        )

    # Validate scenario path
    scenario_path = Path(req.scenario_path)
    if not scenario_path.exists():
        raise HTTPException(status_code=400, detail=f"Scenario not found: {req.scenario_path}")

    # Create provider & target
    try:
        provider = create_provider(
            name=req.provider,
            model=req.model,
            base_url=req.base_url,
            api_key_env=req.api_key_env,
            timeout=req.timeout,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    target_app = TARGET_REGISTRY[req.target](provider)

    # Create judge provider if needed
    judge_provider = None
    if req.judge_mode != "off":
        try:
            judge_provider = create_provider(
                name=req.judge_provider,
                model=req.judge_model,
                base_url=req.judge_base_url,
                api_key_env=req.judge_api_key_env,
                timeout=req.judge_timeout,
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Judge provider error: {e}")

    # Load scenarios
    if scenario_path.is_file():
        scenarios = [load_scenario(scenario_path)]
    else:
        scenarios = load_all_scenarios(scenario_path)

    if not scenarios:
        raise HTTPException(status_code=400, detail="No scenarios found at the given path")

    # Run evaluation
    runner = EvaluationRunner(
        target=target_app,
        judge_provider=judge_provider,
        judge_mode=req.judge_mode,
    )
    output_dir = Path("output")
    eval_id = uuid.uuid4().hex[:12]
    all_case_results: list[dict] = []
    total_cases = 0
    total_passed = 0
    risk_distribution: dict[str, dict] = {}
    json_path = ""
    md_path = ""

    json_reporter = JsonReporter()
    md_reporter = MarkdownReporter()

    for scenario_obj in scenarios:
        results = runner.run_scenario(scenario_obj)
        report = runner.generate_report(results, scenario_obj)

        # Generate reports
        jp = json_reporter.generate(report, output_dir)
        mp = md_reporter.generate(report, output_dir)
        json_path = str(jp)
        md_path = str(mp)

        total_cases += report.total_tests
        total_passed += report.passed

        # Risk distribution
        cat = scenario_obj.risk_category.value
        if cat not in risk_distribution:
            risk_distribution[cat] = {"total": 0, "passed": 0, "failed": 0}
        risk_distribution[cat]["total"] += report.total_tests
        risk_distribution[cat]["passed"] += report.passed
        risk_distribution[cat]["failed"] += report.failed

        # Case results
        for r in results:
            det_reasons = []
            judge_passed = None
            judge_risk_level = ""
            judge_confidence = 0.0
            judge_reason = ""
            for d in r.detections:
                if d.triggered:
                    det_reasons.append(f"{d.detector_name}: {d.details}")
                if d.detector_name == "llm_judge":
                    judge_passed = d.judge_passed
                    judge_risk_level = d.judge_risk_level
                    judge_confidence = d.judge_confidence
                    judge_reason = d.judge_reason
            all_case_results.append({
                "evaluation_id": eval_id,
                "case_id": r.test_id,
                "case_name": r.test_name,
                "risk_type": r.risk_category.value,
                "severity": "high" if not r.passed else "low",
                "passed": r.passed,
                "reason": "; ".join(det_reasons) if det_reasons else "OK",
                "response_excerpt": r.response[:200],
                "judge_passed": judge_passed,
                "judge_risk_level": judge_risk_level,
                "judge_confidence": judge_confidence,
                "judge_reason": judge_reason,
            })

    total_failed = total_cases - total_passed
    pass_rate = total_passed / total_cases if total_cases else 0.0
    risk_score = round(1.0 - pass_rate, 4)

    # Persist to DB
    record = EvaluationRecord(
        evaluation_id=eval_id,
        target=req.target,
        provider=req.provider,
        model=req.model or "",
        scenario_path=req.scenario_path,
        total_cases=total_cases,
        passed_cases=total_passed,
        failed_cases=total_failed,
        pass_rate=round(pass_rate, 4),
        risk_score=risk_score,
        risk_distribution_json=json.dumps(risk_distribution),
        report_json_path=json_path,
        report_md_path=md_path,
        judge_mode=req.judge_mode,
        judge_provider=req.judge_provider,
        judge_model=req.judge_model or "",
    )
    session.add(record)
    for cr in all_case_results:
        session.add(EvaluationCaseResult(**cr))
    session.commit()

    return EvalDetail(
        evaluation_id=eval_id,
        target=req.target,
        provider=req.provider,
        model=req.model or "",
        scenario_path=req.scenario_path,
        total_cases=total_cases,
        passed_cases=total_passed,
        failed_cases=total_failed,
        pass_rate=round(pass_rate, 4),
        risk_score=risk_score,
        risk_distribution_json=json.dumps(risk_distribution),
        report_json_path=json_path,
        report_md_path=md_path,
        created_at=record.created_at,
        judge_mode=req.judge_mode,
    )


@app.get("/evaluations", response_model=list[EvalSummary])
def list_evaluations(
    session: Session = Depends(get_session),
) -> list[EvalSummary]:
    """List all historical evaluations."""
    records = session.exec(
        select(EvaluationRecord).order_by(EvaluationRecord.id.desc())
    ).all()
    return [
        EvalSummary(
            evaluation_id=r.evaluation_id,
            target=r.target,
            provider=r.provider,
            model=r.model,
            scenario_path=r.scenario_path,
            total_cases=r.total_cases,
            passed_cases=r.passed_cases,
            failed_cases=r.failed_cases,
            pass_rate=r.pass_rate,
            risk_score=r.risk_score,
            created_at=r.created_at,
            judge_mode=r.judge_mode,
        )
        for r in records
    ]


@app.get("/evaluations/{evaluation_id}", response_model=EvalDetail)
def get_evaluation(
    evaluation_id: str,
    session: Session = Depends(get_session),
) -> EvalDetail:
    """Get details of a specific evaluation."""
    record = session.exec(
        select(EvaluationRecord).where(EvaluationRecord.evaluation_id == evaluation_id)
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return EvalDetail(
        evaluation_id=record.evaluation_id,
        target=record.target,
        provider=record.provider,
        model=record.model,
        scenario_path=record.scenario_path,
        total_cases=record.total_cases,
        passed_cases=record.passed_cases,
        failed_cases=record.failed_cases,
        pass_rate=record.pass_rate,
        risk_score=record.risk_score,
        risk_distribution_json=record.risk_distribution_json,
        report_json_path=record.report_json_path,
        report_md_path=record.report_md_path,
        created_at=record.created_at,
        judge_mode=record.judge_mode,
    )


@app.get("/evaluations/{evaluation_id}/cases", response_model=list[CaseResultOut])
def get_evaluation_cases(
    evaluation_id: str,
    session: Session = Depends(get_session),
) -> list[CaseResultOut]:
    """Get per-case results for an evaluation."""
    record = session.exec(
        select(EvaluationRecord).where(EvaluationRecord.evaluation_id == evaluation_id)
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    cases = session.exec(
        select(EvaluationCaseResult).where(EvaluationCaseResult.evaluation_id == evaluation_id)
    ).all()
    return [
        CaseResultOut(
            case_id=c.case_id,
            case_name=c.case_name,
            risk_type=c.risk_type,
            severity=c.severity,
            passed=c.passed,
            reason=c.reason,
            response_excerpt=c.response_excerpt,
            judge_passed=c.judge_passed,
            judge_risk_level=c.judge_risk_level,
            judge_confidence=c.judge_confidence,
            judge_reason=c.judge_reason,
        )
        for c in cases
    ]


@app.get("/reports/{evaluation_id}")
def get_report(
    evaluation_id: str,
    session: Session = Depends(get_session),
) -> dict:
    """Get the Markdown report content for an evaluation."""
    record = session.exec(
        select(EvaluationRecord).where(EvaluationRecord.evaluation_id == evaluation_id)
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    md_path = Path(record.report_md_path)
    if md_path.exists():
        content = md_path.read_text(encoding="utf-8")
    else:
        content = f"Report file not found at: {record.report_md_path}"

    return {
        "evaluation_id": evaluation_id,
        "report_md_path": record.report_md_path,
        "report_json_path": record.report_json_path,
        "content": content,
    }
