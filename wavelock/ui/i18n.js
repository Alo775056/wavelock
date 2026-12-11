// WaveLock UI strings – English and German
const I18N = {
  en: {
    tagline: "Multicam sync by audio & timecode", guide: "Guide", source: "Source", pickFolder: "Choose shoot folder …",
    oneFolderPerCam: "One sub folder per camera", timecode: "Timecode", refClock: "Reference clock",
    refAuto: "Automatic (date in folder name)", tcShift: "Time shift", tcShiftHint: "DJI stores UTC – +1 h = CET, +2 h = CEST",
    frameRate: "Frame rate", fromFile: "From file", audioMatch: "Audio matching", psr: "Match sharpness (PSR)",
    psrHint: "lower = more matches, more risk", ratio: "Uniqueness", overlap: "Minimum overlap", residual: "Max. contradiction",
    chapters: "Chapters & drift", chainTol: "Max. chapter gap", chainHint: "links seamlessly split DJI/GoPro files",
    driftFrom: "Check drift from", newProject: "Create new project", projectName: "Project name", projectPh: "e.g. Shoot day 1",
    projectFps: "Project frame rate", resolveDefault: "Resolve default", timelineName: "Timeline name",
    timelinePh: "auto: folder name + sync", binName: "Bin name", binPh: "auto: WaveLock + folder name", resolution: "Resolution",
    resFirst: "Like first clip", resKeep: "Keep project setting", useAudio: "Include audio", nameTracks: "Name tracks after cameras",
    output: "Output", writeCopies: "Write copies with timecode", targetFolder: "Target folder …", originalsSafe: "Originals stay untouched",
    sync: "Synchronize", cancel: "Cancel", ready: "Ready", pickToStart: "Choose a folder to start", openResolve: "Open in DaVinci",
    clips: "Clips", byAudio: "By audio", byChain: "Chapter chain", byTime: "By time", audioMatches: "Audio matches",
    m_audio: "Audio", m_chain: "Chapter chain", m_time: "Time", m_time_uncorrected: "Uncorrected", groupByTime: "group placed by time",
    noResults: "No results yet", log: "Log", openReport: "Open report", listAfter: "The clip list appears after the analysis",
    howItWorks: "How WaveLock works", h_start: "Getting started", h_timecode: "Timecode & clock", h_audio: "Audio matching",
    h_colors: "Colors & results", camsFound: "{n} cameras found", chooseTarget: "Please choose a target folder",
    starting: "Starting …", p_read: "Reading audio", p_match: "Pairs", p_write: "Writing copies", cancelled: "Cancelled",
    failed: "Error – see log", done: "Done ✓", synced: "{n} clips synchronized", duration: "Duration", camera: "Camera",
    method: "Method", needProject: "Please enter a project name – or turn off “Create new project”.",
    toResolve: "Sending to Resolve …", inResolve: "In Resolve ✓", resolveError: "Resolve error",
    resolveOk: "Created timeline “{tl}” in project “{p}”", syncFirst: "Please synchronize first.", busy: "Something is already running.",
    demoResolve: "Demo mode – in the app this builds the timeline in Resolve.",
  },
  de: {
    tagline: "Multicam-Sync per Ton & Timecode", guide: "Anleitung", source: "Quelle", pickFolder: "Drehtag-Ordner wählen …",
    oneFolderPerCam: "Ein Unterordner pro Kamera", timecode: "Timecode", refClock: "Referenz-Uhr",
    refAuto: "Automatisch (Datum im Ordnernamen)", tcShift: "Zeitverschiebung", tcShiftHint: "DJI speichert UTC – +1 h = MEZ, +2 h = MESZ",
    frameRate: "Framerate", fromFile: "Aus Datei", audioMatch: "Ton-Abgleich", psr: "Treffer-Schärfe (PSR)",
    psrHint: "niedriger = mehr Treffer, mehr Risiko", ratio: "Eindeutigkeit", overlap: "Mindest-Überlappung", residual: "Max. Widerspruch",
    chapters: "Kapitel & Drift", chainTol: "Kapitel-Lücke max.", chainHint: "verbindet nahtlos geteilte DJI/GoPro-Dateien",
    driftFrom: "Drift prüfen ab", newProject: "Neues Projekt anlegen", projectName: "Projektname", projectPh: "z.B. Drehtag 1",
    projectFps: "Projekt-Framerate", resolveDefault: "Resolve-Standard", timelineName: "Timeline-Name",
    timelinePh: "automatisch: Ordnername + sync", binName: "Bin-Name", binPh: "automatisch: WaveLock + Ordnername", resolution: "Auflösung",
    resFirst: "Wie erster Clip", resKeep: "Projekt-Einstellung behalten", useAudio: "Ton übernehmen", nameTracks: "Spuren nach Kamera benennen",
    output: "Ausgabe", writeCopies: "Kopien mit Timecode schreiben", targetFolder: "Zielordner …", originalsSafe: "Originale bleiben unberührt",
    sync: "Synchronisieren", cancel: "Abbrechen", ready: "Bereit", pickToStart: "Wähle einen Ordner, um zu starten", openResolve: "In DaVinci öffnen",
    clips: "Clips", byAudio: "Per Ton", byChain: "Kapitel-Kette", byTime: "Per Zeit", audioMatches: "Ton-Treffer",
    m_audio: "Ton", m_chain: "Kapitel-Kette", m_time: "Zeit", m_time_uncorrected: "Unkorrigiert", groupByTime: "Gruppe per Zeit platziert",
    noResults: "Noch keine Ergebnisse", log: "Protokoll", openReport: "Bericht öffnen", listAfter: "Die Clip-Liste erscheint nach der Analyse",
    howItWorks: "So funktioniert WaveLock", h_start: "Erste Schritte", h_timecode: "Timecode & Uhrzeit", h_audio: "Ton-Abgleich",
    h_colors: "Farben & Ergebnis", camsFound: "{n} Kameras gefunden", chooseTarget: "Bitte Zielordner wählen",
    starting: "Starte …", p_read: "Ton einlesen", p_match: "Paare", p_write: "Schreibe Kopien", cancelled: "Abgebrochen",
    failed: "Fehler – siehe Protokoll", done: "Fertig ✓", synced: "{n} Clips synchronisiert", duration: "Dauer", camera: "Kamera",
    method: "Methode", needProject: "Bitte einen Projektnamen eingeben – oder „Neues Projekt anlegen“ ausschalten.",
    toResolve: "Übertrage an Resolve …", inResolve: "In Resolve ✓", resolveError: "Resolve-Fehler",
    resolveOk: "Timeline „{tl}“ in Projekt „{p}“ angelegt", syncFirst: "Bitte zuerst synchronisieren.", busy: "Es läuft gerade schon etwas.",
    demoResolve: "Demo-Modus – in der App wird hier die Timeline in Resolve gebaut.",
  },
};

