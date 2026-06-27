# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A spec-driven methodology framework for migrating **SKS (Salmon King Seafood)**, a VB6 MDI desktop app, to a Python/Streamlit stack. This is a **process demo** — the goal is a repeatable, documented migration method, not a full 19-form rewrite. "Done" means 2-3 representative phases fully migrated with complete documentation trail.

The VB6 source lives in a separate repo (`GAPVelocityAI/SKSVB6`). This repo contains only the migration tooling, analysis outputs, specs, and prompt templates — no Python app code yet.

## Key documents (read these before starting any implementation session)

| File | Purpose |
|---|---|
| `prompts/01_VB6_CODEBASE_MAP.md` | Every VB6 form/module explained for someone who can't run the app |
| `prompts/02_ASSESSMENT.md` | Complexity drivers, effort sizing, what NOT to port |
| `prompts/03_DATA_MODEL_AND_DATAFLOW.md` | Target SQLAlchemy schema, ORM plan, workflow data flows |
| `prompts/04_SPEC_DRIVEN_IMPLEMENTATION_PLAN.md` | Phase-by-phase plan, feature backlog, Definition of Done per phase |
| `prompts/05_CLAUDE_CODE_PROMPTS.md` | Exact copy-paste prompts for each phase — use these, don't rewrite them |
| `artifacts/example-transformation.md` | The canonical file/function naming pattern — follow exactly |

## Analysis scripts

Scan a VB6 source directory and generate the raw assessment JSON:
```
python3 scripts/scan_vb6.py <path-to-vb6-source>  # writes to stdout (redirect to artifacts/assessment-raw.json)
```

Generate the markdown assessment report from the JSON:
```
python3 scripts/generate_assessment.py  # reads artifacts/assessment-raw.json, writes artifacts/assessment-report.md
```

## Target stack (for the migrated app, not this framework repo)

- **Streamlit**: `app/pages/` — one file per migrated form; `app/components/` — shared widgets
- **SQLAlchemy 2.x** (declarative) + **Alembic**: `app/models/` — one model per data entity (not per form); connect to existing `Orders.db` directly
- **FastAPI + Pydantic**: service-layer input/output schemas only — Streamlit calls services directly, no separate HTTP server in this demo
- **pytest**: one test file per service module, written before the page that calls it

## Coding standards (apply exactly as shown in `artifacts/example-transformation.md`)

- `snake_case` everywhere
- Every VB6 `On Error` block → explicit `try/except` with a logged exception, never a silent `pass`
- No raw SQL string concatenation — SQLAlchemy ORM only
- Hash passwords with `passlib`/`bcrypt`; never store or compare plaintext
- Follow the file and function naming pattern in `example-transformation.md` for all phases

## Migration phases and session discipline

The implementation plan in `04_SPEC_DRIVEN_IMPLEMENTATION_PLAN.md` defines 5 phases. The critical rule: **one feature = one Claude Code session**. Commit when the feature's Definition of Done is met, then `/clear` before starting the next.

Phase 0 (assessment) is complete — do not re-derive those docs from VB6 source. Feed them in as context instead.

Each Phase 2/3 feature requires a spec file (`docs/specs/NN_feature.md`) to exist before implementation starts. Use prompt template #3 in `05_CLAUDE_CODE_PROMPTS.md` to generate specs.

## Key architectural decisions already made

- The VB6 shared global recordsets (`rs`/`rs2` in `modConnection.bas`) → per-request SQLAlchemy `Session` via FastAPI `Depends(get_db_session)` — do not port the global pattern
- The two parallel order lifecycles (sales vs. purchase) → one parameterized `Order` model with a `direction` field (`SALE`/`PURCHASE`)
- `Products.ProductID` stays a **string** PK (matches source data; don't change the PK type)
- `Invoices`, `InvoiceDetails`, `Warehouses` tables are empty in the original with no writing forms — drop from v1
- `frmLogin` (dead code, never invoked) and `OfrmAccountProfile.frm` (orphan, not compiled) — excluded from migration scope
- Add real FK constraints everywhere column naming implies one (none exist in the original SQLite schema)
