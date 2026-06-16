"""JSON report generator."""

from __future__ import annotations

import re
from pathlib import Path

from llm_guard_bench.models import EvalReport
from llm_guard_bench.reporters.base import BaseReporter


class JsonReporter(BaseReporter):
    """Generates JSON evaluation reports."""

    @property
    def format_name(self) -> str:
        return "json"

    def generate(self, report: EvalReport, output_dir: Path) -> Path:
        """Write the report as a formatted JSON file.

        Filename: report_{sanitized_scenario}_{target}.json
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^\w\-]", "_", report.scenario_name.lower())
        filename = f"report_{safe_name}_{report.target_name}.json"
        filepath = output_dir / filename

        filepath.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return filepath
