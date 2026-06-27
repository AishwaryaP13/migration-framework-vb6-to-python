#!/usr/bin/env python3
import re, json, sys
from pathlib import Path

LOW = {"VB.Label","VB.TextBox","VB.CommandButton","VB.Frame","VB.CheckBox",
       "VB.PictureBox","VB.Image","VB.Line","VB.Shape"}
MEDIUM = {"VB.ComboBox","MSComCtl2.DTPicker","MSComctlLib.StatusBar",
          "MSComctlLib.ImageList","MSComctlLib.Toolbar","MSComDlg.CommonDialog",
          "VB.Timer","VB.Menu"}
HIGH = {"MSFlexGridLib.MSFlexGrid","MSComctlLib.ListView","MSAdodcLib.Adodc","MSMask.MaskEdBox"}

def tier_for_controls(controls: dict) -> str:
    if any(c in HIGH for c in controls): return "High"
    if any(c in MEDIUM for c in controls): return "Medium"
    return "Low"

def analyze_text(text: str) -> dict:
    ocx_deps = set()
    controls = {}
    for m in re.finditer(r'Object\s*=\s*"\{[^}]+\}[^"]*"\s*;\s*"([^"]+)"', text):
        ocx_deps.add(m.group(1).upper())
    for m in re.finditer(r'^\s*Begin\s+([\w.]+)\s+\w+', text, re.MULTILINE):
        controls[m.group(1)] = controls.get(m.group(1), 0) + 1
    return {
        "ocx_dependencies": sorted(ocx_deps),
        "controls": controls,
        "data_access_pattern": {
            "ADO": len(re.findall(r'ADODB\.|ADODC|Recordset', text)),
            "DAO": len(re.findall(r'DAO\.|Database\b', text)),
        },
        "error_handling": {
            "Resume Next": len(re.findall(r'On Error Resume Next', text)),
            "GoTo": len(re.findall(r'On Error GoTo', text)),
        },
    }

def scan(root: str) -> dict:
    root = Path(root)
    if not root.exists():
        sys.exit(f"ERROR: path does not exist: {root}")

    frm_files = sorted(root.rglob("*.frm"))
    bas_files = sorted(root.rglob("*.bas"))
    if not frm_files and not bas_files:
        print(f"WARNING: no .frm or .bas files found under {root}", file=sys.stderr)

    per_form, per_module = {}, {}
    all_ocx = set()
    total_lines = 0
    agg_controls, agg_db = {}, {"ADO": 0, "DAO": 0}
    agg_err = {"Resume Next": 0, "GoTo": 0}

    for f in frm_files:
        text = f.read_text(errors="ignore")
        lines = len(text.splitlines())
        total_lines += lines
        info = analyze_text(text)
        name_match = re.search(r'Begin\s+VB\.(?:MDIForm|Form)\s+(\w+)', text)
        per_form[f.name] = {
            "form_name": name_match.group(1) if name_match else f.stem,
            "lines": lines,
            **info,
            "complexity_tier": tier_for_controls(info["controls"]),
        }
        all_ocx |= set(info["ocx_dependencies"])
        for c, n in info["controls"].items():
            agg_controls[c] = agg_controls.get(c, 0) + n
        for k in ("ADO", "DAO"):
            agg_db[k] += info["data_access_pattern"][k]
        for k in ("Resume Next", "GoTo"):
            agg_err[k] += info["error_handling"][k]

    for f in bas_files:
        text = f.read_text(errors="ignore")
        lines = len(text.splitlines())
        total_lines += lines
        info = analyze_text(text)
        per_module[f.name] = {
            "lines": lines,
            "data_access_pattern": info["data_access_pattern"],
            "error_handling": info["error_handling"],
        }
        for k in ("ADO", "DAO"):
            agg_db[k] += info["data_access_pattern"][k]
        for k in ("Resume Next", "GoTo"):
            agg_err[k] += info["error_handling"][k]

    return {
        "summary": {
            "forms": len(frm_files), "modules": len(bas_files), "total_lines": total_lines,
            "ocx_dependencies": sorted(all_ocx), "control_usage": agg_controls,
            "data_access_pattern": agg_db, "error_handling": agg_err,
        },
        "per_form": per_form,
        "per_module": per_module,
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 scan_vb6.py <path-to-vb6-source>")
    print(json.dumps(scan(sys.argv[1]), indent=2))