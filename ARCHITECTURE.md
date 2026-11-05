# Architecture

This file is the boundary map. Each section states what a module owns and what it must not do.
Boundaries are enforced by `backend/tests/test_architecture.py`.

For the full data-flow diagram and MongoDB collection design, see `docs/architecture.md`.

---

## Layers

```
StatsBomb Open Data
      ↓
backend/ml/pipeline/   — ingestion, feature extraction
      ↓
backend/ml/models/     — model training, prediction
      ↓
backend/app/           — FastAPI: routes, schemas, DB access
      ↓
frontend/              — Angular: dashboards, visualizations
```

## Boundary rules

| Layer | Owns | Must not |
|-------|------|----------|
| `backend/ml/pipeline/` | raw data fetch, feature extraction, parquet write | import from `app/` |
| `backend/ml/models/` | model training, artifact save/load, prediction | import from `app/` |
| `backend/app/` | HTTP routing, request/response schemas, DB queries | import from `ml/` directly (load artifacts instead) |
| `frontend/` | UI components, Angular services, HTTP client calls | import from `backend/` |

## Who answers which question

- "How does the xG model work?" → `docs/xg_methodology.md`
- "What MongoDB collections exist?" → `docs/architecture.md`
- "What routes does the API expose?" → `backend/app/routes/`
- "What features does the ingestion pipeline extract?" → `backend/ml/pipeline/ingest.py`
- "What are the planned features?" → `docs/plans/active/features.md`
