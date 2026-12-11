"""WaveLock – DaVinci Resolve plugin (Workspace > Scripts > WaveLock).

Syncs camera clips by audio and builds the timeline in the open Resolve project.
The analysis runs in WaveLock's own Python environment (numpy/scipy), created by
install_plugin.sh. Language: English or German (system language, or WAVELOCK_LANG=en|de).
"""
import os
import subprocess
import sys
from pathlib import Path

if sys.platform == "darwin":
    DATA = Path.home() / "Library/Application Support/WaveLock"
else:
    DATA = Path(os.environ.get("APPDATA", Path.home())) / "WaveLock"
SRC = DATA / "src"
PY = next((p for p in (DATA / "venv/bin/python", DATA / "venv/Scripts/python.exe") if p.exists()), None)
sys.path.insert(0, str(SRC))
from wavelock import resolve_timeline  # noqa: E402  (installed to DATA/src)


def system_lang():
    if os.environ.get("WAVELOCK_LANG") in ("en", "de"):
        return os.environ["WAVELOCK_LANG"]
    try:
        if sys.platform == "darwin":
            out = subprocess.run(["defaults", "read", "-g", "AppleLanguages"], capture_output=True, text=True).stdout
            return "de" if out.replace("(", "").strip().strip('"').lower().startswith(("de", '"de')) else "en"
    except Exception:
        pass
    return "de" if (os.environ.get("LANG") or "").lower().startswith("de") else "en"


