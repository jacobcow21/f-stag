# Active Feature Work

Moved from README.md checklist. Update status here; README links here for current state.

---

## In Progress

| Feature | Branch | Status |
|---------|--------|--------|
| xG model v1 (logistic regression baseline) | `feature/xg-model` | branch exists, model is a stub |
| xT / possession value model | `feature/xt-model` | implemented; needs training run to generate artifacts |
| Frontend fixes | `frontendfix` | branch exists, scope unclear |

---

## Backlog

| Feature | Notes |
|---------|-------|
| StatsBomb ingestion pipeline | `ml/pipeline/ingest.py` exists; `load_matches.py` done; shot features extracted |
| xG model v2 (XGBoost + spatial features) | Depends on v1 |
| xT / possession value model | moved to In Progress (`feature/xt-model`) |
| FastAPI endpoints for match/player data | `matches` route done; `players` stub |
| MongoDB schema and ingestion | Schema designed in `docs/architecture.md`; not yet implemented |
| Angular dashboard — matches view | Component scaffolded; no data binding |
| Angular dashboard — player/tactical breakdown | Component scaffolded; no data binding |
| Pitch visualizations | Not started |
| Deployment (Railway / Render + Vercel) | Not started |
| Optional: LLM match summaries | Not started |

---

## Completed

| Feature | Merged | PR / commit |
|---------|--------|-------------|
| Project scaffolding | — | `0f6b3f3` |
| StatsBomb ingestion pipeline + shot features | — | `b263bb0` |
| Match list ingestion (`load_matches.py`) | — | `c12ce1e` |
