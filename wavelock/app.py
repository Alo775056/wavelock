#!/usr/bin/env python3
"""WaveLock desktop app (pywebview). macOS uses WebKit; Windows would use Edge WebView2."""
import csv
import os
import subprocess
import sys
import threading
import json
from pathlib import Path

import webview

try:  # works both as package (python -m wavelock.app) and as py2app entry script
    from wavelock import engine, resolve_timeline
except ImportError:  # pragma: no cover
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from wavelock import engine, resolve_timeline

HERE = Path(__file__).resolve().parent
UI = next(p for p in (HERE / "ui", Path(os.environ.get("RESOURCEPATH", HERE)) / "ui") if (p / "index.html").exists())
if sys.platform == "darwin":
    DATA = Path.home() / "Library/Application Support/WaveLock"
else:
    DATA = Path(os.environ.get("APPDATA", Path.home())) / "WaveLock"
REPORTS = DATA / "reports"
# GUI apps on macOS start with a minimal PATH – make Homebrew's ffmpeg findable
os.environ["PATH"] = os.pathsep.join(["/opt/homebrew/bin", "/usr/local/bin", os.environ.get("PATH", "")])


class Api:
    def __init__(self):
        self.window = None
        self.busy = False
        self.cancel_flag = False
        self.last = None  # last successful run: report, root, tcShift

    def _push(self, fn, *args):
        self.window.evaluate_js(f"{fn}({','.join(json.dumps(a, ensure_ascii=False) for a in args)})")

    # --- dialogs
    def pick_folder(self):
        r = self.window.create_file_dialog(webview.FOLDER_DIALOG)
        if not r:
            return None
        root = Path(r[0])
        return {"path": str(root), "cameras": [{"name": n, "count": c} for n, c in engine.list_cameras(root)]}

    def pick_out(self):
        r = self.window.create_file_dialog(webview.FOLDER_DIALOG)
        return r[0] if r else None

    def reveal(self, path):
        if sys.platform == "darwin":
            subprocess.Popen(["open", "-R", path])
        elif os.name == "nt":
            subprocess.Popen(["explorer", "/select,", path])

    # --- analysis
    def run(self, o):
        if self.busy:
            return False
        argv = [o["folder"], "--report-dir", str(REPORTS), "--cache", str(DATA / "cache")]
        if o.get("cameras"):
            argv += ["--cameras", ",".join(o["cameras"])]
        for key, flag in [("ref", "--ref-camera"), ("fps", "--fps"), ("tcShift", "--tc-shift"),
                          ("psr", "--min-psr"), ("ratio", "--min-ratio"), ("overlap", "--min-overlap"),
                          ("residual", "--max-residual"), ("chain", "--chain-tol"), ("drift", "--drift-check-min")]:
            v = o.get(key)
            if v not in (None, "", "auto"):
                argv += [flag, str(v)]
        if o.get("write") and o.get("out"):
            argv += ["--write", o["out"]]
        self.busy, self.cancel_flag = True, False
        threading.Thread(target=self._worker, args=(argv, o), daemon=True).start()
        return True

    def cancel(self):
        self.cancel_flag = True

    def _worker(self, argv, o):
        result = {"ok": False, "rows": []}
        try:
            report = engine.run(argv, log=lambda s: self._push("onLog", s),
                                progress=lambda ph, d, n: self._push("onProgress", ph, d, n),
                                cancelled=lambda: self.cancel_flag)
            with open(report, encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.last = {"report": str(report), "root": o["folder"], "tcShift": o.get("tcShift", 0)}
            result = {"ok": True, "rows": rows, "report": str(report)}
        except engine.Cancelled:
            result["cancelled"] = True
        except BaseException as e:  # noqa – report every failure to the UI
            self._push("onLog", f"ERROR: {e}")
        finally:
            self.busy = False
            self._push("onDone", result)

    # --- DaVinci Resolve
    def to_resolve(self, o):
        if not self.last:
            return "syncFirst"
        if self.busy:
            return "busy"
        self.busy = True
        threading.Thread(target=self._resolve_worker, args=(dict(self.last, **o),), daemon=True).start()
        return ""

    def _resolve_worker(self, job):
        try:
            resolve = resolve_timeline.connect()
            self._push("onLog", f"Connected to DaVinci Resolve {resolve.GetVersionString()}")
            proj, tl = resolve_timeline.build_timeline(resolve, job, say=lambda s: self._push("onLog", s))
            res = {"ok": True, "project": proj, "timeline": tl}
        except Exception as e:  # noqa
            self._push("onLog", f"ERROR: {e}")
            res = {"ok": False, "msg": str(e)}
        self.busy = False
        self._push("onResolveDone", res)


def mac_branding():
    """Dock name and icon when started from source (a built .app has its own)."""
    try:
        from Foundation import NSBundle
        from AppKit import NSApplication, NSImage
        info = NSBundle.mainBundle().infoDictionary()
        info["CFBundleName"] = info["CFBundleDisplayName"] = "WaveLock"
        icon = HERE.parent / "assets" / "WaveLock.icns"
        if icon.exists():
            NSApplication.sharedApplication().setApplicationIconImage_(NSImage.alloc().initWithContentsOfFile_(str(icon)))
    except Exception:
        pass


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        mac_branding()
    api = Api()
    api.window = webview.create_window("WaveLock", str(UI / "index.html"), js_api=api,
                                       width=1440, height=900, min_size=(1100, 700), background_color="#0b0c10")
    webview.start()


if __name__ == "__main__":
    main()