T = {
    "en": dict(sub="Multicam sync by audio", source="Source", folderPh="Shoot folder (one sub folder per camera)", pick="Choose …",
               timecode="Timecode", ref="Reference clock", auto="Automatic", shift="Time shift (h)", fps="Frame rate",
               fromFile="From file", audio="Audio matching", psr="Match sharpness", ratio="Uniqueness", overlap="Min. overlap (s)",
               resid="Max. contradiction (ms)", chain="Chapter gap (s)", newProj="Create new project", project="Project name",
               projectPh="empty = current project", dvFps="Project frame rate", resDefault="Resolve default", timeline="Timeline name",
               bin="Bin name", autoPh="automatic", res="Resolution", resFirst="Like first clip", resKeep="Keep project setting",
               useAudio="Include audio", names="Name tracks after cameras", progress="Progress", ready="Ready",
               go="Synchronize & build timeline", clips="clips", reading="Reading audio", matches="audio matches",
               building="Building timeline in Resolve …", done="Done ✓  Timeline “{tl}” in “{p}”", error="Error",
               noEnv="ERROR: WaveLock environment missing. Please run install_plugin.sh.", noFolder="Please choose a shoot folder first.",
               noCams="Please tick at least one camera.", needProject="Please enter a project name – or turn off “Create new project”.",
               failed="Analysis failed – see log", helpTitle="WaveLock – Guide", gotIt="Got it"),
    "de": dict(sub="Multicam-Sync per Ton", source="Quelle", folderPh="Drehtag-Ordner (ein Unterordner pro Kamera)", pick="Wählen …",
               timecode="Timecode", ref="Referenz-Uhr", auto="Automatisch", shift="Zeitverschiebung (h)", fps="Framerate",
               fromFile="Aus Datei", audio="Ton-Abgleich", psr="Treffer-Schärfe", ratio="Eindeutigkeit", overlap="Mindest-Überlappung (s)",
               resid="Max. Widerspruch (ms)", chain="Kapitel-Lücke (s)", newProj="Neues Projekt anlegen", project="Projektname",
               projectPh="leer = aktuelles Projekt", dvFps="Projekt-Framerate", resDefault="Resolve-Standard", timeline="Timeline-Name",
               bin="Bin-Name", autoPh="automatisch", res="Auflösung", resFirst="Wie erster Clip", resKeep="Projekt-Einstellung behalten",
               useAudio="Ton übernehmen", names="Spuren nach Kamera benennen", progress="Fortschritt", ready="Bereit",
               go="Synchronisieren & Timeline bauen", clips="Clips", reading="Ton einlesen", matches="Ton-Treffer",
               building="Baue Timeline in Resolve …", done="Fertig ✓  Timeline „{tl}“ in „{p}“", error="Fehler",
               noEnv="FEHLER: WaveLock-Umgebung fehlt. Bitte install_plugin.sh ausführen.", noFolder="Bitte zuerst einen Drehtag-Ordner wählen.",
               noCams="Bitte mindestens eine Kamera anhaken.", needProject="Bitte einen Projektnamen eingeben – oder „Neues Projekt anlegen“ ausschalten.",
               failed="Analyse fehlgeschlagen – siehe Protokoll", helpTitle="WaveLock – Anleitung", gotIt="Verstanden"),
}
HELP = {
    "en": """<h2 style='color:#00d4ff'>How WaveLock works</h2>
<h3>1 · Prepare the folder</h3><p>One sub folder per camera inside the shoot folder, e.g. <b>Shoot/CamA</b>. How deep the clips sit inside does not matter.</p>
<h3>2 · Folder &amp; cameras</h3><p>Click “Choose …”. All cameras appear in the list – untick one to skip it.</p>
<h3>3 · Synchronize &amp; build timeline</h3><p>One click: WaveLock reads the audio (a few minutes the first time, cached afterwards), matches all clips and creates a bin and a timeline – one video and one audio track per camera. The originals stay where they are. The window cannot be used while it runs, but progress and log update live.</p>
<h3>Timecode</h3><p><b>Reference clock:</b> its time of day is used. “Automatic” picks the camera whose date matches the folder name. Cameras with a wrong clock are corrected.<br>
<b>Time shift:</b> DJI stores UTC → winter +1, summer +2 (Central Europe). GoPro usually 0.</p>
<h3>Audio matching</h3><p><b>Match sharpness:</b> lower to 8–10 for windy or quiet recordings, raise on wrong matches.<br>
<b>Uniqueness:</b> protects against mix-ups with music that has an even beat.<br>
<b>Max. contradiction:</b> matches that disagree with the others are dropped.<br>
<b>Chapter gap:</b> seamlessly split files of one camera are linked automatically.</p>
<h3>DaVinci Resolve</h3><p>Without “Create new project” everything goes into the open project. With the box ticked and a name, a project is created (or opened if the name exists).</p>
<h3>Clips without an audio match</h3><p>are placed by recording time (about ±1 s) and marked as “time” in the log.</p>""",
    "de": """<h2 style='color:#00d4ff'>So funktioniert WaveLock</h2>
<h3>1 · Ordner vorbereiten</h3><p>Pro Kamera ein Unterordner im Drehtag-Ordner, z.B. <b>Dreh/CamA</b>. Wie tief die Clips darin liegen, ist egal.</p>
<h3>2 · Ordner &amp; Kameras</h3><p>„Wählen …“ klicken. Alle Kameras erscheinen in der Liste – Haken weg = Kamera ignorieren.</p>
<h3>3 · Synchronisieren &amp; Timeline bauen</h3><p>Ein Klick: WaveLock liest den Ton (beim ersten Mal ein paar Minuten, danach zwischengespeichert), gleicht alle Clips ab und legt Bin + Timeline an – eine Video- und Tonspur pro Kamera. Die Originale bleiben, wo sie sind. Während es läuft, ist das Fenster nicht bedienbar, Fortschritt und Protokoll aktualisieren sich aber.</p>
<h3>Timecode</h3><p><b>Referenz-Uhr:</b> deren Uhrzeit gilt. „Automatisch“ nimmt die Kamera, deren Datum zum Ordnernamen passt. Falsch gestellte Kameras werden korrigiert.<br>
<b>Zeitverschiebung:</b> DJI speichert UTC → Winter +1, Sommer +2. GoPro meist 0.</p>
<h3>Ton-Abgleich</h3><p><b>Treffer-Schärfe:</b> bei windigen/leisen Aufnahmen auf 8–10 senken, bei falschen Treffern erhöhen.<br>
<b>Eindeutigkeit:</b> schützt vor Verwechslungen bei Musik mit gleichmäßigem Beat.<br>
<b>Max. Widerspruch:</b> Treffer, die nicht zu den anderen passen, werden verworfen.<br>
<b>Kapitel-Lücke:</b> nahtlos geteilte Dateien einer Kamera werden automatisch verbunden.</p>
<h3>DaVinci Resolve</h3><p>Ohne „Neues Projekt“ landet alles im offenen Projekt. Mit Haken und Namen wird ein Projekt angelegt (oder geöffnet, falls es den Namen schon gibt).</p>
<h3>Clips ohne Ton-Treffer</h3><p>werden über die Aufnahmezeit platziert (ca. ±1 s) und im Protokoll als „time“ markiert.</p>""",
}
LANG = system_lang()
tr = T[LANG]

# --- Resolve objects: present in the Scripts menu, otherwise (testing from outside) connect
try:
    resolve  # noqa: F821
except NameError:
    resolve = resolve_timeline.connect()
