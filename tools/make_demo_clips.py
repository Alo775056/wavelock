#!/usr/bin/env python3
"""Creates synthetic demo clips from four "cameras" with known ground truth.

Usage: python tools/make_demo_clips.py [output_folder]
Writes truth.json next to the clips. Needs ffmpeg.
"""
import json
import subprocess
import sys
import wave
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy import signal

FS, DUR = 48000, 300
T0 = datetime(2026, 1, 15, 14, 30, 0)
# (camera, file, start, end, clock error s, drift ppm, audio: ok / wind / silent)
CLIPS = [
    ("CamA", "CAM_A_0001.MP4", 0, 120, 0.0, 0, "ok"),
    ("CamA", "CAM_A_0002.MP4", 120, 300, 0.0, 0, "ok"),        # seamless chapter
    ("CamB", "CAM_B_0001.MP4", 10, 200, 3600.0, 40, "ok"),     # wrong time zone + drift
    ("CamB", "CAM_B_0002.MP4", 210, 295, 3600.0, 0, "ok"),
    ("CamC", "CAM_C_0001.MP4", 40, 90, 7.3, 0, "wind"),        # no usable audio
    ("CamC", "CAM_C_0002.MP4", 150, 290, 7.3, 0, "ok"),
    ("CamC", "CAM_C_0003.MP4", 95, 140, 7.3, 0, "ok"),
    ("CamD", "CAM_D_0001.MP4", 250, 280, -2.0, 0, "silent"),   # silent, unknown clock
]


def source(rng):
    """Speech/noise-like bursts."""
    src = np.zeros(DUR * FS, dtype=np.float32)
    t = 0.0
    while t < DUR - 1:
        L = rng.uniform(0.05, 0.6)
        n, s = int(L * FS), int(t * FS)
        lo = rng.uniform(150, 1500)
        sos = signal.butter(2, [lo, lo * rng.uniform(1.5, 4)], btype="band", fs=FS, output="sos")
        src[s:s + n] += (signal.sosfilt(sos, rng.standard_normal(n)) * np.hanning(n) * rng.uniform(0.1, 1)).astype(np.float32)
        t += L + rng.exponential(0.25)
    src += 0.01 * rng.standard_normal(len(src)).astype(np.float32)
    return src / (np.abs(src).max() * 1.2)


def main(out: Path):
    rng = np.random.default_rng(1)
    src = source(rng)
    truth = {}
    for cam, name, a, b, clk, ppm, kind in CLIPS:
        seg = src[int(a * FS):int(b * FS)].copy()
        if ppm:
            seg = signal.resample(seg, int(len(seg) * (1 + ppm * 1e-6))).astype(np.float32)
        if kind == "ok":  # other mic colour, own noise
            sos = signal.butter(2, rng.uniform(2500, 7000), fs=FS, output="sos")
            seg = signal.sosfilt(sos, seg).astype(np.float32) * rng.uniform(0.4, 1.0)
            seg += 0.02 * rng.standard_normal(len(seg)).astype(np.float32)
        elif kind == "wind":
            sos = signal.butter(2, 300, fs=FS, output="sos")
            seg = 0.3 * signal.sosfilt(sos, rng.standard_normal(len(seg))).astype(np.float32)
        else:
            seg[:] = 0
        d = out / cam
        d.mkdir(parents=True, exist_ok=True)
        wav = d / (name + ".wav")
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(FS)
            w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
        ct = (T0 + timedelta(seconds=a + clk)).strftime("%Y-%m-%dT%H:%M:%S.000000Z")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size=160x90:rate=25:duration={b - a}",
                        "-i", str(wav), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        "-shortest", "-metadata", f"creation_time={ct}", str(d / name)], check=True)
        wav.unlink()
        truth[f"{cam}/{name}"] = {"true_start_s": a, "audio": kind}
        print("created", cam, name)
    (out / "truth.json").write_text(json.dumps(truth, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "demo_shoot"))
