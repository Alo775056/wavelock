<p align="center"><img src="assets/icon.png" width="128" alt="WaveLock icon"></p>

<h1 align="center">WaveLock</h1>
<p align="center"><b>Sync many action-cam and camera clips by their audio – then drop a ready-made multicam timeline into DaVinci Resolve.</b><br>
<a href="#deutsch">Deutsch weiter unten</a></p>
<p align="center">🪟 <b>Windows version in progress</b> · Windows-Version in Arbeit</p>

![WaveLock app](docs/screenshots/app-en.png)

## What it does

You filmed a day with several cameras (DJI Osmo Action, GoPro, …) that were never timecode-synced and whose clocks may be wrong. WaveLock:

- **matches every clip pair by audio** (FFT cross-correlation, refined with GCC-PHAT to well below one frame),
- **solves all offsets together** and drops matches that contradict the others,
- **links seamlessly split file chapters** (cameras split long takes into ~4 GB files),
- **places clips without usable audio by recording time**, corrected by the clock offset it learned for each camera – a camera set to the wrong date or time zone still lands in the right spot,
- **measures clock drift** between cameras and warns when it exceeds one frame,
- builds a **DaVinci Resolve timeline** (one video + audio track per camera, real time of day as timecode) – or writes **copies with embedded timecode** for any other editor.

Originals are never modified.

## Three ways to use it

| | What | For |
|---|---|---|
| **Desktop app** | macOS app with settings, live progress, zoomable timeline preview, EN/DE | most people |
| **Resolve plugin** | `Workspace > Scripts > WaveLock` inside DaVinci Resolve, EN/DE | staying in Resolve |
| **Command line** | `python -m wavelock.engine` | scripting, batch jobs |

## Install

**Requirement for all variants:** [ffmpeg](https://ffmpeg.org) – on macOS: `brew install ffmpeg`.

### Desktop app (macOS, Apple Silicon)
1. Download `WaveLock-macOS.zip` from the [latest release](../../releases/latest) and unzip it.
2. Move `WaveLock.app` to Applications. The app is not signed: the first time, right-click it → **Open** → **Open**.
3. For "Open in DaVinci", enable once in Resolve: **Preferences → System → General → External scripting using: Local**.

### Resolve plugin (macOS)
1. Download `WaveLock-Resolve-Plugin.zip` from the [latest release](../../releases/latest) and unzip it.
2. Run `install_plugin.sh` in Terminal (needs Python 3). It creates a small Python environment with numpy/scipy in `~/Library/Application Support/WaveLock` and adds the plugin to Resolve.
3. Restart Resolve → **Workspace → Scripts → WaveLock**.

### From source
```bash
git clone https://github.com/Alo775056/wavelock.git
cd wavelock
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python WaveLock.py                                   # desktop app
python -m wavelock.engine /path/to/shoot             # command line
python -m wavelock.engine /path/to/shoot --write /path/to/out --tc-shift 1
```

## Folder layout

One sub folder per camera. How deep the clips sit inside does not matter:

```
2026-01-15/
  CamA/   DCIM/…/CAM_A_0001.MP4 …
  CamB/   …
  CamC/   …
```

If the shoot folder name contains a date, the camera whose clock shows that date is used as the reference clock automatically.

## Settings in short

| Setting | Meaning |
|---|---|
| Reference clock | Camera whose time of day becomes the timecode |
| Time shift | Hours added to the timecode. DJI stores UTC → `+1` (CET) / `+2` (CEST) |
| Match sharpness (PSR) | How clearly a match must stand out (default 12; lower for windy audio) |
| Uniqueness | Best vs. second-best match (protects against repetitive music) |
| Max. contradiction | Matches disagreeing with the others by more than this are dropped |
| Chapter gap | Max. gap to treat consecutive files of one camera as one take |

The built-in **?** buttons explain every setting.

![Guide](docs/screenshots/help-en.png)

## Limits

- Timecode is frame accurate; up to ½ frame of sub-frame offset remains.
- Clock drift is measured and reported, not corrected.
- Groups of clips that share no audio with the rest (separate recording blocks) are placed by clock – about ±1 s.
- Sound travels ~3 ms per metre: cameras far from the sound source are audio-synced, not light-synced.
- Copies with timecode drop GoPro GPMF / DJI metadata tracks.
- The desktop app and plugin are macOS only for now; the engine runs anywhere Python and ffmpeg run.

## Development

```bash
python tests/test_sync.py          # end-to-end test with synthetic clips (needs ffmpeg)
python tools/make_demo_clips.py    # demo footage with known ground truth
python tools/make_demo_ui.py       # demo data for the UI (open wavelock/ui/index.html in a browser)
```

Releases: pushing a tag `v*` builds the macOS app and the plugin zip with GitHub Actions and publishes them as a release.

---

<a id="deutsch"></a>
## Deutsch (Kurzfassung)

![WaveLock auf Deutsch](docs/screenshots/app-de.png)

**WaveLock** synchronisiert viele Action-Cam- und Kameraclips anhand des Tons und legt daraus eine fertige Multicam-Timeline in DaVinci Resolve an, oder es schreibt Kopien mit Timecode. Falsch gestellte Kamera-Uhren werden erkannt und korrigiert. Clips ohne brauchbaren Ton werden über die Aufnahmezeit platziert, nahtlos geteilte Dateien automatisch verbunden. Die Originale bleiben unverändert.

- **App:** `WaveLock-macOS.zip` aus dem [neuesten Release](../../releases/latest) laden, entpacken, beim ersten Start Rechtsklick → **Öffnen**. Benötigt ffmpeg (`brew install ffmpeg`).
- **Resolve-Plugin:** `WaveLock-Resolve-Plugin.zip` laden, `install_plugin.sh` ausführen, Resolve neu starten → **Workspace → Skripte → WaveLock**.
- **Ordner:** ein Unterordner pro Kamera im Drehtag-Ordner.
- **Für „In DaVinci öffnen“:** in Resolve einmalig **Einstellungen → System → Allgemein → Externes Scripting verwenden: Lokal**.
- Oberfläche und Plugin gibt es auf Englisch und Deutsch, jede Einstellung wird über die **?**-Knöpfe erklärt.

Lizenz: MIT – siehe [LICENSE](LICENSE).

---

<sub>**AI notice:** This project was created with the help of Claude (Anthropic) and tested with synthetic demo clips and real footage. Use at your own risk – please check results before relying on them.<br>
**KI-Hinweis:** Dieses Projekt wurde mit Hilfe von Claude (Anthropic) erstellt und mit synthetischen Demo-Clips und echtem Material getestet. Nutzung auf eigene Verantwortung – bitte Ergebnisse prüfen, bevor du dich darauf verlässt.</sub>