fu = resolve.Fusion()
ui = fu.UIManager
try:
    disp = bmd.UIDispatcher(ui)  # noqa: F821
except NameError:
    import DaVinciResolveScript as _dvr
    disp = _dvr.UIDispatcher(ui)

A1, A2 = "#7c5cff", "#00d4ff"
CSS = f"""
QWidget {{ background:#0f1117; color:#e9ecf5; font-size:13px; }}
QLabel#title {{ font-size:20px; font-weight:700; color:#fff;
  background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {A1},stop:1 {A2}); border-radius:12px; padding:14px 16px; }}
QLabel#sec {{ color:#8b90a3; font-size:11px; font-weight:600; letter-spacing:1px; padding-top:8px; }}
QLabel#prog {{ color:{A2}; font-family:Menlo; }}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ background:#1a1d27; border:1px solid #2a2e3c; border-radius:8px; padding:6px 8px; }}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{ border:1px solid {A1}; }}
QPushButton {{ background:#1f2330; border:1px solid #2f3445; border-radius:9px; padding:8px 14px; }}
QPushButton:hover {{ border:1px solid {A2}; }}
QPushButton#go {{ font-weight:700; font-size:14px; color:#fff; border:0; padding:12px;
  background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {A1},stop:1 {A2}); }}
QPushButton#go:disabled {{ background:#2a2e3c; color:#8b90a3; }}
QPushButton#help {{ border-radius:15px; min-width:30px; max-width:30px; min-height:30px; max-height:30px; padding:0; font-weight:700; }}
QTreeWidget, QTextEdit {{ background:#12141c; border:1px solid #2a2e3c; border-radius:10px; }}
QTextEdit {{ font-family:Menlo; font-size:11px; color:#aeb3c6; }}
"""


def sec(text):
    return ui.Label({"Text": text.upper(), "ObjectName": "sec"})


def field(label, widget):
    return ui.HGroup({"Weight": 0}, [ui.Label({"Text": label, "Weight": 0.45}), widget])


FPS = ["23.976", "24", "25", "29.97", "30", "50", "59.94", "60"]
left = ui.VGroup({"Weight": 1, "Spacing": 8}, [
    sec(tr["source"]),
    ui.HGroup({"Weight": 0}, [ui.LineEdit({"ID": "folder", "PlaceholderText": tr["folderPh"]}),
                              ui.Button({"ID": "pick", "Text": tr["pick"], "Weight": 0})]),
    ui.Tree({"ID": "cams", "HeaderHidden": True, "MinimumSize": [200, 110]}),
    sec(tr["timecode"]),
    field(tr["ref"], ui.ComboBox({"ID": "ref"})),
    field(tr["shift"], ui.DoubleSpinBox({"ID": "shift", "Minimum": -12, "Maximum": 12, "SingleStep": 0.5, "Value": 0})),
    field(tr["fps"], ui.ComboBox({"ID": "fps"})),
    sec(tr["audio"]),
    field(tr["psr"], ui.SpinBox({"ID": "psr", "Minimum": 4, "Maximum": 40, "Value": 12})),
    field(tr["ratio"], ui.DoubleSpinBox({"ID": "ratio", "Minimum": 1, "Maximum": 4, "SingleStep": 0.1, "Value": 1.6})),
    field(tr["overlap"], ui.SpinBox({"ID": "overlap", "Minimum": 2, "Maximum": 60, "Value": 8})),
    field(tr["resid"], ui.SpinBox({"ID": "resid", "Minimum": 10, "Maximum": 200, "Value": 40})),
    field(tr["chain"], ui.DoubleSpinBox({"ID": "chain", "Minimum": 0, "Maximum": 10, "SingleStep": 0.5, "Value": 2.5})),
])
right = ui.VGroup({"Weight": 1, "Spacing": 8}, [
    sec("DaVinci Resolve"),
    ui.CheckBox({"ID": "newProj", "Text": tr["newProj"], "Checked": False}),
    field(tr["project"], ui.LineEdit({"ID": "project", "PlaceholderText": tr["projectPh"]})),
    field(tr["dvFps"], ui.ComboBox({"ID": "dvFps"})),
    field(tr["timeline"], ui.LineEdit({"ID": "timeline", "PlaceholderText": tr["autoPh"]})),
    field(tr["bin"], ui.LineEdit({"ID": "bin", "PlaceholderText": tr["autoPh"]})),
    field(tr["res"], ui.ComboBox({"ID": "res"})),
    ui.CheckBox({"ID": "audio", "Text": tr["useAudio"], "Checked": True}),
    ui.CheckBox({"ID": "names", "Text": tr["names"], "Checked": True}),
    sec(tr["progress"]),
    ui.Label({"ID": "prog", "ObjectName": "prog", "Text": tr["ready"]}),
    ui.TextEdit({"ID": "log", "ReadOnly": True, "MinimumSize": [300, 170]}),
])
win = disp.AddWindow({"ID": "WaveLockWin", "WindowTitle": "WaveLock", "Geometry": [200, 120, 900, 760], "StyleSheet": CSS}, [
    ui.VGroup({"Spacing": 10}, [
        ui.HGroup({"Weight": 0}, [ui.Label({"ID": "title", "ObjectName": "title",
                                            "Text": f"〰  WaveLock  <span style='font-size:12px;font-weight:400'>{tr['sub']}</span>"}),
                                  ui.Button({"ID": "help", "ObjectName": "help", "Text": "?", "Weight": 0})]),
        ui.HGroup({"Spacing": 18}, [left, right]),
        ui.HGroup({"Weight": 0}, [ui.Button({"ID": "go", "ObjectName": "go", "Text": tr["go"]})]),
    ])])
