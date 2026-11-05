# Agent-Readiness Audit

**Repository:** soccer-tactical-analytics  
**Date:** 2026-11-05  
**Stack:** Python 3 / FastAPI · Angular 21 / TypeScript · MongoDB Atlas · StatsBomb open data  
**Agent host:** Claude Code (`.claude/settings.local.json`)  
**Branches:** `main`, `feature/xg-model`, `frontendfix` (current)  
**Remote:** `https://github.com/jacobcow21/f-stag.git`

---

## Principle-by-Principle Findings

### 1. Entry point is a map

**Exists:** `README.md` (root) covers motivation, stack table, planned features, getting-started commands, and a status checklist.  
**Gap:** No `AGENTS.md`. No `CLAUDE.md` or `.cursorrules`. `.claude/settings.local.json` exists but is a permissions file, not a rules map. Agents have no single file to read for non-preference rules, commands, and document locations.  
**Verdict: gap**

---

### 2. Repository is the system of record

**Exists:** `.claude/settings.local.json` is committed — Claude agent permissions are tracked. `README.md` and `docs/architecture.md` are committed.  
**Gap:** No hooks are tracked (`.git/hooks/` has only sample files). No agent prompts are tracked. No contradictions between docs found (codebase is small), but the gap is structural — the system has no place for agent-facing rules, so they currently live nowhere.  
**Verdict: partial**

---

### 3. Knowledge is layered

**Exists:** `README.md` acts as entry point. `docs/architecture.md` describes the data-flow pipeline and planned MongoDB collections.  
**Gap:** No `docs/index.md`. No `ARCHITECTURE.md` at root (only `docs/architecture.md`). No split by kind (`design/`, `security/`, `operations/`, `research/`). Only two documents total. `docs/architecture.md` names two methodology docs (`docs/xg_methodology.md`, `docs/xt_methodology.md`) that do not yet exist — dead links in prose.  
**Verdict: partial**

---

### 4. Plans are first-class

**Exists:** `README.md` contains a markdown checklist of planned features.  
**Gap:** Plans are mixed into the entry-point README, not a separate `docs/plans/` tree. No `docs/plans/active/` or `docs/plans/completed/`. No tech-debt ledger. No quality-grade document with per-area evidence.  
**Verdict: gap**

---

### 5. Docs checked mechanically

**Exists:** nothing.  
**Gap:** No `scripts/docs-check`. No CI at all (no `.github/workflows/` or other pipeline). No broken-link checker. The two prose references to `docs/xg_methodology.md` and `docs/xt_methodology.md` in `docs/architecture.md` point to files that do not exist — a check would catch these.  
**Verdict: gap**

---

### 6. Docs gardened on cadence

**Exists:** nothing.  
**Gap:** No `doc-gardener` agent prompt. No review dates on any document. No cadence or owner assigned.  
**Verdict: gap**

---

### 7. Running application is legible

**Exists:** `README.md` documents `uvicorn app.main:app --reload` and `ng serve`. `.env.example` committed with all required vars.  
**Gap:** No `scripts/` directory. No smoke-test script that hits the API and exits non-zero on failure. Backend requires a live MongoDB Atlas connection — no local-only mode or mock. No headless-driver script for the frontend.  
**Verdict: partial**

---

### 8. Each worktree runs on its own

**Exists:** `.env` is gitignored — each worktree can have its own secrets.  
**Gap:** Backend hardcodes `API_PORT=8000`; `uvicorn` will bind that port. Angular uses port 4200. Two agents working in parallel would collide on both. Backend also uses a shared MongoDB Atlas cluster, though that is an external service so collision is functional rather than port-level.  
**Verdict: partial**

---

### 9. Architecture enforced

**Exists:** `docs/architecture.md` names the layers clearly: StatsBomb → pipeline → MongoDB → FastAPI → Angular.  
**Gap:** No structural tests of any kind. No import-guard tests (e.g. `frontend/` must not import from `backend/`; `app/` routes must not import from `ml/` directly). No file-length ratchet.  
**Verdict: gap**

---

### 10. Golden principles written and checked

