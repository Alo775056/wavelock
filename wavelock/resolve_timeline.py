#!/usr/bin/env python3
"""Builds a synced timeline in DaVinci Resolve from a WaveLock report.

Library:  build_timeline(resolve, options, say=print)
CLI:      python -m wavelock.resolve_timeline job.json
The CLI connects from outside Resolve and needs Preferences > System > General >
"External scripting using" = Local. The Resolve plugin uses build_timeline() directly.
"""
import csv
import json
import os
import sys
from datetime import datetime, timedelta

MODULES = {
    "darwin": "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules",
    "win32": os.path.expandvars(r"%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules"),
}
LIBS = {
    "darwin": "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so",
    "win32": r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll",
}


def connect():
    os.environ.setdefault("RESOLVE_SCRIPT_LIB", LIBS.get(sys.platform, ""))
    sys.path.append(MODULES.get(sys.platform, ""))
    try:
        import DaVinciResolveScript as dvr
    except ImportError:
        raise RuntimeError("Resolve scripting module not found. Is DaVinci Resolve installed?")
    r = dvr.scriptapp("Resolve")
    if not r:
        raise RuntimeError("No connection to Resolve. Is Resolve running and is Preferences > System > "
                           "General > 'External scripting using' set to 'Local'?")
    return r


def tc(frames: int, fps: float) -> str:
    n = int(round(fps))
    s, f = divmod(frames, n)
    return f"{s // 3600 % 24:02d}:{s // 60 % 60:02d}:{s % 60:02d}:{f:02d}"


def build_timeline(resolve, o, say=print):
    """Creates a bin and a synced timeline (one video + audio track per camera).
    o keys: report, root, tcShift, newProject, project, fps, timeline, bin,
    resolution ('auto' | '' | 'WxH'), audio, nameTracks.
    Returns (project name, timeline name)."""
    with open(o["report"], encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise RuntimeError("Report is empty.")
    shift = timedelta(hours=float(o.get("tcShift") or 0))
    for r in rows:
        r["t"] = datetime.fromisoformat(r["start"]) + shift
        r["path"] = os.path.join(o["root"], *r["clip"].split("/"))

    pm = resolve.GetProjectManager()
    name = (o.get("project") or "").strip()
    if o.get("newProject") and name:
        pm.SaveProject()  # save the open project before switching
        project = pm.CreateProject(name)
        if project:
            say(f"Created project '{name}'")
            if o.get("fps") not in (None, "", "auto"):
                project.SetSetting("timelineFrameRate", str(o["fps"]))
        else:
            project = pm.LoadProject(name)
            if not project:
                raise RuntimeError(f"Project '{name}' could neither be created nor opened.")
            say(f"Project '{name}' exists – adding to it")
    else:
        project = pm.GetCurrentProject()
        say(f"Using current project '{project.GetName()}'")
    fps = float(project.GetSetting("timelineFrameRate"))

    mp = project.GetMediaPool()
    root = mp.GetRootFolder()
    bin_name = o.get("bin") or ("WaveLock " + os.path.basename(o["root"]))
    binf = next((f for f in root.GetSubFolderList() if f.GetName() == bin_name), None) or mp.AddSubFolder(root, bin_name)
    mp.SetCurrentFolder(binf)
    have = {c.GetClipProperty("File Path") for c in binf.GetClipList()}
    todo = [r["path"] for r in rows if r["path"] not in have]
    if todo:
        say(f"Importing {len(todo)} clips ...")
        mp.ImportMedia(todo)
    clips = {c.GetClipProperty("File Path"): c for c in binf.GetClipList()}
    missing = [r["clip"] for r in rows if r["path"] not in clips]
    if missing:
        say(f"Warning: {len(missing)} clips not imported, e.g. {missing[0]}")

    res = o.get("resolution", "auto")
    if res == "auto" and clips:
        res = next(iter(clips.values())).GetClipProperty("Resolution") or ""
    if "x" in res:
        w, h = res.split("x")[:2]
        if w.isdigit() and h.isdigit():
            project.SetSetting("timelineResolutionWidth", w)
            project.SetSetting("timelineResolutionHeight", h)

    existing = {project.GetTimelineByIndex(i + 1).GetName() for i in range(project.GetTimelineCount())}
    tl_name = base_name = o.get("timeline") or f"{os.path.basename(o['root'])} sync"
    k = 2
    while tl_name in existing:
        tl_name, k = f"{base_name} ({k})", k + 1
    tl = mp.CreateEmptyTimeline(tl_name)
    if not tl:
        raise RuntimeError("Could not create the timeline.")
    project.SetCurrentTimeline(tl)

    t0 = min(r["t"] for r in rows).replace(second=0, microsecond=0)
    midnight = t0.replace(hour=0, minute=0)
    tl.SetStartTimecode(tc(int(round((t0 - midnight).total_seconds() * fps)), fps))

    cams = sorted({r["camera"] for r in rows}, key=lambda c: (c == "?", c))
    tracks = {c: i + 1 for i, c in enumerate(cams)}
    while tl.GetTrackCount("video") < len(cams):
        tl.AddTrack("video")
    while tl.GetTrackCount("audio") < len(cams):
        tl.AddTrack("audio", "stereo")
    if o.get("nameTracks", True):
        for c, i in tracks.items():
            tl.SetTrackName("video", i, c)
            tl.SetTrackName("audio", i, c)

    base = tl.GetStartFrame()
    infos = []
    for r in rows:
        c = clips.get(r["path"])
        if not c:
            continue
        n = int(c.GetClipProperty("Frames") or 0)
        rec = base + int(round((r["t"] - t0).total_seconds() * fps))
        for mt in ((1, 2) if o.get("audio", True) else (1,)):
            infos.append({"mediaPoolItem": c, "startFrame": 0, "endFrame": max(0, n - 1),
                          "mediaType": mt, "trackIndex": tracks[r["camera"]], "recordFrame": rec})
    items = mp.AppendToTimeline(infos) or []
    say(f"Timeline '{tl_name}': placed {len(items)} of {len(infos)} items, start {tl.GetStartTimecode()}")
    resolve.OpenPage("edit")
    project_name = project.GetName()
    pm.SaveProject()
    return project_name, tl_name


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        o = json.load(f)
    try:
        resolve = connect()
        print(f"Connected to DaVinci Resolve {resolve.GetVersionString()}", flush=True)
        proj, tl = build_timeline(resolve, o, say=lambda s: print(s, flush=True))
        print(f"DONE|{proj}|{tl}", flush=True)
    except RuntimeError as e:
        print("ERROR: " + str(e), flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
