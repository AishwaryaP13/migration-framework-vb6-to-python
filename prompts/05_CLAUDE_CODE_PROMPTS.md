# SKS — Claude Code Prompt Library

Terse by design — every extra sentence here is a sentence re-sent on every Claude Code turn,
doubly so on a weaker/local model that needs more retries. Paste these as-is, fill the `<...>`
slots, and run **one feature per session**. Start a fresh session (or `/clear`) between rows of
the Phase 2/3 tables in `04_SPEC_DRIVEN_IMPLEMENTATION_PLAN.md`.

## 0. Project CLAUDE.md (write this once, in repo root, before any session)

```markdown
# SKS Python Migration

Reference docs (read before coding, don't ask me to re-explain):
- docs/01_VB6_CODEBASE_MAP.md
- docs/02_ASSESSMENT.md
- docs/03_DATA_MODEL_AND_DATAFLOW.md
- docs/04_SPEC_DRIVEN_IMPLEMENTATION_PLAN.md
- docs/specs/<current-feature>.md

Rules:
- Implement ONLY the feature named in the current spec file. Do not start other features.
- Use SQLAlchemy + Alembic. No raw SQL string concatenation, ever.
- Hash passwords (passlib/bcrypt). Never store/compare plaintext.
- Every endpoint needs a test that hits real seed data from Orders.db, not just synthetic fixtures.
- Stop and report once the spec's Definition of Done checklist is met. Don't keep going.
```

## 1. Phase 1 — Foundations (run once)

```
Read docs/03_DATA_MODEL_AND_DATAFLOW.md section 2 (target relational model) and section 3 (ORM plan).
Scaffold: FastAPI app skeleton, SQLAlchemy models for every table listed, one Alembic migration that
creates them with the FK fixes from section 2 applied. Add a pytest fixture that loads Orders.db into
a test SQLite DB. Add one smoke test per table: insert + read back.
Stop once `alembic upgrade head` + `pytest` both pass clean. Report pass/fail, do not proceed further.
```

## 2. Phase 2 — One backend feature (reuse this template per row of the feature table)

```
Read docs/specs/<NN_feature>.md and docs/04_SPEC_DRIVEN_IMPLEMENTATION_PLAN.md's Definition of Done
for Phase 2. Implement ONLY this feature: <feature name>.
- Endpoints/shape per the spec.
- Validation rules per the spec's acceptance checklist.
- Unit tests for business logic, not just HTTP status codes.
- One test against real Orders.db seed data.
Run pytest + linter. Report results against the Definition of Done checklist line by line.
Tell me explicitly: "ready to commit" or "not ready, here's what's missing." Do not start the
next feature.
```

## 3. Writing a spec file (use this to generate `docs/specs/NN_feature.md` itself, before #2)

```
Read docs/01_VB6_CODEBASE_MAP.md section for <form name(s)> and docs/03_DATA_MODEL_AND_DATAFLOW.md.
Write docs/specs/<NN_feature>.md with: endpoint list (method/path/request/response), validation
rules taken from the VB6 form's required fields, an acceptance criteria checklist, and explicit
out-of-scope notes for anything the VB6 form did that we're deliberately not replicating.
Don't write any implementation code in this step.
```

## 4. Phase 3 — One frontend screen

```
Read docs/specs/<NN_screen>.md (write it first using the same spec template as #3, sourced from
docs/01_VB6_CODEBASE_MAP.md's control table for <form name>). Implement ONLY this screen against
the existing endpoints from Phase 2 — do not add new backend logic here. Use Jinja2 + HTMX per
docs/04_SPEC_DRIVEN_IMPLEMENTATION_PLAN.md Phase 3 mapping table. Add a smoke test that loads the
page and submits the main form. Report against the spec's Definition of Done. Do not start the
next screen.
```

## 5. Integration check (after a full lifecycle's features+screens are done)

```
Run the full <sales order | purchase order | stock adjust> lifecycle end-to-end using Orders.db seed
data: create -> list/filter -> approve -> verify side effects in the DB match
docs/03_DATA_MODEL_AND_DATAFLOW.md section 4. Report any mismatch as a numbered list, don't fix
silently — I'll decide whether it's a bug or a deliberate deviation.
```

## 6. Status check (run anytime you've lost track of where you are)

```
List which feature rows in docs/04_SPEC_DRIVEN_IMPLEMENTATION_PLAN.md Phase 2/3 tables have a spec
file in docs/specs/, and for each one whether its Definition of Done checklist is fully checked.
Don't implement anything, just report.
```

## Session hygiene (the actual answer to "don't exceed token/session limits")

- One feature = one session. Commit at the end of a passing session; start clean for the next.
- Never paste raw VB6 `.frm` content into a prompt — the codebase map already extracted what
  matters. If you genuinely need a VB6 detail the map doesn't cover, ask Claude Code to read just
  that one file from the cloned VB6 repo, not the whole thing.
- If you're running a local/free model (e.g. Ollama + qwen2.5-coder) behind Claude Code via a
  gateway: keep prompts to the templates above as-is, expect more edit retries than with Claude
  itself, and run `/compact` proactively every 10–15 turns rather than waiting for it to trigger
  automatically — weaker models pollute context faster on failed edits.
