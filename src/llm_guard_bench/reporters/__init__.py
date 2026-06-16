"""Report generators for evaluation results."""

from __future__ import annotations

from llm_guard_bench.reporters.base import BaseReporter
from llm_guard_bench.reporters.json_reporter import JsonReporter
from llm_guard_bench.reporters.markdown_reporter import MarkdownReporter

REPORTER_REGISTRY: dict[str, type[BaseReporter]] = {
    "json": JsonReporter,
    "markdown": MarkdownReporter,
}
