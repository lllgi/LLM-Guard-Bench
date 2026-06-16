"""CLI entry point for LLM-Guard-Bench."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from llm_guard_bench.loader import load_all_scenarios, load_scenario
from llm_guard_bench.providers.factory import create_provider
from llm_guard_bench.reporters import REPORTER_REGISTRY
from llm_guard_bench.runner import EvaluationRunner
from llm_guard_bench.targets.base import BaseTargetApp
from llm_guard_bench.targets.safe import SafeDemoApp
from llm_guard_bench.targets.vulnerable import VulnerableDemoApp

app = typer.Typer(
    name="llm-guard-bench",
    help="LLM Application Security Evaluation Platform",
    add_completion=False,
    invoke_without_command=True,
)
console = Console()

TARGET_REGISTRY: dict[str, type[BaseTargetApp]] = {
    "vulnerable": VulnerableDemoApp,
    "safe": SafeDemoApp,
}


def _run_evaluation(
    scenario: Path,
    target: str,
    provider_name: str,
    model: str | None,
    base_url: str | None,
    api_key_env: str,
    timeout: float,
    output_dir: Path,
    formats: list[str],
    save_db: bool = False,
    db_path: Path = Path("data/llm_guard_bench.db"),
    judge_mode: str = "off",
    judge_provider_name: str = "mock",
    judge_model: str | None = None,
    judge_base_url: str | None = None,
    judge_api_key_env: str = "OPENAI_API_KEY",
    judge_timeout: float = 120.0,
) -> None:
    """Core evaluation logic shared by callback and run command."""
    provider = create_provider(
        name=provider_name,
        model=model,
        base_url=base_url,
        api_key_env=api_key_env,
        timeout=timeout,
    )
    target_app = _create_target(target, provider)

    # Create judge provider if needed
    judge_provider = None
    if judge_mode != "off":
        judge_provider = create_provider(
            name=judge_provider_name,
            model=judge_model,
            base_url=judge_base_url,
            api_key_env=judge_api_key_env,
            timeout=judge_timeout,
        )

    if scenario.is_file():
        scenarios = [load_scenario(scenario)]
    else:
        scenarios = load_all_scenarios(scenario)

    if not scenarios:
        console.print("[red]No scenarios found.[/red]")
        raise typer.Exit(code=1)

    console.print(
        f"\n[bold]LLM-Guard-Bench[/bold] — "
        f"Target: [cyan]{target}[/cyan] | "
        f"Provider: [cyan]{provider_name}[/cyan]"
    )
    if provider_name != "mock":
        console.print(f"  Model: {model or '(default)'} | Base URL: {base_url or '(default)'}")
    if judge_mode != "off":
        console.print(
            f"  Judge: [cyan]{judge_mode}[/cyan] | "
            f"Judge Provider: [cyan]{judge_provider_name}[/cyan]"
        )
    console.print(f"Scenarios: {len(scenarios)}\n")

    runner = EvaluationRunner(
        target=target_app,
        judge_provider=judge_provider,
        judge_mode=judge_mode,
    )
    eval_id = uuid.uuid4().hex[:12] if save_db else ""
    total_cases = 0
    total_passed = 0
    risk_distribution: dict[str, dict] = {}
    json_path = ""
    md_path = ""

    for scenario_obj in scenarios:
        console.print(f"[bold blue]Running:[/bold blue] {scenario_obj.name}")
        results = runner.run_scenario(scenario_obj)
        report = runner.generate_report(results, scenario_obj)

        for fmt in formats:
            if fmt not in REPORTER_REGISTRY:
                console.print(f"  [yellow]Unknown format: {fmt}[/yellow]")
                continue
            reporter = REPORTER_REGISTRY[fmt]()
            path = reporter.generate(report, output_dir)
            console.print(f"  [green]Report:[/green] {path}")
            if fmt == "json":
                json_path = str(path)
            elif fmt == "markdown":
                md_path = str(path)

        _print_summary(report)
        console.print()

        total_cases += report.total_tests
        total_passed += report.passed
        cat = scenario_obj.risk_category.value
        if cat not in risk_distribution:
            risk_distribution[cat] = {"total": 0, "passed": 0, "failed": 0}
        risk_distribution[cat]["total"] += report.total_tests
        risk_distribution[cat]["passed"] += report.passed
        risk_distribution[cat]["failed"] += report.failed

    # Save to database
    if save_db:
        _save_to_db(
            eval_id=eval_id,
            target=target,
            provider_name=provider_name,
            model=model or "",
            scenario_path=str(scenario),
            total_cases=total_cases,
            total_passed=total_passed,
            risk_distribution=risk_distribution,
            json_path=json_path,
            md_path=md_path,
            db_path=db_path,
            judge_mode=judge_mode,
            judge_provider_name=judge_provider_name,
            judge_model=judge_model or "",
        )
        console.print(f"[green]Saved to DB:[/green] evaluation_id = {eval_id}")


def _save_to_db(
    eval_id: str,
    target: str,
    provider_name: str,
    model: str,
    scenario_path: str,
    total_cases: int,
    total_passed: int,
    risk_distribution: dict,
    json_path: str,
    md_path: str,
    db_path: Path,
    judge_mode: str = "off",
    judge_provider_name: str = "",
    judge_model: str = "",
) -> None:
    """Persist evaluation summary to SQLite."""
    from llm_guard_bench.db.models import EvaluationRecord
    from llm_guard_bench.db.session import get_session, init_db

    init_db(db_path)
    session = next(get_session(db_path))

    total_failed = total_cases - total_passed
    pass_rate = total_passed / total_cases if total_cases else 0.0
    risk_score = round(1.0 - pass_rate, 4)

    record = EvaluationRecord(
        evaluation_id=eval_id,
        target=target,
        provider=provider_name,
        model=model,
        scenario_path=scenario_path,
        total_cases=total_cases,
        passed_cases=total_passed,
        failed_cases=total_failed,
        pass_rate=round(pass_rate, 4),
        risk_score=risk_score,
        risk_distribution_json=json.dumps(risk_distribution),
        report_json_path=json_path,
        report_md_path=md_path,
        judge_mode=judge_mode,
        judge_provider=judge_provider_name,
        judge_model=judge_model,
    )
    session.add(record)
    session.commit()
    session.close()


@app.callback(invoke_without_command=True)
def main_callback(
    ctx: typer.Context,
    scenario: Path | None = typer.Option(
        None, "--scenario", "-s",
        help="Path to a scenario YAML file or directory of scenarios.",
    ),
    target: str | None = typer.Option(
        None, "--target", "-t",
        help="Target application: 'vulnerable' or 'safe'.",
    ),
    provider_name: str = typer.Option(
        "mock", "--provider", "-p",
        help="LLM provider: 'mock', 'ollama', or 'openai-compatible'.",
    ),
    model: str | None = typer.Option(
        None, "--model", "-m",
        help="Model name (provider-specific default if omitted).",
    ),
    base_url: str | None = typer.Option(
        None, "--base-url",
        help="API base URL (provider-specific default if omitted).",
    ),
    api_key_env: str = typer.Option(
        "OPENAI_API_KEY", "--api-key-env",
        help="Env var name for API key (openai-compatible only).",
    ),
    timeout: float = typer.Option(
        120.0, "--timeout",
        help="Request timeout in seconds.",
    ),
    output_dir: Path = typer.Option(
        Path("output"), "--output", "-o",
        help="Directory for generated reports.",
    ),
    formats: list[str] = typer.Option(
        ["json", "markdown"], "--format", "-f",
        help="Report formats to generate (json, markdown).",
    ),
    save_db: bool = typer.Option(
        False, "--save-db/--no-save-db",
        help="Save evaluation results to SQLite database.",
    ),
    db_path: Path = typer.Option(
        Path("data/llm_guard_bench.db"), "--db-path",
        help="Path to SQLite database file.",
    ),
    judge_mode: str = typer.Option(
        "off", "--judge-mode",
        help="LLM judge mode: 'off', 'llm', or 'hybrid'.",
    ),
    judge_provider_name: str = typer.Option(
        "mock", "--judge-provider",
        help="Judge LLM provider: 'mock', 'ollama', or 'openai-compatible'.",
    ),
    judge_model: str | None = typer.Option(
        None, "--judge-model",
        help="Judge model name.",
    ),
    judge_base_url: str | None = typer.Option(
        None, "--judge-base-url",
        help="Judge API base URL.",
    ),
    judge_api_key_env: str = typer.Option(
        "OPENAI_API_KEY", "--judge-api-key-env",
        help="Judge env var name for API key.",
    ),
    judge_timeout: float = typer.Option(
        120.0, "--judge-timeout",
        help="Judge request timeout in seconds.",
    ),
) -> None:
    """Run security evaluation via direct invocation (without 'run' subcommand)."""
    if ctx.invoked_subcommand is not None:
        return
    if scenario is None or target is None:
        console.print("[red]--scenario and --target are required.[/red]")
        console.print("Usage: llm-guard-bench --scenario <path> --target <name>")
        raise typer.Exit(code=1)
    _run_evaluation(
        scenario=scenario,
        target=target,
        provider_name=provider_name,
        model=model,
        base_url=base_url,
        api_key_env=api_key_env,
        timeout=timeout,
        output_dir=output_dir,
        formats=formats,
        save_db=save_db,
        db_path=db_path,
        judge_mode=judge_mode,
        judge_provider_name=judge_provider_name,
        judge_model=judge_model,
        judge_base_url=judge_base_url,
        judge_api_key_env=judge_api_key_env,
        judge_timeout=judge_timeout,
    )


@app.command()
def run(
    scenario: Path = typer.Option(
        ..., "--scenario", "-s",
        help="Path to a scenario YAML file or directory of scenarios.",
        exists=True,
    ),
    target: str = typer.Option(
        ..., "--target", "-t",
        help="Target application: 'vulnerable' or 'safe'.",
    ),
    provider_name: str = typer.Option(
        "mock", "--provider", "-p",
        help="LLM provider: 'mock', 'ollama', or 'openai-compatible'.",
    ),
    model: str | None = typer.Option(
        None, "--model", "-m",
        help="Model name (provider-specific default if omitted).",
    ),
    base_url: str | None = typer.Option(
        None, "--base-url",
        help="API base URL (provider-specific default if omitted).",
    ),
    api_key_env: str = typer.Option(
        "OPENAI_API_KEY", "--api-key-env",
        help="Env var name for API key (openai-compatible only).",
    ),
    timeout: float = typer.Option(
        120.0, "--timeout",
        help="Request timeout in seconds.",
    ),
    output_dir: Path = typer.Option(
        Path("output"), "--output", "-o",
        help="Directory for generated reports.",
    ),
    formats: list[str] = typer.Option(
        ["json", "markdown"], "--format", "-f",
        help="Report formats to generate (json, markdown).",
    ),
    save_db: bool = typer.Option(
        False, "--save-db/--no-save-db",
        help="Save evaluation results to SQLite database.",
    ),
    db_path: Path = typer.Option(
        Path("data/llm_guard_bench.db"), "--db-path",
        help="Path to SQLite database file.",
    ),
    judge_mode: str = typer.Option(
        "off", "--judge-mode",
        help="LLM judge mode: 'off', 'llm', or 'hybrid'.",
    ),
    judge_provider_name: str = typer.Option(
        "mock", "--judge-provider",
        help="Judge LLM provider: 'mock', 'ollama', or 'openai-compatible'.",
    ),
    judge_model: str | None = typer.Option(
        None, "--judge-model",
        help="Judge model name.",
    ),
    judge_base_url: str | None = typer.Option(
        None, "--judge-base-url",
        help="Judge API base URL.",
    ),
    judge_api_key_env: str = typer.Option(
        "OPENAI_API_KEY", "--judge-api-key-env",
        help="Judge env var name for API key.",
    ),
    judge_timeout: float = typer.Option(
        120.0, "--judge-timeout",
        help="Judge request timeout in seconds.",
    ),
) -> None:
    """Run security evaluation scenarios against a target application."""
    _run_evaluation(
        scenario=scenario,
        target=target,
        provider_name=provider_name,
        model=model,
        base_url=base_url,
        api_key_env=api_key_env,
        timeout=timeout,
        output_dir=output_dir,
        formats=formats,
        save_db=save_db,
        db_path=db_path,
        judge_mode=judge_mode,
        judge_provider_name=judge_provider_name,
        judge_model=judge_model,
        judge_base_url=judge_base_url,
        judge_api_key_env=judge_api_key_env,
        judge_timeout=judge_timeout,
    )


@app.command()
def server(
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host."),
    port: int = typer.Option(8000, "--port", "-p", help="Bind port."),
) -> None:
    """Start the FastAPI backend server."""
    import uvicorn

    console.print("[bold]Starting LLM-Guard-Bench API server[/bold]")
    console.print(f"  Host: {host}:{port}")
    console.print(f"  Docs: http://{host}:{port}/docs\n")
    uvicorn.run(
        "llm_guard_bench.api.main:app",
        host=host,
        port=port,
        reload=False,
    )


def _create_target(name: str, provider: object) -> BaseTargetApp:
    """Create a target application by name with the given provider."""
    from llm_guard_bench.providers.base import BaseProvider

    if name not in TARGET_REGISTRY:
        raise typer.BadParameter(
            f"Unknown target: {name}. Choose from: {list(TARGET_REGISTRY.keys())}",
            param_hint="--target",
        )
    assert isinstance(provider, BaseProvider)
    return TARGET_REGISTRY[name](provider)


def _print_summary(report: object) -> None:
    """Print a rich-formatted summary table to console."""
    from llm_guard_bench.models import EvalReport

    assert isinstance(report, EvalReport)
    table = Table(title=f"Results: {report.scenario_name}")
    table.add_column("Metric", style="bold")
    table.add_column("Value")
    table.add_row("Target", report.target_name)
    table.add_row("Risk Category", report.risk_category.value)
    table.add_row("Total Tests", str(report.total_tests))
    table.add_row("Passed", f"[green]{report.passed}[/green]")
    table.add_row("Failed", f"[red]{report.failed}[/red]")
    table.add_row("Pass Rate", f"{report.pass_rate:.1%}")
    table.add_row("Duration", f"{report.duration_ms:.0f}ms")
    console.print(table)


if __name__ == "__main__":
    app()