it = win.GetItems()
for f in [tr["fromFile"]] + FPS:
    it["fps"].AddItem(f)
for f in [tr["resDefault"]] + FPS:
    it["dvFps"].AddItem(f)
it["dvFps"].CurrentText = "25"
RES = [tr["resFirst"], tr["resKeep"], "1920x1080", "2560x1440", "3840x2160", "1080x1920"]
for r in RES:
    it["res"].AddItem(r)
it["ref"].AddItem(tr["auto"])

hwin = disp.AddWindow({"ID": "WaveLockHelp", "WindowTitle": tr["helpTitle"], "Geometry": [260, 160, 560, 640], "StyleSheet": CSS},
                      [ui.VGroup([ui.TextEdit({"ID": "htext", "ReadOnly": True, "HTML": HELP[LANG],
                                               "StyleSheet": "font-family:-apple-system; font-size:13px; color:#e9ecf5; padding:10px;"}),
                                  ui.Button({"ID": "hclose", "Text": tr["gotIt"], "Weight": 0})])])
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mxf"}


def log(line):
    it["log"].Append(line)


def prog(pct, text):
    n = int(pct / 5)
    it["prog"].Text = "▰" * n + "▱" * (20 - n) + f"  {pct:3.0f} %  {text}"


def load_cams(path):
    it["cams"].Clear()
    it["ref"].Clear()
    it["ref"].AddItem(tr["auto"])
    root = Path(path)
    if not root.is_dir():
        return
    for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        n = sum(1 for f in d.rglob("*") if f.suffix.lower() in VIDEO_EXT and not f.name.startswith("._"))
        if n:
            row = it["cams"].NewItem()
            row.Text[0] = f"{d.name}   ({n} {tr['clips']})"
            row.CheckState[0] = "Checked"
            row.SetData(0, "UserRole", d.name)
            it["cams"].AddTopLevelItem(row)
            it["ref"].AddItem(d.name)
    if not it["project"].Text:
        it["project"].Text = root.name


def selected_cams():
    out = []
    for i in range(it["cams"].TopLevelItemCount()):
        row = it["cams"].TopLevelItem(i)
        if row.CheckState[0] == "Checked":
            out.append(row.GetData(0, "UserRole"))
    return out


def clean_env():
    """Resolve and app bundles may set PYTHONPATH/PYTHONHOME – the analysis must not inherit them."""
    env = dict(os.environ)
    for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONEXECUTABLE", "__PYVENV_LAUNCHER__",
              "RESOURCEPATH", "EXECUTABLEPATH", "ARGVZERO"):
        env.pop(k, None)
    env["PYTHONPATH"] = str(SRC)
    env["PATH"] = os.pathsep.join(["/opt/homebrew/bin", "/usr/local/bin", env.get("PATH", "")])
    return env


