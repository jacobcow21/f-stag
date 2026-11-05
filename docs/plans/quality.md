# Quality Grades

Per-area grades as of 2026-11-05. Evidence-based — claims cite actual files or test results.

---

## Backend (FastAPI + Python)

**Grade: D**

| Check | Status | Evidence |
|-------|--------|---------|
| Routes exist | partial | `health`, `matches`, `players` routes present; `players` is a stub |
| Input validation | partial | FastAPI query params validated; no Pydantic response schemas in `app/schemas/` |
| Error handling | partial | 404s raised in `matches.py`; no global error handler |
| Tests | none | `backend/tests/` directory exists but only `test_architecture.py` (structural); no route tests |
| DB connection safety | ok | `connect_db()` pings Atlas on startup; `close_db()` in lifespan |

**Closes when:** route integration tests cover happy path and 404 for all non-stub routes; `app/schemas/` has response models.

---

## ML Pipeline

**Grade: D**

| Check | Status | Evidence |
|-------|--------|---------|
| Ingestion pipeline | ok | `ml/pipeline/ingest.py` extracts shot features from StatsBomb; produces parquet files |
| xG model | stub | `ml/models/xg_model.py` exists, docstring describes plan, no implementation |
| xT model | stub | `ml/models/xt_model.py` exists, docstring describes plan, no implementation |
| Model artifacts | none | `backend/ml/artifacts/` not yet created |
| Methodology docs | missing | `docs/xg_methodology.md` and `docs/xt_methodology.md` referenced in `docs/architecture.md` but don't exist |

**Closes when:** v1 xG model (logistic regression) trains, produces predictions, artifacts committed; methodology doc written.

---

## Frontend (Angular 21)

**Grade: D**

| Check | Status | Evidence |
|-------|--------|---------|
| Routing | ok | `app.routes.ts` exists; home, matches, player-breakdown pages scaffolded |
| API integration | none | `Matches` component is an empty class; no HTTP client calls |
| Tests | stub | Angular scaffold spec files present; all test stubs with no assertions |
| Build | unknown | `ng build` not verified on this audit pass |

**Closes when:** `matches` page fetches from `/matches` API and renders a list; at least one route test has a real assertion.

---

## Docs

**Grade: C**

| Check | Status | Evidence |
|-------|--------|---------|
| Entry point exists | ok | `AGENTS.md`, `CLAUDE.md` added this pass |
| Architecture described | ok | `docs/architecture.md` has data-flow pipeline |
| Plans tracked | ok | `docs/plans/` tree added this pass |
| Methodology docs | missing | `xg_methodology.md`, `xt_methodology.md` absent |
| Docs mechanically checked | ok | `scripts/docs-check` added this pass |
| Index complete | ok | `docs/index.md` added this pass |

**Closes when:** methodology docs written; all rows in `docs/index.md` upgraded from `edited` to `read` after a gardening pass.

---

## Workflow

**Grade: D**

| Check | Status | Evidence |
|-------|--------|---------|
| Commit conventions | partial | `commit-msg` hook added this pass; prior commits inconsistent |
| CI | none | No .github/workflows/ directory |
| PR template | none | No .github/pull_request_template.md |
| Claim protocol | none | No label/branch convention documented beyond AGENTS.md prose |

**Closes when:** CI added; at least 10 commits pass the hook.
