"""Capture dashboard screenshots using Playwright.

Requires:
- Playwright installed: cd frontend && npx playwright install chromium
- Backend Python dependencies installed

Usage:
    python scripts/capture_screenshots.py
    cd frontend && npx playwright test e2e/screenshots.spec.ts
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    frontend_dir = Path(__file__).parent.parent / "frontend"

    result = subprocess.run(
        ["npx", "playwright", "test", "e2e/screenshots.spec.ts", "--reporter=line"],
        cwd=str(frontend_dir),
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    if result.returncode != 0:
        sys.exit(result.returncode)

    assets_dir = Path(__file__).parent.parent / "docs" / "assets"
    screenshots = ["dashboard.png", "run-evaluation.png", "evaluation-detail.png"]
    for name in screenshots:
        path = assets_dir / name
        if path.exists():
            print(f"  {path}")
        else:
            print(f"  MISSING: {path}")


if __name__ == "__main__":
    main()
