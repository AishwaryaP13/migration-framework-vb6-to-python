# SKS VB6 → Python Migration — Complexity Assessment

Based on direct inspection of the cloned repo (commit at time of assessment: latest on default
branch), not assumptions about typical VB6 apps.

## Size, in real numbers

| Metric | Value |
|---|---|
| Forms in `SKS.vbp` (actually compiled) | 18 |
| Forms in repo but **not** compiled (`OfrmAccountProfile`) | 1 (1,137 lines — excluded from scope) |
| Forms compiled but **unreachable** (`frmLogin`) | 1 (101 lines — exclude from "port," reuse the auth idea) |
| Code modules (`.bas`) | 3 |
| Effective lines to actually migrate | ~8,030 (18 forms + 3 modules, dead/orphan excluded) |
| Database tables | 18 (+ `sqlite_sequence`) |
| Tables with real data | 14 of 18 (`InvoiceDetails`, `Invoices`, `Warehouses` are empty — defined but unused features) |
| Largest data tables | `StockLog` (52 rows), `ManualStocks` (51), `Stocks` (50), `OrderRequests`/`OrderRequestDetails` (25 each) |
| Explicit foreign keys in schema | **0** — every relationship is implied by column naming only |
| Third-party ActiveX controls in use | `MSComCtl2` (DTPicker, MaskEdBox), `MSComctlLib` (Toolbar, ListView, StatusBar, ImageList), `MSFlexGrid`, `MSAdodc` |

## Complexity drivers (ranked by how much they'll cost you)

1. **Shared global mutable recordsets (`modConnection.bas`)** — every one of the 18 forms reads/
   writes through two shared module-level `ADODB.Recordset` objects (`rs`, `rs2`). There is no
   per-form or per-user isolation in the original code. This is the #1 reason you can't do a
   line-by-line port: a web/API backend is request-scoped, so this has to be redesigned as proper
   repository/session-per-request code, not translated.
2. **Two near-identical, hand-duplicated lifecycles** (sales order vs. purchase order — 6 forms,
   ~3,200 lines total) that are structurally the same workflow (create → approve/cancel → side
   effect) implemented twice with separate tables. This is good news for migration: build the
   workflow once as a generalized pattern, parameterize by "direction" (sale vs. purchase), and you
   cover roughly a third of the form count in one design.
3. **UI/data coupling via ADODC data-binding** (`frmCustomers`, `frmProviders`, `frmProducts`) — the
   CRUD logic lives in control *properties* (`DataField`/`DataSource`/`RecordSource`), not in
   readable code. There's nothing to "extract" here; budget this as net-new implementation, sized
   from the column list and toolbar buttons, not from reading procedural logic.
4. **No referential integrity in the database** — `Products.SupplierID`, `OrderRequests.CustomerID`,
   etc. are not declared as foreign keys anywhere. Real constraints must be designed during the data
   model phase (see Data Model doc), and you may discover orphaned/inconsistent rows in the existing
   `Orders.db` once constraints are added — plan a data-cleaning step before going live with FKs.
5. **Raw SQL string concatenation everywhere**, including unparameterized user input in the (dead)
   login form. Not hard to fix, but every single SQL-touching procedure needs the same treatment, so
   it's a flat tax across the whole migration rather than a concentrated risk.
6. **Generic, ad-hoc search dialog** (`frmSearch` + `modFunctions.SearchShow`) — three different
   hardcoded query builders (`SearchCriteriaCustomers/Products/Providers`) bolted onto one shared
   modal form. Cheap to replace with a real filterable list endpoint per entity; not worth preserving
   the "one shared dialog" shape in a web UI.

## What's *not* a complexity driver here (good news)

- It's a single-user desktop app with no networking, no external services, no background jobs, no
  reporting/printing beyond what's visible — the entire surface area is the 18 forms above.
- The data volume is tiny (dozens of rows per table) — no migration-performance concerns, and you can
  use the existing `Orders.db` directly as your seed/test data.
- The business domain is genuinely simple: customers, providers, products, stock, two order types.
  There's no pricing engine, tax logic beyond a flat rate field, multi-currency, or workflow approval
  chains beyond a single approve/cancel step.

## Effort sizing (relative, not absolute hours — use for sequencing, not promising a date)

| Module | Forms involved | Relative size |
|---|---|---|
| Foundations (DB models, auth, app shell) | — | Small, do first |
| Master data (Customers, Providers, Products) | 3 | Medium (net-new CRUD, no logic to port) |
| Stock management | 2 | Medium |
| Sales order lifecycle | 3 | Large |
| Purchase order lifecycle | 3 | Large (near-duplicate of sales — reuse the design) |
| Cross-cutting (search, product linking, users) | 3 | Small–Medium |
| About/Splash | 2 | Trivial |
| ~~Login~~ / ~~Account Profile~~ | — | **Excluded** — dead/orphan |

## Bottom line

This is a genuinely small, well-scoped legacy app (it was built by Mobilize.NET specifically as a
*teaching example*, per the README — not a sprawling production system). The real complexity isn't
in the VB6 code volume; it's in (a) untangling the shared-global data access pattern into something
web-shaped, and (b) deciding how much of the "two parallel order lifecycles" duplication to collapse
into one reusable design before you start writing Python. Both are design decisions to make once,
up front, in the Data Model and Implementation Plan docs — not problems you'll hit repeatedly.
