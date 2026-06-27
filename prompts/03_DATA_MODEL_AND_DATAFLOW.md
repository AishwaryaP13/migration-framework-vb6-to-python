# SKS — Data Model, Schema, ORM Plan, and Data Flow

Schema below was extracted directly from `Orders.db` (`sqlite_master`), not inferred from code.

## 1. Full current schema (as-is, from SQLite)

| Table | Key columns | Notes |
|---|---|---|
| `Customers` | `CustomerID` PK (autoincrement) | Company + contact info |
| `Providers` | `ProviderID` PK (autoincrement) | Suppliers. Also has `PaymentTerms` |
| `Products` | `ProductID` PK (**TEXT**, not integer!) | `SupplierID`, `CategoryID` are implied FKs (no constraint) |
| `Categories` | `CategoryID` PK (autoincrement) | Simple lookup |
| `Warehouses` | `WarehouseID` PK | **0 rows — defined, unused feature** |
| `Stocks` | `StockID` PK | `ProductID` implied FK. Current on-hand stock + price |
| `StockLog` | `ID` PK | Audit trail of stock changes; `DocType`/`DocID` is a loose polymorphic reference (no real FK possible as designed) |
| `ManualStocks` | `ManualID` PK | Manual stock-in events, feeds `StockLog` |
| `Users` | `Username` PK (TEXT, not surrogate) | `Password` stored **plain text** |
| `Levels` | `Level` PK (TEXT) | e.g. "Administrator" — just a lookup, not a real RBAC table |
| `OrderRequests` | `OrderID` PK | Sales order header. `CustomerID` implied FK |
| `OrderRequestDetails` | `OrderDetailID` PK | Sales order lines. `OrderID`, `ProductID` implied FK |
| `OrderReceptions` | `OrderID` PK | Purchase order header. `ProviderID` implied FK |
| `OrderReceptionDetails` | `OrderDetailID` PK | Purchase order lines |
| `Invoices` | `InvoiceID` PK | **0 rows — defined, unused feature** (no form actually writes here) |
| `InvoiceDetails` | `InvoiceDetailID` PK | **0 rows — unused** |
| `ProductsByCustomer` | `ID` PK | M:N link, Customer ↔ Product |
| `ProductsByProvider` | `ID` PK | M:N link, Provider ↔ Product |

**Important finding:** `Invoices`, `InvoiceDetails`, and `Warehouses` are fully defined tables with
**zero rows and no form that writes to them**. The menu item labeled "Create Invoice" actually opens
the sales-order *approval* screen (`frmRequestAproval`) — it never touches the `Invoices` table. Treat
real invoicing and warehouse-tracking as **out of scope for a faithful migration** unless you
specifically want to *add* them as new functionality (worth flagging as a deliberate scope decision,
not an oversight, when you write the spec).

## 2. Target relational model (recommended fixes, applied once, up front)

Carry the schema over essentially 1:1 for entity shape, but fix the two structural gaps the original
never had:

1. **Add real foreign keys** everywhere a column name implies one:
   `Products.SupplierID -> Providers.ProviderID`, `Products.CategoryID -> Categories.CategoryID`,
   `Stocks.ProductID -> Products.ProductID`, `OrderRequests.CustomerID -> Customers.CustomerID`,
   `OrderRequestDetails.OrderID -> OrderRequests.OrderID`, `OrderRequestDetails.ProductID ->
   Products.ProductID`, and the mirrored set for `OrderReceptions`/`OrderReceptionDetails` ->
   `Providers`/`Products`.
2. **Hash passwords** (`Users.Password`) instead of plain text — use `passlib`/`bcrypt`, migrate
   existing demo rows with a one-time script.
3. Keep `Products.ProductID` as a **string** primary key (it already is in the source data — don't
   silently change the PK type, downstream joins assume it).
4. Decide explicitly, before coding, whether to keep the empty `Invoices`/`InvoiceDetails`/
   `Warehouses` tables (carry the schema for future use) or drop them from v1 (simpler, less to
   document/test for something with zero current behavior). **Recommendation: drop from v1**, add
   back only if/when you build real invoicing.

## 3. ORM plan

- **SQLAlchemy 2.x** (declarative models) + **Alembic** for migrations. This is the natural Python
  analog of the VB6 ADO recordset layer, but request-scoped instead of global.
- One model module per domain area, mirroring the doc above: `customers.py`, `providers.py`,
  `products.py`, `stock.py`, `orders.py` (covers both lifecycles, see below), `users.py`.
- **Database choice:** keep **SQLite** for local dev/demo parity with the original (and it's already
  your seed data) — but design models so swapping to Postgres later is just a connection-string and
  Alembic-target change, not a code change. Don't hand-write SQLite-specific SQL anywhere in
  application code; let the ORM generate it.
- **Replace the shared global `rs`/`rs2` pattern** with a per-request `Session` (FastAPI dependency
  injection: `Depends(get_db_session)`), and a thin repository/service function per entity instead of
  inline SQL strings scattered through "forms." This is the single most important architectural
  translation in the whole project — call it out explicitly in your Phase 1 spec so it doesn't get
  silently "ported" by accident.
- **Collapse the two order lifecycles into one parameterized model**, since they're structurally
  identical: an `Order` with a `direction` (`SALE` / `PURCHASE`), `OrderLine`, and a `partner_id` that
  points at either a `Customer` or `Provider` depending on direction (or two nullable FKs with a
  check constraint — pick one in the spec, don't decide it ad hoc while coding). This single decision
  removes ~half of the "two near-identical forms" duplication from the assessment doc.

## 4. Data flow by workflow (as it happens today, to replicate in the API)

### Sales order (Customer)
```
1. User picks a Customer        (frmSearch / SearchCriteriaCustomers)
2. Adds product lines into a grid, quantities/prices entered manually
3. Save -> INSERT OrderRequests (header) + INSERT OrderRequestDetails (one row per line)
        -> UPDATE Products.UnitsOnOrder += quantity, per line
4. Later: approval screen lists OrderRequests by date/status filter
5. Approve/cancel one order -> UPDATE OrderRequests.Status
   (no further stock movement is coded on approval — confirmed by reading frmActionOrderRequest)
```

### Purchase order (Provider)
```
Mirrors the sales flow exactly, against OrderReceptions/OrderReceptionDetails and Providers.
```

### Manual stock-in / adjustment
```
frmAddStockManual:    pick a Product -> enter quantity/price
                      -> INSERT Stocks row (or update existing) + INSERT ManualStocks + INSERT StockLog
frmAdjustStockManual: pick an existing Stocks row -> correct quantity/price
                      -> UPDATE Stocks + INSERT StockLog (audit entry)
```

### Login (for reference only — not currently active)
```
frmLogin: SELECT * FROM Users WHERE username = '<raw>' AND password = '<raw>'
```
Replace entirely with: hashed password lookup + session/JWT, parameterized query, and actually wire
it into the app's startup instead of bypassing it. Don't port the SQL shape, just the *intent*
(username/password check).

## 5. Suggested API surface (maps 1:1 to the workflows above, for your spec docs)

```
/customers, /providers, /products, /categories      CRUD
/stocks                                              read + manual-adjust endpoints
/orders?direction=SALE|PURCHASE                      create, list+filter, approve, cancel
/orders/{id}/lines                                   line items for one order
/auth/login, /auth/me                                real auth, replacing the dead frmLogin
/users                                                CRUD, admin-only
```
This list is the backbone for Phase 2 of the Implementation Plan doc — each line becomes one spec
file and one feature-commit unit.
