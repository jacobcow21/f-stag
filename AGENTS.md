# AGENTS.md

This file is the system of record for all agents working in this repository.
Read it at the start of every session. Host-specific files (CLAUDE.md) point here.

---

## Rules

- Never commit to `main` directly. Work on a feature branch.
- Stage files by explicit path; never `git add .` or `git add -A`.
- Do not read or write `.env` or any `*.env` file. Use `.env.example` for reference.
- Run `scripts/docs-check` before every push. Fix failures before continuing.
- When the same mistake happens twice, turn it into a check (an AGENTS.md line, a structural test, or a docs-check rule) instead of something a reviewer must remember.
- Before starting an issue, check for a `claimed` label. If free, add it and comment the branch name. Remove the claim with a reason if work stops.
- Stop and ask a person before: moving or deleting tracked documents, changing branch protection, touching credentials or secret stores, adding paid CI time, or when two docs contradict each other and the code doesn't settle which is right.

---

## Commands

### Backend (Python / FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # fill in MONGODB_URI
uvicorn app.main:app --reload
```

Smoke-test the running API:
```bash
curl http://localhost:8000/health
```

Run Python tests:
```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Run StatsBomb ingestion:
```bash
cd backend
python -m ml.pipeline.ingest           # La Liga 15/16 (default)
python -m ml.pipeline.load_matches     # load match metadata
```

### Frontend (Angular)

```bash
cd frontend
npm install
ng serve          # dev server at http://localhost:4200
ng build          # production build
ng test           # unit tests
```

### Docs check

```bash
python scripts/docs-check
```

---

## Where Everything Lives

| Path | Kind | What it decides |
|------|------|----------------|
| `AGENTS.md` | rules | non-preference rules, commands, doc map |
| `ARCHITECTURE.md` | architecture | layer boundaries, module ownership, boundary rules |
| `CLAUDE.md` | entry | points here |
| `README.md` | overview | motivation, stack, getting-started |
| `docs/index.md` | index | every tracked doc, kind, reviewed date |
| `docs/architecture.md` | architecture | data-flow pipeline, MongoDB collections |
| `docs/plans/tech-debt.md` | plan | known gaps and what closes each |
| `docs/plans/quality.md` | plan | per-area quality grades with evidence |
| `docs/plans/active/features.md` | plan | active feature work and status |
| `docs/audits/agent-readiness.md` | audit | 2026-11-05 agent-readiness audit |
| `.claude/settings.local.json` | config | Claude Code permissions |
| `.claude/agents/reviewer.md` | agent | branch reviewer prompt |
| `.claude/agents/doc-gardener.md` | agent | doc drift checker prompt |
| `scripts/docs-check` | script | mechanical doc-health checks |
| `backend/requirements.txt` | deps | Python runtime dependencies |
| `backend/requirements-dev.txt` | deps | Python dev/test dependencies (pytest) |
| `backend/.env.example` | config | required environment variables |
| `backend/tests/test_architecture.py` | test | structural import boundary tests |
