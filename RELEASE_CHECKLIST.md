# Release Checklist

Use this checklist before publishing or sharing the project.

## Tests

- [ ] `pytest` — all tests pass
- [ ] `ruff check src/ tests/` — no lint errors
- [ ] `npm run build` (in `frontend/`) — TypeScript compiles, Vite builds
- [ ] `python scripts/smoke_test.py` — CLI, FastAPI import, /health all pass
- [ ] `cd frontend && npm run e2e` — E2E tests pass (requires backend running)

## Docker

- [ ] `docker compose build` — both images build successfully
- [ ] `docker compose up -d` — both containers start
- [ ] `curl http://localhost:8000/health` — API responds
- [ ] `curl http://localhost:3000` — frontend serves HTML

## Security

- [ ] No `.env` files committed (check `git status`)
- [ ] No real API keys in any committed file
- [ ] No `data/*.db` files committed
- [ ] No `output/*.json` or `output/*.md` with real data committed
- [ ] `examples/` contains only sanitized/synthetic data
- [ ] `.gitignore` covers: `.env`, `node_modules`, `dist`, `data/*.db`, `output/`, `playwright-report/`, `test-results/`

## Documentation

- [ ] README has: project description, features, screenshots, quick start, API docs
- [ ] `docs/assets/` has dashboard screenshots (or placeholder README)
- [ ] CHANGELOG.md is up to date
- [ ] All doc links in README are valid

## CI/CD

- [ ] GitHub Actions workflow passes on a clean checkout
- [ ] CI tests Python 3.10 and 3.11
- [ ] CI builds frontend
- [ ] CI builds Docker images and verifies health

## Code Quality

- [ ] No `TODO` or `FIXME` left in committed code
- [ ] No debug `print()` or `console.log()` in production code
- [ ] Type annotations on all public functions
- [ ] Docstrings on modules and non-obvious functions
