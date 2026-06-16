# Dashboard Screenshots

Place the following screenshots in this directory:

| File | Description |
|------|-------------|
| `dashboard.png` | Dashboard overview with stats, risk chart, recent evaluations |
| `run-evaluation.png` | Run Evaluation form page |
| `evaluation-detail.png` | Evaluation detail with case results and risk distribution |

## How to Capture

### Option 1: Manual

1. Start the backend: `make server`
2. Start the frontend: `make frontend-dev`
3. Run a mock evaluation first: `make demo`
4. Open http://localhost:5173 and take screenshots

### Option 2: Playwright (automated)

```bash
cd frontend
npm run e2e -- --update-snapshots
```

Or use the capture script:

```bash
python scripts/capture_screenshots.py
```
