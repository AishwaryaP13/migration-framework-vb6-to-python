
- FastAPI: Pydantic schemas for service-layer input/output validation only — no separate HTTP server in this demo. Streamlit calls the service layer directly.
- Streamlit: app/pages/, one file per migrated form. app/components/ for shared widgets (e.g. one grid component standing in for MSFlexGrid everywhere).
- SQLAlchemy: declarative ORM, one model per data entity (not per form) in app/models/. Connect directly to the existing Orders.db, no schema migration.
- Testing: pytest, one test file per service module, written before the page that calls it.
Coding standards (apply exactly as demonstrated in example-transformation.md):
- snake_case everywhere
- Every VB6 On Error block → explicit try/except with a logged exception, never a silent pass
- Follow the file/function naming pattern shown in example-transformation.md — do not introduce a different structure for later phases
