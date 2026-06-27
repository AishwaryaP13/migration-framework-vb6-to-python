Read Migration_Framework/artifacts/assessment-raw.json.

Score each control type's migration complexity using this rubric:
- Low: VB.Label, VB.TextBox, VB.CommandButton, VB.Frame, VB.CheckBox, VB.PictureBox, VB.Image, VB.Line, VB.Shape — standard HTML/Streamlit equivalents exist directly
- Medium: VB.ComboBox, MSComCtl2.DTPicker, MSComctlLib.StatusBar, MSComctlLib.ImageList, MSComctlLib.Toolbar, VB.Timer — equivalents exist but need behavior mapping
- High: MSFlexGridLib.MSFlexGrid, MSComctlLib.ListView, MSAdodcLib.Adodc, MSMask.MaskEdBox — no direct equivalent, needs custom rebuild (e.g. MSFlexGrid → st.dataframe with custom logic, Adodc → SQLAlchemy session entirely)

Also flag as a specific risk: this codebase uses both ADO (68 hits) and DAO (7 hits) — note where the DAO usage is and whether it's isolated to specific forms/modules or mixed throughout.

Write the result to Migration_Framework/artifacts/assessment-report.md as:
1. A summary table: forms, modules, total lines, OCX dependency count
2. A control-by-complexity table (Low/Medium/High) with counts from control_usage
3. A short "Key Risks" section covering the ADO/DAO mix and the High-complexity controls