def run_job(folder, cams, opts):
    """Runs synchronously on purpose: Resolve's UI loop does not release the Python
    interpreter, so background threads would stall. The window lives in Resolve and
    still repaints while this runs."""
    try:
        reports = DATA / "reports"
        reports.mkdir(parents=True, exist_ok=True)
        cmd = [str(PY), "-u", "-m", "wavelock.engine", folder, "--report-dir", str(reports),
               "--cache", str(DATA / "cache"), "--cameras", ",".join(cams), "--tc-shift", str(opts["tcShift"]),
               "--min-psr", str(opts["psr"]), "--min-ratio", str(opts["ratio"]), "--min-overlap", str(opts["overlap"]),
               "--max-residual", str(opts["resid"] / 1000), "--chain-tol", str(opts["chain"])]
        if opts["ref"] != tr["auto"]:
            cmd += ["--ref-camera", opts["ref"]]
        if opts["fps"] != tr["fromFile"]:
            cmd += ["--fps", opts["fps"]]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=clean_env(),
                             text=True, encoding="utf-8", errors="replace", bufsize=1)
        hits, report = 0, None
        for line in p.stdout:
            line = line.rstrip("\n")
            s = line.strip()
            if s.startswith("[") and "/" in s.split("]")[0]:
                k, n = s[1:].split("]")[0].split("/")
                prog(int(k) / int(n) * 55, f"{tr['reading']} {k}/{n}")
                continue
            if s.startswith("Match:"):
                hits += 1
                prog(70, f"{hits} {tr['matches']}")
                continue
            if s.startswith("Report: "):
                report = s[8:]
            log(line)
        if p.wait() != 0 or not report:
            raise RuntimeError(tr["failed"])
        prog(90, tr["building"])
        res = opts["res"]
        o = {"report": report, "root": folder, "tcShift": opts["tcShift"], "newProject": opts["newProj"],
             "project": opts["project"], "fps": opts["dvFps"] if opts["dvFps"] != tr["resDefault"] else "auto",
             "timeline": opts["timeline"], "bin": opts["bin"],
             "resolution": "auto" if res == tr["resFirst"] else ("" if res == tr["resKeep"] else res),
             "audio": opts["audio"], "nameTracks": opts["names"]}
        proj, tl = resolve_timeline.build_timeline(resolve, o, say=log)
        prog(100, tr["done"].format(tl=tl, p=proj))
    except Exception as e:  # noqa
        prog(0, tr["error"])
        log(f"ERROR: {e}")
    finally:
        it["go"].Enabled = True
        if AUTOTEST:
            print("PROG:", it["prog"].Text)
            print("LOG:", it["log"].PlainText[-500:])


def on_go(ev):
    folder = it["folder"].Text.strip()
    if not PY:
        log(tr["noEnv"])
        return
    if not Path(folder).is_dir():
        log(tr["noFolder"])
        return
    cams = selected_cams()
    if not cams:
        log(tr["noCams"])
        return
    opts = {"tcShift": it["shift"].Value, "psr": it["psr"].Value, "ratio": it["ratio"].Value,
            "overlap": it["overlap"].Value, "resid": it["resid"].Value, "chain": it["chain"].Value,
            "ref": it["ref"].CurrentText, "fps": it["fps"].CurrentText, "newProj": it["newProj"].Checked,
            "project": it["project"].Text.strip(), "dvFps": it["dvFps"].CurrentText, "timeline": it["timeline"].Text.strip(),
            "bin": it["bin"].Text.strip(), "res": it["res"].CurrentText, "audio": it["audio"].Checked, "names": it["names"].Checked}
    if opts["newProj"] and not opts["project"]:
        log(tr["needProject"])
        return
    it["go"].Enabled = False
    it["log"].PlainText = ""
    prog(1, "…")
    run_job(folder, cams, opts)


def on_pick(ev):
    path = fu.RequestDir(it["folder"].Text or str(Path.home()))
    if path:
        it["folder"].Text = path.rstrip("/\\")
        load_cams(it["folder"].Text)


win.On.go.Clicked = on_go
win.On.pick.Clicked = on_pick
win.On.folder.EditingFinished = lambda ev: load_cams(it["folder"].Text.strip())
win.On.help.Clicked = lambda ev: hwin.Show()
win.On.WaveLockWin.Close = lambda ev: (hwin.Hide(), disp.ExitLoop())
hwin.On.hclose.Clicked = lambda ev: hwin.Hide()
hwin.On.WaveLockHelp.Close = lambda ev: hwin.Hide()

# WAVELOCK_AUTOTEST=/path/to/demo runs one sync without clicks (used for testing from outside Resolve)
AUTOTEST = os.environ.get("WAVELOCK_AUTOTEST")
win.Show()
if AUTOTEST:
    it["folder"].Text = AUTOTEST
    load_cams(AUTOTEST)
    it["newProj"].Checked = True
    it["project"].Text = os.environ.get("WAVELOCK_TEST_PROJECT", "WaveLock Demo")
    on_go(None)
    win.Hide()
else:
    disp.RunLoop()
    win.Hide()
