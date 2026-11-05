# Tech-Debt Ledger

Each row is an open gap. Close it by doing the work, then move the row to the closed section.

---

## Open

| Gap | Closes when |
|-----|-------------|
| No CI pipeline | .github/workflows/ci.yml added, docs-check runs on every PR |
| OS-assigned ports for parallel worktrees | Backend `uvicorn` uses `--port 0` or env var; Angular uses `--port 0`; documented in AGENTS.md |
| Golden principles not defined or checked | `docs/plans/quality.md` has explicit measurable principles; at least one is machine-checked |
| Gardening cadence not set | Owner and interval documented in AGENTS.md; at least one gardening pass done |
| `docs/xg_methodology.md` referenced but missing | File created with model methodology |
| `docs/xt_methodology.md` referenced but missing | File created with model methodology |
| `players` route is a stub | Real MongoDB query implemented; integration test covers it |
| `ml/models/xg_model.py` and `xt_model.py` are stubs | Models trained, artifacts committed under `backend/ml/artifacts/` (or LFS) |
| No MongoDB schema validation | Pydantic schemas cover all collections; schema tests added |
| No smoke-test script for backend | `scripts/smoke-test-backend` exists and exits non-zero on unhealthy API |
| No Python dev dependencies file | `backend/requirements-dev.txt` exists with pytest, ruff, mypy |
| `backend/app/schemas/` is empty | Pydantic response schemas defined for all routes |

---

## Closed

| Gap | Closed | How |
|-----|--------|-----|
| No AGENTS.md | 2026-11-05 | Added `AGENTS.md` on branch `harness/agent-readiness` |
| No CLAUDE.md | 2026-11-05 | Added `CLAUDE.md` on branch `harness/agent-readiness` |
| No docs/index.md | 2026-11-05 | Added `docs/index.md` on branch `harness/agent-readiness` |
| No docs-check script | 2026-11-05 | Added `scripts/docs-check` on branch `harness/agent-readiness` |
| No commit-msg hook | 2026-11-05 | Added `.git/hooks/commit-msg` on branch `harness/agent-readiness` |
| No structural tests | 2026-11-05 | Added `backend/tests/test_architecture.py` on branch `harness/agent-readiness` |
| Agent bounds too loose | 2026-11-05 | Updated `.claude/settings.local.json` on branch `harness/agent-readiness` |
