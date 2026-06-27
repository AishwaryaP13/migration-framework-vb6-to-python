Before writing anything, read these three files:
1. ../Migration_Framework/artifacts/assessment-raw.json — use the "per_form" section
   specifically, which has an exact complexity_tier (Low/Medium/High) for every form
2. ../Migration_Framework/templates/example-transformation.md — this is the binding
   style reference for code conventions; everything you generate must match this
   pattern, not invent a new one
3. ../Migration_Framework/artifacts/assessment-report.md — for the Key Risks section
   (ADO/DAO mix, high-complexity controls)

Now write the three foundational spec files using the following:

--- MISSION (write to specs/mission.md) ---
The legacy app is SKS (Salmon King Seafood), a VB6 MDI seafood order management
system: 19 forms, 3 modules (modConnection.bas, modFunctions.bas, modMain.bas),
SQLite via ADO/DAO data binding.

This is a process demo, not a full production rewrite. The goal is to prove a
repeatable, spec-driven migration methodology — not migrate all 19 forms.
"Done" = 2-3 representative phases fully migrated, tested, running in Streamlit,
with the full documentation trail (assessment, specs, changelog) intact.

Must preserve exactly: business logic, validation rules, data relationships.
Allowed to change: visual look and feel, and navigation paradigm (VB6 MDI child
windows → Streamlit pages/sidebar nav).

--- TECH STACK (write to specs/tech-stack.md) ---
- FastAPI: Pydantic schemas for service-layer input/output validation only — no
  separate HTTP server in this demo. Streamlit calls the service layer directly.
- Streamlit: app/pages/, one file per migrated form. app/components/ for shared
  widgets (e.g. one grid component standing in for MSFlexGrid everywhere).
- SQLAlchemy: declarative ORM, one model per data entity (not per form) in
  app/models/. Connect directly to the existing Orders.db, no schema migration.
- Testing: pytest, one test file per service module, written before the page
  that calls it.

Coding standards (apply exactly as demonstrated in example-transformation.md):
- snake_case everywhere
- Every VB6 On Error block → explicit try/except with a logged exception, never
  a silent pass
- Follow the file/function naming pattern shown in example-transformation.md —
  do not introduce a different structure for later phases

--- ROADMAP (write to specs/roadmap.md) ---
Pull the actual form list and complexity_tier from assessment-raw.json's
per_form data. Order phases as:
1. All Low-tier forms first (no High-complexity controls present)
2. Medium-tier forms next
3. High-tier forms last (containing Adodc, MSFlexGrid, ListView, or MaskEdBox)

For each phase, list: the exact form filename (from per_form), its
complexity_tier, its dependencies on other forms/modules, and what it
preserves vs. changes. Do not estimate or rename forms — use the filenames
and tiers exactly as they appear in assessment-raw.json.

Write all three files now.