const step = (n, title, text) => `<div class="step"><div class="num">${n}</div><div><b>${title}</b><p>${text}</p></div></div>`;
const dot = (c, title, text) => `<div class="step"><div class="num" style="background:var(${c})"></div><div><b>${title}</b><p>${text}</p></div></div>`;
const HELP = {
  en: `
<div class="hc" id="h_start">
${step(1, "Prepare the folder", "One sub folder per camera inside the shoot folder, e.g. <kbd>Shoot/CamA</kbd>, <kbd>Shoot/CamB</kbd>. How deep the clips sit inside (DCIM etc.) does not matter.")}
${step(2, "Choose the shoot folder", "Click “Choose shoot folder” at the top left. All cameras appear as chips – click one to skip it or turn it back on.")}
${step(3, "Synchronize", "Click the big button at the bottom left. The first run reads the audio of every clip, which takes a few minutes depending on the amount of footage. It is cached, so later runs take seconds.")}
${step(4, "Check the result", "The timeline shows one lane per camera. Hover a clip for details. Green means: synced exactly by audio.")}
${step(5, "Open in DaVinci", "Top right. WaveLock builds the synced timeline directly in Resolve – no copies, the originals stay where they are.")}
</div>
<div class="hc" id="h_timecode">
${step("⏱", "Reference clock", "The camera whose clock defines the timecode. “Automatic” picks the camera whose date matches a date in the folder name (e.g. 2026-01-15). Other cameras may be set wrong – WaveLock learns and removes their offset.")}
${step("🌍", "Time shift", "DJI stores the recording time in UTC. Use <kbd>+1 h</kbd> for CET in winter and <kbd>+2 h</kbd> for CEST in summer, then the timecode matches the time in the file name. GoPro usually stores local time → <kbd>0 h</kbd>.")}
${step("🎞", "Frame rate", "“From file” is almost always right. Only force it if a camera reports wrong values.")}
</div>
<div class="hc" id="h_audio">
${step("🔊", "Match sharpness (PSR)", "How clearly an audio match must stand out. Default 12. Lower it to 8–10 for quiet or windy recordings, raise it if you see wrong matches.")}
${step("≠", "Uniqueness", "How much better the best match must be than the second best. Protects against mix-ups with music that has an even beat.")}
${step("⇄", "Minimum overlap", "How long two clips must run at the same time to be compared.")}
${step("⚖", "Max. contradiction", "If a match does not agree with the others (A↔B, B↔C, A↔C) it is dropped. 40 ms is a good value.")}
${step("⛓", "Chapters & drift", "Cameras split long takes into several files. If they follow each other without a gap, WaveLock links them. The drift check warns in the log when camera clocks drift apart by more than one frame over long clips.")}
</div>
<div class="hc" id="h_resolve">
${step("!", "Turn on once in Resolve", "DaVinci Resolve → <kbd>Preferences</kbd> → <kbd>System</kbd> → <kbd>General</kbd> → set “External scripting using” to <kbd>Local</kbd>. Resolve must be open when you click “Open in DaVinci”.")}
${step(1, "New or current project", "With “Create new project” and a name, WaveLock creates its own project with the chosen frame rate. If the name exists, that project is opened and extended. Turned off, everything goes into the project that is open.")}
${step(2, "What gets created", "A bin with all clips and a timeline with one video and one audio track per camera. The timeline timecode matches the real time of day of the shoot.")}
${step(3, "Copies with timecode (optional)", "Under “Output” WaveLock can also write copies with embedded timecode – only needed for other editing apps. Needs as much space as the originals.")}
</div>
<div class="hc" id="h_colors">
${dot("--ok", "Audio", "Synced exactly by audio (to the millisecond).")}
${dot("--chain", "Chapter chain", "No audio match of its own, but a seamless continuation of a synced clip from the same camera – also exact.")}
${dot("--warn", "Time", "Placed by recording time, corrected by the camera's clock offset – about ±1 second.")}
${dot("--bad", "Uncorrected", "Only the camera's own clock – this camera had no audio match anywhere. Please check.")}
</div>`,
  de: `
<div class="hc" id="h_start">
${step(1, "Ordner vorbereiten", "Pro Kamera ein Unterordner im Drehtag-Ordner, z.B. <kbd>Dreh/CamA</kbd>, <kbd>Dreh/CamB</kbd>. Wie tief die Clips darin liegen (DCIM usw.), ist egal.")}
${step(2, "Drehtag-Ordner wählen", "Links oben auf „Drehtag-Ordner wählen“. Alle Kameras erscheinen als Chips – ein Klick schaltet eine Kamera aus oder wieder ein.")}
${step(3, "Synchronisieren", "Unten links auf den großen Knopf. Beim ersten Mal wird der Ton aller Clips eingelesen – das dauert je nach Datenmenge ein paar Minuten. Danach ist er zwischengespeichert und weitere Läufe gehen in Sekunden.")}
${step(4, "Ergebnis prüfen", "Die Timeline zeigt jede Kamera als Spur. Fahr mit der Maus über einen Clip für Details. Grün heißt: per Ton exakt synchron.")}
${step(5, "In DaVinci öffnen", "Oben rechts. WaveLock baut die fertige, synchrone Timeline direkt in Resolve – keine Kopien, die Originale bleiben, wo sie sind.")}
</div>
<div class="hc" id="h_timecode">
${step("⏱", "Referenz-Uhr", "Die Kamera, deren Uhrzeit für den Timecode gilt. „Automatisch“ nimmt die Kamera, deren Datum zum Ordnernamen passt (z.B. 2026-01-15). Andere Kameras dürfen falsch gestellt sein – WaveLock rechnet ihre Abweichung heraus.")}
${step("🌍", "Zeitverschiebung", "DJI speichert die Aufnahmezeit in UTC. Im Winter <kbd>+1 h</kbd> (MEZ), im Sommer <kbd>+2 h</kbd> (MESZ). Dann passt der Timecode zur Uhrzeit im Dateinamen. GoPro speichert meist schon Ortszeit → <kbd>0 h</kbd>.")}
${step("🎞", "Framerate", "„Aus Datei“ ist fast immer richtig. Nur erzwingen, wenn eine Kamera falsche Werte meldet.")}
</div>
<div class="hc" id="h_audio">
${step("🔊", "Treffer-Schärfe (PSR)", "Wie deutlich ein Ton-Treffer herausstechen muss. Standard 12. Bei leisen oder windigen Aufnahmen auf 8–10 senken, bei falschen Treffern erhöhen.")}
${step("≠", "Eindeutigkeit", "Wie viel besser der beste Treffer als der zweitbeste sein muss. Schützt vor Verwechslungen bei Musik mit gleichmäßigem Beat.")}
${step("⇄", "Mindest-Überlappung", "So lange müssen zwei Clips gleichzeitig laufen, damit sie verglichen werden.")}
${step("⚖", "Max. Widerspruch", "Passt ein Treffer nicht zu den anderen (A↔B, B↔C, A↔C), wird er verworfen. 40 ms sind ein guter Wert.")}
${step("⛓", "Kapitel & Drift", "Lange Aufnahmen teilt die Kamera in mehrere Dateien. Folgen sie lückenlos aufeinander, verbindet WaveLock sie automatisch. Die Drift-Prüfung warnt im Protokoll, wenn Kamera-Uhren über lange Clips mehr als einen Frame auseinanderlaufen.")}
</div>
<div class="hc" id="h_resolve">
${step("!", "Einmalig in Resolve einschalten", "DaVinci Resolve → <kbd>Einstellungen</kbd> → <kbd>System</kbd> → <kbd>Allgemein</kbd> → „Externes Scripting verwenden“ auf <kbd>Lokal</kbd>. Resolve muss geöffnet sein, wenn du auf „In DaVinci öffnen“ klickst.")}
${step(1, "Neues Projekt oder aktuelles", "Mit „Neues Projekt anlegen“ und einem Namen erstellt WaveLock ein eigenes Projekt mit passender Framerate. Gibt es den Namen schon, wird das Projekt geöffnet und ergänzt. Ausgeschaltet landet alles im gerade offenen Projekt.")}
${step(2, "Was angelegt wird", "Ein Bin mit allen Clips und eine Timeline mit einer Video- und Tonspur pro Kamera. Der Timeline-Timecode entspricht der echten Uhrzeit am Drehtag.")}
${step(3, "Kopien mit Timecode (optional)", "Unter „Ausgabe“ kann WaveLock zusätzlich Kopien mit eingebettetem Timecode schreiben – nur nötig für andere Schnittprogramme. Braucht so viel Speicher wie die Originale.")}
</div>
<div class="hc" id="h_colors">
${dot("--ok", "Ton", "Exakt per Ton synchronisiert (auf Millisekunden).")}
${dot("--chain", "Kapitel-Kette", "Kein eigener Ton-Treffer, aber nahtlose Fortsetzung eines synchronen Clips derselben Kamera – ebenfalls exakt.")}
${dot("--warn", "Zeit", "Über die Aufnahmezeit platziert, korrigiert um die Uhrabweichung der Kamera – auf ca. 1 Sekunde genau.")}
${dot("--bad", "Unkorrigiert", "Nur die Uhr der Kamera selbst – diese Kamera hatte nirgends einen Ton-Treffer. Bitte prüfen.")}
</div>`,
};
