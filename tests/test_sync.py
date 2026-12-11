"""End-to-end test: synthetic demo clips must be placed at their true start.
Run: python tests/test_sync.py   (needs ffmpeg)"""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from wavelock import engine  # noqa: E402


def main():
    with tempfile.TemporaryDirectory() as tmp:
        shoot = Path(tmp) / "2026-01-15"
        subprocess.run([sys.executable, str(ROOT / "tools/make_demo_clips.py"), str(shoot)], check=True,
                       stdout=subprocess.DEVNULL)
        truth = json.loads((shoot / "truth.json").read_text())
        report = engine.run([str(shoot), "--report-dir", tmp, "--cache", str(Path(tmp) / "cache"), "--ref-camera", "CamA"],
                            log=lambda s: None)
        rows = {r["clip"]: r for r in csv.DictReader(open(report, encoding="utf-8"))}
    t0 = min(float(r["offset_s"]) for r in rows.values())
    base = float(rows["CamA/CAM_A_0001.MP4"]["offset_s"]) - t0
    failures = []
    for clip, tr in truth.items():
        r = rows[clip]
        got = float(r["offset_s"]) - t0 - base
        # CamD has a silent track and an unknown clock (-2 s): it can only be placed by its own clock
        expected = tr["true_start_s"] - 2.0 if clip.startswith("CamD") else tr["true_start_s"]
        tol = 0.02 if r["method"] in (engine.AUDIO, engine.CHAIN) else 0.6
        ok = abs(got - expected) <= tol
        print(f"{'OK ' if ok else 'BAD'} {clip:<24} {r['method']:<17} got {got:8.3f}  expected {expected:8.3f}")
        if not ok:
            failures.append(clip)
    assert rows["CamD/CAM_D_0001.MP4"]["method"] == engine.TIME_UNCORRECTED
    assert rows["CamC/CAM_C_0001.MP4"]["method"] == engine.TIME
    if failures:
        sys.exit(f"{len(failures)} clips misplaced: {failures}")
    print("All clips placed correctly.")


if __name__ == "__main__":
    main()
