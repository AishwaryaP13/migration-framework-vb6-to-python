
The legacy app is SKS (Salmon King Seafood), a VB6 MDI seafood order management system: 19 forms, 3 modules (modConnection.bas, modFunctions.bas, modMain.bas), SQLite via ADO/DAO data binding.
This is a process demo, not a full production rewrite. The goal is to prove a repeatable, spec-driven migration methodology — not migrate all 19 forms.
"Done" = 2-3 representative phases fully migrated, tested, running in Streamlit, with the full documentation trail (assessment, specs, changelog) intact.
Must preserve exactly: business logic, validation rules, data relationships.
Allowed to change: visual look and feel, and navigation paradigm (VB6 MDI child windows → Streamlit pages/sidebar nav).