**Exists:** `README.md` implies quality intent ("real data, not toy datasets; explainable analytics a coach can act on").  
**Gap:** These are prose motivation, not versioned principles with machine-checkable rules. Nothing is checked.  
**Verdict: gap**

---

### 11. Workflow is explicit

**Exists:** nothing formal.  
**Gap:** Commit messages in git log use three different formats: `new feat:`, `feat:`, `chore:` — no convention enforced. No commit-msg hook. No `pre-push` hook. No PR template. No claim protocol (labels, branch comments). No reviewer agent prompt. No rule for when an agent must stop and ask a person.  
**Verdict: gap**

---

### 12. Agents are bounded

**Exists:** `.claude/settings.local.json` is committed (good). `.env` and `.env*` patterns are in `.gitignore`.  
**Gap:** The one permission in `.claude/settings.local.json` is `Bash(git add *)` — a sweep-everything staging command, the exact pattern the skill flags as a risk. No deny rules for reads of `.env*` or key files. No explicit deny for broad credential reads.  
**Verdict: partial**

---

## Summary Table

| # | Principle | Verdict | Decision needed? |
|---|-----------|---------|-----------------|
| 1 | Entry point is a map (AGENTS.md) | **gap** | no decision needed |
| 2 | Repo is system of record | **partial** | no decision needed |
| 3 | Knowledge is layered | **partial** | no decision needed |
| 4 | Plans are first-class | **gap** | no decision needed |
| 5 | Docs checked mechanically | **gap** | **needs your decision** — adds CI; adds `scripts/docs-check` |
| 6 | Docs gardened on cadence | **gap** | **needs your decision** — who/what runs gardening and how often |
| 7 | Running app is legible | **partial** | no decision needed |
| 8 | Each worktree runs on its own | **partial** | **needs your decision** — OS-assigned ports change local dev workflow |
| 9 | Architecture enforced | **gap** | no decision needed |
| 10 | Golden principles written and checked | **gap** | **needs your decision** — what are the actual principles? |
| 11 | Workflow explicit | **gap** | no decision needed (Conventional Commits is the default) |
| 12 | Agents bounded | **partial** | no decision needed |

---

## Proposed Order of Work

Cheapest and highest-leverage first. Items marked **[decision]** are blocked until you answer.

| Priority | Item | Cost | Leverage |
|----------|------|------|---------|
| 1 | Add `AGENTS.md` — map of rules, commands, doc locations | minutes | every agent reads it every session |
| 2 | Add `CLAUDE.md` pointing to `AGENTS.md` | minutes | Claude Code finds it automatically |
| 3 | Add `docs/index.md` — one row per tracked doc | minutes | makes the layer visible |
| 4 | Add `docs/plans/tech-debt.md` — capture this audit's gaps | minutes | prevents gaps from disappearing |
| 5 | Add `docs/plans/quality.md` — per-area grades with evidence | minutes | grounds quality claims |
| 6 | Move README checklist to `docs/plans/active/` | minutes | separates map from plan |
| 7 | Write `scripts/docs-check` (Python, no deps) | ~1 hour | catches broken prose links mechanically |
| 8 | Add commit-msg hook (Conventional Commits pattern) | minutes | enforces commit style going forward |
| 9 | Add `pre-push` hook running docs-check on pushed commits | minutes | cheap gate before remote |
| 10 | Write `.claude/agents/reviewer.md` prompt | 30 min | reusable branch reviewer |
| 11 | Write `.claude/agents/doc-gardener.md` prompt | 30 min | reusable drift checker |
| 12 | Add structural import tests (pytest, no network) | 1 hour | enforces layer boundaries |
| 13 | Fix `.claude/settings.local.json` — remove `git add *`, add env-file deny rules | minutes | tightens agent bounds |
| 14 | **[decision]** Add CI (GitHub Actions) running docs-check on PRs | adds CI minutes | automatic gate |
| 15 | **[decision]** OS-assigned ports for local dev | changes `uvicorn` invocation | parallel worktrees |
| 16 | **[decision]** Define and check golden principles | depends on what you decide | living quality standard |
| 17 | **[decision]** Gardening cadence — person or agent, weekly/monthly | operational | keeps docs honest |
