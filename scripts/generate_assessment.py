import json

with open("artifacts/assessment-raw.json", "r") as f:
    data = json.load(f)

LOW = {"VB.Label","VB.TextBox","VB.CommandButton","VB.Frame","VB.CheckBox",
       "VB.PictureBox","VB.Image","VB.Line","VB.Shape"}
MEDIUM = {"VB.ComboBox","MSComCtl2.DTPicker","MSComctlLib.StatusBar",
          "MSComctlLib.ImageList","MSComctlLib.Toolbar","MSComDlg.CommonDialog","VB.Timer"}
HIGH = {"MSFlexGridLib.MSFlexGrid","MSComctlLib.ListView","MSAdodcLib.Adodc","MSMask.MaskEdBox"}

tiers = {"Low": 0, "Medium": 0, "High": 0}
for control_type, count in data["control_usage"].items():
    if control_type in LOW: tiers["Low"] += count
    elif control_type in MEDIUM: tiers["Medium"] += count
    elif control_type in HIGH: tiers["High"] += count
    # anything else (VB.Form, VB.MDIForm) is structural, intentionally not scored

ocx_unique = {d.upper() for d in data["ocx_dependencies"]}  # dedupe case-variant names

with open("artifacts/assessment-report.md", "w") as f:
    f.write("# Assessment Report\n\n## Summary\n\n")
    f.write(f"| Field | Value |\n|---|---|\n")
    f.write(f"| Forms | {data['forms']} |\n| Modules | {data['modules']} |\n")
    f.write(f"| Total Lines | {data['total_lines']} |\n| OCX Dependencies (deduped) | {len(ocx_unique)} |\n\n")
    f.write("## Control Complexity\n\n| Tier | Count |\n|---|---|\n")
    for tier in ("Low", "Medium", "High"):
        f.write(f"| {tier} | {tiers[tier]} |\n")
    f.write(f"\n## Key Risks\n\n- ADO: {data['data_access_pattern']['ADO']} hits, "
            f"DAO: {data['data_access_pattern']['DAO']} hits — check for isolated vs. mixed usage.\n")
    f.write(f"- High-complexity controls needing custom rebuilds: "
            f"{', '.join(t for t in HIGH if data['control_usage'].get(t))}\n")

print("Assessment report generated successfully.")