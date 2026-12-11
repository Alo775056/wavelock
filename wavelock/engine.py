#!/usr/bin/env python3
"""
WaveLock engine – syncs many camera clips by their audio and writes timecode.

Pipeline:
  1. Find all videos in a shoot folder (one sub folder per camera), read metadata.
  2. Extract audio (mono, 8 kHz) and compute an onset curve (200 Hz).
  3. Coarse match every clip pair on the onset curves (FFT cross-correlation),
     then refine on raw audio (~0.1 ms).
  4. Link seamless file chapters of the same camera (DJI/GoPro split long takes).
  5. Solve all pair offsets globally (weighted least squares), drop outliers.
  6. Clips without a usable audio match are placed by recording time,
     corrected by the clock offset learned for their camera.
  7. Write a report (CSV/JSON) and optionally copies with embedded timecode.

CLI:
  python -m wavelock.engine /path/to/shoot
  python -m wavelock.engine /path/to/shoot --write /path/to/output
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mxf"}
SR = 8000            # sample rate for raw audio matching
HOP = 40             # samples per onset frame -> 200 Hz
FEAT_SR = SR / HOP

# Method codes written to the report (UIs translate them)
AUDIO, CHAIN, TIME, TIME_UNCORRECTED = "audio", "chain", "time", "time_uncorrected"


class Cancelled(Exception):
    pass


# ----------------------------------------------------------------- helpers ---


def parse_fps(s: str) -> float:
    if not s or s == "0/0":
        return 0.0
    if "/" in s:
        n, d = s.split("/")
        return float(n) / float(d) if float(d) else 0.0
    return float(s)


def parse_time(s: Optional[str]) -> Optional[datetime]:
    """creation_time is read without time zone on purpose: many cameras write
    local time with a 'Z'. Differences between cameras are learned later as a
    per-camera clock offset."""
    if not s:
        return None
    s = s.strip().replace("Z", "").replace("T", " ").split("+")[0]
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def find_videos(root: Path) -> List[Path]:
    return sorted(p for p in root.rglob("*")
                  if p.is_file() and p.suffix.lower() in VIDEO_EXT and not p.name.startswith("._"))


def list_cameras(root: Path) -> List[Tuple[str, int]]:
    """Camera = first-level sub folder that contains videos."""
    out = []
    for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        n = len(find_videos(d))
        if n:
            out.append((d.name, n))
    return out


class Clip:
    def __init__(self, path: Path, root: Path):
        self.path = path
        self.rel = path.relative_to(root).as_posix()
        parts = path.relative_to(root).parts
        self.camera = parts[0] if len(parts) > 1 else "?"
        self.duration = 0.0
        self.fps = 0.0
        self.has_audio = False
        self.meta_start: Optional[datetime] = None
        self.meta_source = ""
        self.audio: Optional[np.ndarray] = None
        self.feat: Optional[np.ndarray] = None
        self.start: Optional[datetime] = None
        self.method = ""
        self.placed_by_time = False
        self.group = -1
        self.timecode = ""

    def probe(self) -> None:
        out = json.loads(subprocess.run(
            ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(self.path)],
            check=True, capture_output=True, text=True).stdout)
        fmt = out.get("format", {})
        self.duration = float(fmt.get("duration", 0) or 0)
        ct = (fmt.get("tags") or {}).get("creation_time")
        for st in out.get("streams", []):
            if st.get("codec_type") == "video" and not self.fps:
                self.fps = parse_fps(st.get("r_frame_rate", "")) or parse_fps(st.get("avg_frame_rate", ""))
                ct = ct or (st.get("tags") or {}).get("creation_time")
            if st.get("codec_type") == "audio":
                self.has_audio = True
        t = parse_time(ct)
        if t:
            self.meta_start, self.meta_source = t, "creation_time"
        else:  # fallback: modification time = end of recording
            mt = datetime.fromtimestamp(self.path.stat().st_mtime)
            self.meta_start, self.meta_source = mt - timedelta(seconds=self.duration), "mtime"

    def load_audio(self, cache: Path) -> None:
        if not self.has_audio:
            return
        st = self.path.stat()
        key = hashlib.sha1(f"{self.path}|{st.st_size}|{st.st_mtime}|{SR}".encode()).hexdigest()[:16]
        f = cache / f"{key}.npy"
        if not f.exists():
            raw = subprocess.run(
                ["ffmpeg", "-v", "error", "-i", str(self.path), "-map", "0:a:0", "-vn",
                 "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
            np.save(f, np.frombuffer(raw, dtype=np.float32))
        self.audio = np.load(f, mmap_mode="r")
        if len(self.audio) < SR * 2 or float(np.abs(self.audio[: SR * 60]).max(initial=0)) < 1e-5:
            self.audio = None  # too short or silent
            return
        self.feat = onset_feature(self.audio)


def onset_feature(x: np.ndarray) -> np.ndarray:
    """Spectral-flux-like onset curve in 4 bands at 200 Hz.
    Robust against level, EQ and microphone differences."""
    n = len(x) // HOP
    x = np.asarray(x[: n * HOP], dtype=np.float32)
    out = np.zeros(n, dtype=np.float32)
    for lo, hi in [(80, 400), (400, 1200), (1200, 3000), (3000, 3900)]:
        sos = signal.butter(4, [lo, hi], btype="band", fs=SR, output="sos")
        y = signal.sosfilt(sos, x).astype(np.float32)
        e = np.log1p(1e4 * (y.reshape(n, HOP) ** 2).mean(axis=1))
        d = np.diff(e, prepend=e[0])
        d[d < 0] = 0
        d -= uniform_filter1d(d, 41)
        out += d
    out -= out.mean()
    sd = out.std()
    return out / sd if sd > 0 else out


# ---------------------------------------------------------------- matching ---


class Edge:
    """start_j - start_i = offset (seconds)."""

    def __init__(self, i, j, offset, psr, ratio, overlap, drift_ms=None, chain=False):
        self.i, self.j, self.offset = i, j, offset
        self.psr, self.ratio, self.overlap, self.drift_ms = psr, ratio, overlap, drift_ms
        self.chain = chain
        self.used = True
        self.residual = 0.0


def coarse_match(a: np.ndarray, b: np.ndarray, min_overlap: float):
    """Returns (lag_s, psr, ratio) with start_b - start_a = lag_s."""
    corr = signal.correlate(a, b, mode="full", method="fft")
    lags = signal.correlation_lags(len(a), len(b), mode="full")
    ov = np.minimum(len(a), lags + len(b)) - np.maximum(0, lags)
    valid = ov >= min_overlap * FEAT_SR
    if valid.sum() < 10:
        return None
    c = np.where(valid, corr / np.sqrt(np.maximum(ov, 1)), np.nan)
    k = int(np.nanargmax(c))
    peak = c[k]
    excl = int(0.5 * FEAT_SR)
    rest = c.copy()
    rest[max(0, k - excl): k + excl + 1] = np.nan
    if np.all(np.isnan(rest)):
        return None
    mu, sd, second = np.nanmean(rest), np.nanstd(rest), np.nanmax(rest)
    psr = (peak - mu) / sd if sd > 0 else 0.0
    ratio = (peak - mu) / (second - mu) if second > mu else 99.0
    return lags[k] / FEAT_SR, float(psr), float(ratio)


def fine_match(a: np.ndarray, b: np.ndarray, coarse_lag: float, t_center_a: float,
               seg: float = 20.0, margin: float = 0.08) -> Optional[float]:
    """Refines the lag on raw audio around t_center_a with GCC-PHAT."""
    m, L = int(margin * SR), int(seg * SR)
    sa = int(t_center_a * SR) - L // 2
    sb = sa - int(round(coarse_lag * SR))
    if sa - m < 0 or sb < 0 or sa + L + m > len(a) or sb + L > len(b):
        return None
    xa = np.asarray(a[sa - m: sa + L + m], dtype=np.float64)
    xb = np.asarray(b[sb: sb + L], dtype=np.float64)
    if xa.std() < 1e-6 or xb.std() < 1e-6:
        return None
    nfft = 1 << int(np.ceil(np.log2(len(xa) + len(xb))))
    R = np.fft.rfft(xa, nfft) * np.conj(np.fft.rfft(xb, nfft))
    R /= np.abs(R) + 1e-12
    cc = np.fft.irfft(R, nfft)[: 2 * m + 1]
    k = int(np.argmax(cc))
    if 0 < k < len(cc) - 1:  # parabolic interpolation
        y0, y1, y2 = cc[k - 1], cc[k], cc[k + 1]
        den = y0 - 2 * y1 + y2
        k = k + (0.5 * (y0 - y2) / den if den != 0 else 0)
    return ((sa - m + k) - sb) / SR


def match_pair(ci: Clip, cj: Clip, opt) -> Optional[Edge]:
    res = coarse_match(ci.feat, cj.feat, opt.min_overlap)
    if res is None:
        return None
    lag, psr, ratio = res
    if psr < opt.min_psr or ratio < opt.min_ratio:
        return None
    a, b = ci.audio, cj.audio
    t0, t1 = max(0.0, lag), min(len(a) / SR, lag + len(b) / SR)
    overlap = t1 - t0
    mid = fine_match(a, b, lag, (t0 + t1) / 2, seg=min(20.0, max(2.0, overlap * 0.5)))
    offset = mid if mid is not None and abs(mid - lag) < 0.06 else lag
    drift = None
    if overlap > opt.drift_check_min * 60:
        early, late = fine_match(a, b, offset, t0 + 30), fine_match(a, b, offset, t1 - 30)
        if early is not None and late is not None:
            drift = (late - early) * 1000.0
    return Edge(None, None, offset, psr, ratio, overlap, drift)


def solve_group(nodes: List[int], edges: List[Edge]) -> Dict[int, float]:
    """Weighted least squares: x_j - x_i = offset; x_ref = 0."""
    idx = {n: k for k, n in enumerate(nodes)}
    rows, rhs, w = [], [], []
    for e in edges:
        r = np.zeros(len(nodes))
        r[idx[e.j]], r[idx[e.i]] = 1, -1
        rows.append(r)
        rhs.append(e.offset)
        w.append(np.sqrt(min(e.psr, 50)))
    anchor = np.zeros(len(nodes))
    anchor[0] = 1e3
    rows.append(anchor)
    rhs.append(0)
    w.append(1)
    A = np.array(rows) * np.array(w)[:, None]
    x, *_ = np.linalg.lstsq(A, np.array(rhs) * np.array(w), rcond=None)
    return {n: float(x[idx[n]]) for n in nodes}


def components(n: int, edges: List[Edge]) -> List[List[int]]:
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for e in edges:
        if e.used:
            parent[find(e.i)] = find(e.j)
    groups: Dict[int, List[int]] = {}
    for k in range(n):
        groups.setdefault(find(k), []).append(k)
    return sorted(groups.values(), key=len, reverse=True)


# --------------------------------------------------------------- timecode ---


def to_timecode(t: datetime, fps: float) -> str:
    """Time of day -> non-drop-frame timecode (nominal fps, e.g. 29.97 -> 30)."""
    nominal = int(round(fps)) or 25
    secs = t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6
    frames = int(round(secs * fps)) % (24 * 3600 * nominal)
    s = frames // nominal
    return f"{s // 3600:02d}:{(s // 60) % 60:02d}:{s % 60:02d}:{frames % nominal:02d}"


def write_copy(c: Clip, out_root: Path) -> Path:
    dst = (out_root / c.rel).with_suffix(".mov")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(c.path), "-map", "0:v:0", "-map", "0:a?",
                    "-c", "copy", "-map_metadata", "0", "-timecode", c.timecode, str(dst)], check=True)
    return dst


def fmt_offset(off: float) -> str:
    sign, a = ("-" if off < 0 else "+"), abs(off)
    d, rem = divmod(a, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    return sign + (f"{int(d)} days " if d else "") + f"{int(h):02d}:{int(m):02d}:{s:05.2f}"


# -------------------------------------------------------------------- run ---


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Sync camera clips by audio and set timecode.")
    ap.add_argument("folder", type=Path, help="shoot folder (one sub folder per camera)")
    ap.add_argument("--write", type=Path, metavar="DIR", help="write copies with timecode here (originals stay untouched)")
    ap.add_argument("--cameras", help="only these camera folders, comma separated")
    ap.add_argument("--ref-camera", help="camera whose clock defines the timecode")
    ap.add_argument("--fps", type=float, help="force frame rate (default: from file)")
    ap.add_argument("--tc-shift", type=float, default=0.0, help="hours added to the timecode, e.g. 1 for UTC -> CET")
    ap.add_argument("--min-psr", type=float, default=12.0, help="minimum peak sharpness for an audio match")
    ap.add_argument("--min-ratio", type=float, default=1.6, help="minimum ratio best/second-best peak")
    ap.add_argument("--min-overlap", type=float, default=8.0, help="minimum overlap in seconds")
    ap.add_argument("--max-residual", type=float, default=0.040, help="max contradiction in s before a pair is dropped")
    ap.add_argument("--chain-tol", type=float, default=2.5, help="max gap (s) to link file chapters of one camera")
    ap.add_argument("--drift-check-min", type=float, default=10.0, help="measure drift from this overlap (minutes)")
    ap.add_argument("--cache", type=Path, help="cache folder for extracted audio (default: ./.wavelock_cache)")
    ap.add_argument("--report-dir", type=Path, default=Path.cwd(), help="folder for the report (default: current folder)")
    return ap


def run(argv: List[str], log: Callable[[str], None] = print,
        progress: Callable[[str, int, int], None] = lambda phase, done, total: None,
        cancelled: Callable[[], bool] = lambda: False) -> Path:
    """Runs the full pipeline. Returns the path of the CSV report."""
    opt = build_parser().parse_args(argv)

    def check():
        if cancelled():
            raise Cancelled()

    root = opt.folder.resolve()
    files = find_videos(root)
    if opt.write:
        out_res = opt.write.resolve()
        files = [p for p in files if out_res not in p.parents]
    if opt.cameras:
        keep = {c.strip() for c in opt.cameras.split(",")}
        files = [p for p in files if p.relative_to(root).parts[0] in keep]
    if not files:
        raise SystemExit("No video files found.")
    cache = (opt.cache or Path.cwd() / ".wavelock_cache").resolve()
    cache.mkdir(parents=True, exist_ok=True)

    clips = [Clip(p, root) for p in files]
    log(f"{len(clips)} clips found. Reading metadata and audio ...")
    for k, c in enumerate(clips, 1):
        check()
        c.probe()
        if opt.fps:
            c.fps = opt.fps
        try:
            c.load_audio(cache)
        except subprocess.CalledProcessError:
            c.audio = None
        progress("read", k, len(clips))
        log(f"  [{k}/{len(clips)}] {c.rel}  {c.duration:.1f}s  {c.fps:.3f}fps  "
            f"{'audio' if c.feat is not None else 'no audio'}  {c.meta_start} ({c.meta_source})")

    # --- audio pairs
    au = [k for k, c in enumerate(clips) if c.feat is not None]
    edges: List[Edge] = []
    pairs = [(au[x], au[y]) for x in range(len(au)) for y in range(x + 1, len(au))
             if not (clips[au[x]].camera == clips[au[y]].camera != "?")]  # one camera can't record twice at once
    log(f"Matching {len(pairs)} pairs ...")
    for n, (i, j) in enumerate(pairs, 1):
        check()
        e = match_pair(clips[i], clips[j], opt)
        if e:
            e.i, e.j = i, j
            edges.append(e)
            log(f"  Match: {clips[i].rel} <-> {clips[j].rel}  d={e.offset:+.4f}s  psr={e.psr:.1f}  ratio={e.ratio:.2f}"
                + (f"  drift={e.drift_ms:+.1f}ms" if e.drift_ms is not None else ""))
        progress("match", n, len(pairs))

    # --- file chapters: same camera, next file starts where the previous ended.
    # Weak weight so that audio matches win.
    by_cam: Dict[str, List[int]] = {}
    for k, c in enumerate(clips):
        if c.camera != "?":
            by_cam.setdefault(c.camera, []).append(k)
    for ks in by_cam.values():
        ks.sort(key=lambda k: clips[k].meta_start)
        for k1, k2 in zip(ks, ks[1:]):
            gap = (clips[k2].meta_start - clips[k1].meta_start).total_seconds() - clips[k1].duration
            if abs(gap) <= opt.chain_tol:
                edges.append(Edge(k1, k2, clips[k1].duration, 1.0, 0.0, 0.0, chain=True))
                log(f"  Chapter: {clips[k1].rel} -> {Path(clips[k2].rel).name}  (gap by metadata {gap:+.1f}s)")

    # --- global solve, drop contradicting audio pairs
    while True:
        groups = components(len(clips), edges)
        worst, worst_res = None, 0.0
        sol: Dict[int, float] = {}
        for g in groups:
            ge = [e for e in edges if e.used and e.i in g]
            if not ge:
                sol[g[0]] = 0.0
                continue
            sol.update(solve_group(g, ge))
            for e in ge:
                e.residual = (sol[e.j] - sol[e.i]) - e.offset
                if not e.chain and abs(e.residual) > worst_res:
                    worst, worst_res = e, abs(e.residual)
        if worst is not None and worst_res > opt.max_residual:
            worst.used = False
            log(f"  Dropping contradicting pair {clips[worst.i].rel} <-> {clips[worst.j].rel} "
                f"({worst_res * 1000:.0f} ms)")
            continue
        break

    # --- absolute time: reference group = largest connected group
    groups = components(len(clips), edges)
    ref = groups[0]
    epoch = min(c.meta_start for c in clips)

    def meta_s(k):
        return (clips[k].meta_start - epoch).total_seconds()

    # Reference clock: --ref-camera, else the camera whose date matches a date in
    # the folder name (e.g. 2026-01-15), else the camera with the most footage.
    dur_by_cam: Dict[str, float] = {}
    for k in ref:
        dur_by_cam[clips[k].camera] = dur_by_cam.get(clips[k].camera, 0) + clips[k].duration
    score = dict(dur_by_cam)
    mdate = re.search(r"(\d{4})[-_.]?(\d{2})[-_.]?(\d{2})", root.name)
    if mdate:
        want = "-".join(mdate.groups())
        for k in ref:
            if clips[k].meta_start.strftime("%Y-%m-%d") == want:
                score[clips[k].camera] += 1e9
    ref_cam = opt.ref_camera if opt.ref_camera in dur_by_cam else max(score, key=score.get)
    if opt.ref_camera and opt.ref_camera != ref_cam:
        log(f"  Reference camera '{opt.ref_camera}' is not in the main group, using '{ref_cam}'.")
    C_ref = float(np.median([meta_s(k) - sol[k] for k in ref if clips[k].camera == ref_cam]))
    abs_s: Dict[int, float] = {k: sol[k] + C_ref for k in ref}
    cam_off: Dict[str, float] = {}
    for cam in {clips[k].camera for k in ref}:
        cam_off[cam] = float(np.median([abs_s[k] - meta_s(k) for k in ref if clips[k].camera == cam]))
    for gi, g in enumerate(groups):
        for k in g:
            clips[k].group = gi
        if g is ref:
            continue
        C = float(np.median([meta_s(k) + cam_off.get(clips[k].camera, 0.0) - sol[k] for k in g]))
        for k in g:
            abs_s[k] = sol[k] + C

    audio_nodes = {n for e in edges if e.used and not e.chain for n in (e.i, e.j)}
    for k, c in enumerate(clips):
        c.start = epoch + timedelta(seconds=abs_s[k])
        if len(groups[c.group]) > 1:
            c.method = AUDIO if k in audio_nodes else CHAIN
            c.placed_by_time = not (c.group == 0 and len(ref) > 1)
        else:
            c.method = TIME if c.camera in cam_off else TIME_UNCORRECTED
            c.placed_by_time = True
        c.timecode = to_timecode(c.start + timedelta(hours=opt.tc_shift), c.fps or 25)

    # --- report
    order = sorted(range(len(clips)), key=lambda k: clips[k].start)
    t0 = clips[order[0]].start
    log("")
    log(f"{'Clip':<44} {'Camera':<12} {'Start (+s)':>11} {'Dur':>8}  {'Timecode':<12} Method")
    log("-" * 104)
    for k in order:
        c = clips[k]
        log(f"{c.rel[-44:]:<44} {c.camera[:12]:<12} {(c.start - t0).total_seconds():11.3f} "
            f"{c.duration:8.1f}  {c.timecode:<12} {c.method}{' (group placed by time)' if c.placed_by_time and c.method in (AUDIO, CHAIN) else ''}")
    aedges = [e for e in edges if not e.chain]
    used = [e for e in aedges if e.used]
    log("")
    log(f"Audio pairs: {len(used)} used, {len(aedges) - len(used)} dropped, {len(edges) - len(aedges)} chapter links. "
        f"Groups: {len(groups)} (group 0 = {len(ref)} clips).")
    if used:
        r = np.array([abs(e.residual) for e in used]) * 1000
        log(f"Residual: median {np.median(r):.1f} ms, max {r.max():.1f} ms.")
    log(f"Clock offset per camera (reference clock: {ref_cam}):")
    for cam, off in sorted(cam_off.items()):
        log(f"  {cam:<20} {fmt_offset(off)}")
    for e in used:
        if e.drift_ms is None:
            continue
        frames = abs(e.drift_ms) / 1000 * (clips[e.i].fps or 25)
        log(f"Drift {clips[e.i].rel} <-> {clips[e.j].rel}: {e.drift_ms:+.1f} ms over {e.overlap / 60:.1f} min "
            f"({frames:.2f} frames){'  <-- WARNING: > 1 frame' if frames > 1 else ''}")

    rdir = opt.report_dir.resolve()
    rdir.mkdir(parents=True, exist_ok=True)
    report = rdir / f"wavelock_report_{root.name}.csv"
    with open(report, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["clip", "camera", "start", "offset_s", "duration_s", "fps", "timecode",
                    "method", "placed_by_time", "group", "meta_start", "meta_source"])
        for k in order:
            c = clips[k]
            w.writerow([c.rel, c.camera, c.start.isoformat(timespec="milliseconds"),
                        f"{(c.start - t0).total_seconds():.4f}", f"{c.duration:.3f}", f"{c.fps:.3f}",
                        c.timecode, c.method, int(c.placed_by_time), c.group, c.meta_start.isoformat(), c.meta_source])
    with open(rdir / f"wavelock_pairs_{root.name}.json", "w", encoding="utf-8") as f:
        json.dump([{"chain": e.chain, "a": clips[e.i].rel, "b": clips[e.j].rel, "offset_s": e.offset,
                    "psr": e.psr, "ratio": e.ratio, "overlap_s": e.overlap, "drift_ms": e.drift_ms,
                    "used": e.used, "residual_ms": e.residual * 1000} for e in edges], f, indent=1)
    log(f"Report: {report}")

    if opt.write:
        out = opt.write.resolve()
        log(f"Writing copies with timecode to {out} ...")
        for n, k in enumerate(order, 1):
            check()
            dst = write_copy(clips[k], out)
            progress("write", n, len(order))
            log(f"  {dst.relative_to(out)}  TC {clips[k].timecode}")
    return report


def main() -> None:
    try:
        run(sys.argv[1:], log=lambda s: print(s, flush=True))
    except Cancelled:
        sys.exit(130)


if __name__ == "__main__":
    main()
