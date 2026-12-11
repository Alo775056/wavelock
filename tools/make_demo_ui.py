#!/usr/bin/env python3
"""Generates wavelock/ui/demo.js – synthetic results for the UI demo mode
(opening ui/index.html in a browser) and for README screenshots. No real footage involved."""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from wavelock import engine  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    shoot = Path(tmp) / "2026-01-15"
    subprocess.run([sys.executable, str(ROOT / "tools/make_demo_clips.py"), str(shoot)], check=True, stdout=subprocess.DEVNULL)
    lines = []
    report = engine.run([str(shoot), "--report-dir", tmp, "--cache", str(Path(tmp) / "c")], log=lines.append)
    rows = list(csv.DictReader(open(report, encoding="utf-8")))
    cams = [{"name": n, "count": c} for n, c in engine.list_cameras(shoot)]
demo_path = "~/Footage/2026-01-15"
lines = [l.replace(str(shoot), demo_path).replace(tmp, "~/.wavelock") for l in lines]
demo = {"folder": {"path": demo_path, "cameras": cams}, "rows": rows, "log": lines}
(ROOT / "wavelock/ui/demo.js").write_text("// Synthetic demo data (tools/make_demo_ui.py)\nwindow.DEMO = " + json.dumps(demo) + ";\n")
print("wrote wavelock/ui/demo.js")
