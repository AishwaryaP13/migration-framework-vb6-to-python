# SKS — Spec-Driven Implementation Plan

This is the process, not just a backlog: every feature goes spec -> scaffold -> implement -> test ->
validate -> commit -> next, never skipping a step, and never batching multiple features into one
unchecked pass. The point of this structure is exactly what you asked for: a clear, repeatable answer
to "is this feature done enough to commit and move on?"

## Phase 0 — Assessment (done)
Outputs: `01_VB6_CODEBASE_MAP.md`, `02_ASSESSMENT.md`, `03_DATA_MODEL_AND_DATAFLOW.md`. Don't
re-derive these with Claude Code — feed them in as context instead. That's the whole point of
generating them now: every later session reads these instead of re-reading 8,000 lines of VB6.

## Phase 1 — Foundations (one-time, do this before any feature work)
Scope: repo scaffold, SQLAlchemy models + Alembic migration for the *entire* schema from
`03_DATA_MODEL_AND_DATAFLOW.md` (all tables, with the FK fixes applied), DB session dependency
injection, password hashing utility, basic FastAPI app skeleton with health-check endpoint, pytest +
a test DB fixture seeded from `Orders.db`.

**Definition of Ready:** the three Phase 0 docs exist and you've decided the two open questions from
the data model doc (drop or keep `Invoices`/`Warehouses`; how to model the M:N customer/provider ↔
order direction).

**Definition of Done (commit gate) for this phase specifically:**
- `alembic upgrade head` runs clean on an empty DB
- a smoke test inserts one row in each table and reads it back
- `pytest` passes, `ruff`/`black` (or your linter of choice) clean
- committed as its own commit before any feature work starts

## Phase 2 — Backend features, one vertical slice at a time
Each row below is **one feature spec, one implementation pass, one commit.** Don't start the next
row until the current one passes its own Definition of Done.

| # | Feature | Source forms | Spec covers |
|---|---|---|---|
| 1 | Auth (login/me) | `frmLogin` (intent only, not the SQL) | hashed lookup, session/JWT, protected-route dependency |
| 2 | Customers CRUD | `frmCustomers` | endpoints + validation rules from the form's required fields |
| 3 | Providers CRUD | `frmProviders` | same shape as #2 |
| 4 | Products + Categories CRUD | `frmProducts` | string PK handling, category FK |
| 5 | Stock read + manual adjust | `frmAddStockManual`, `frmAdjustStockManual` | Stocks/ManualStocks/StockLog writes |
| 6 | Orders: create (either direction) | `frmOrderRequest`, `frmOrderReception` | parameterized by `direction`, line-item totals |
| 7 | Orders: list/filter/approve/cancel | `frmRequestAproval`, `frmActionOrderRequest`, `frmOrderAproval`, `frmActionOrderReception` | status transitions, date-range filter |
| 8 | Customer/Provider ↔ Product linking | `frmAddProductTo` | M:N endpoints |
| 9 | Generic search/filter | `frmSearch` | replace with real query params on existing list endpoints — don't build a separate "search service" |
| 10 | Users + Levels CRUD | `frmUsersManage` | admin-only guard |

### Per-feature Definition of Ready
- A spec file exists (`docs/specs/NN_feature.md`) with: endpoints, request/response shape, the
  validation rules read off the actual VB6 form (e.g. which fields are required, numeric checks from
  `modFunctions.ValidateTextBoxDouble`), and explicit acceptance criteria as a checklist.
- The DB tables it touches already exist (from Phase 1).

### Per-feature Definition of Done (= ready to commit, move to next row)
1. Endpoint(s) implemented, matching the spec's request/response shape.
2. Unit tests for the business logic (totals, status transitions, validation) — not just "endpoint
   returns 200."
3. At least one test that exercises the actual SQLite seed data from `Orders.db` (e.g. "list
   providers returns the 3 seeded providers") so you know real data round-trips, not just synthetic
   fixtures.
4. `pytest` green, linter clean.
5. Spec's acceptance checklist ticked off, with any deviations from the spec written down in the spec
   file itself (not silently changed).
6. Commit message references the spec file/feature number.
7. **Only then** start the next feature's spec.

If a feature fails its Definition of Done after a reasonable attempt, the right move is to *narrow
the spec* (split it into a smaller piece that does pass) rather than relax the test bar — that keeps
the commit history meaningful and keeps each Claude Code session small.

## Phase 3 — Frontend, one screen at a time, same loop
Decide the stack once, up front (don't decide per-screen):

- **Recommended for this project:** server-rendered templates (FastAPI + Jinja2 + HTMX) for the
  CRUD/master-data and list/filter screens — it's the closest conceptual match to the old bound-form
  simplicity and is the fastest path to "it works end to end."
- Reach for a small amount of client-side JS only where the VB6 original genuinely needed dynamic,
  client-side behavior — mainly the order-entry grid (`fgProducts` in `frmOrderRequest`/
  `frmOrderReception`), which needs add/remove rows and live total recalculation before save.

| VB6 control/pattern | Web equivalent |
|---|---|
| `Adodc` + bound textboxes (`frmCustomers` etc.) | Server-rendered form bound to the Phase 2 CRUD endpoints |
| `MSFlexGrid` order-entry grid | A small HTMX/JS table component: add row, remove row, recompute totals client-side, submit as one payload |
| `ListView` picker (e.g. pick a customer) | Searchable `<select>` or a small modal list, backed by the list endpoint's query params (replaces `frmSearch`) |
| `Toolbar` nav buttons | Standard pagination + "New"/"Edit"/"Delete" buttons on the list page |
| Menu (`frmMain`) | Top nav bar, same groupings (File/Orders/Inventory/Maintenance) |

Each screen gets its own spec + Definition of Done identical in shape to Phase 2 (substitute "passes
endpoint tests" with "passes a Playwright/requests-based smoke test of the page").

## Phase 4 — Integration pass
After all of Phase 2 + 3 features are individually done: one end-to-end pass per workflow (full sales
order lifecycle, full purchase order lifecycle, full stock-adjust flow) run against the seeded
`Orders.db` data, checked against the *actual* old VB6 screens in `Media/SKSPhotos/` as a visual/
behavioral reference (since you can't run `SKS.exe` yourself, these screenshots are your only ground
truth for "does this look/behave right" — lean on them).

## Phase 5 — Cleanup / things to deliberately NOT migrate
- `OfrmAccountProfile.frm` — don't migrate, it's not even compiled in the original.
- `frmLogin`'s actual SQL shape — replace with real hashed auth, don't port the unparameterized query.
- The shared global `rs`/`rs2` pattern — already redesigned away in Phase 1, just confirm nothing
  crept back in.
- Empty `Invoices`/`InvoiceDetails`/`Warehouses` tables — confirm your Phase 1 decision was followed
  through consistently (either fully present with empty-but-correct schema, or fully dropped).

## How this keeps you inside token/session limits
- Every Claude Code session reads **the relevant spec file**, not the VB6 source — the VB6 reading
  is already done, once, in the docs above.
- One feature per session. When a feature's Definition of Done is met, commit and start a **fresh**
  Claude Code session (or `/clear`) for the next one — don't let context accumulate across unrelated
  features.
- See `04_CLAUDE_CODE_PROMPTS.md` for the exact prompt templates that enforce this loop.
