#!/usr/bin/env node
// Stop-Sperre des Video-Plugins: Ein neues oder geändertes Video darf nicht als fertig gemeldet werden, solange es
// nicht mit scripts/messen.py gemessen wurde (eine messung*.json, die neuer ist als das Video).
// Anlass: Probearbeit 18.11.2026 – bei reinen Schnitten (Teaser, Interview) wurde teils weder gemessen noch der
// Kritiker gerufen; ein zu laut abgemischter Teaser rutschte so durch. Was immer gelten muss, gehört in eine Sperre.
// Läuft nur einmal je Stopp (stop_hook_active), damit nie eine Endlosschleife entsteht.
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { createHash } from "node:crypto";

// Videos in diesen Ordnern sind Originale, Zwischenstände oder Bausteine – sie lösen die Sperre nicht aus.
const KEINE_ABGABE = new Set(["material", "arbeit", "pruefung", "stilproben", "renders", "film", "assets"]);
const NIE = new Set(["node_modules", ".git", ".hyperframes", "frames", ".cache", "_einzel"]);

function dateien(wurzel, tiefe = 0, liste = [], abgabe = true) {
  if (tiefe > 6 || !existsSync(wurzel)) return liste;
  for (const name of readdirSync(wurzel)) {
    const p = join(wurzel, name);
    let s;
    try { s = statSync(p); } catch { continue; }
    if (s.isDirectory()) { if (!NIE.has(name)) dateien(p, tiefe + 1, liste, abgabe && !KEINE_ABGABE.has(name)); }
    else liste.push({ p, name, zeit: s.mtimeMs, abgabe });
  }
  return liste;
}

export function pruefe(eingabe, jetzt = Date.now()) {
  if (eingabe.stop_hook_active) return null;
  const cwd = eingabe.cwd || process.cwd();
  // Nur, wenn der Video-Skill in diesem Projekt gearbeitet hat (video/<name>/ existiert).
  if (!existsSync(join(cwd, "video"))) return null;
  const alle = dateien(cwd);
  const messungen = alle.filter((d) => /^messung.*\.json$/.test(d.name)).map((d) => d.zeit);
  const neueste = messungen.length ? Math.max(...messungen) : 0;
  const frisch = alle.filter((d) => d.abgabe && /\.(mp4|mov|webm)$/i.test(d.name) && jetzt - d.zeit < 6 * 3600 * 1000);
  const ungemessen = frisch.filter((d) => d.zeit > neueste + 1000);
  let ms = null;
  try { ms = frisch.length ? massstabFehlt(cwd, alle, frisch) : null; } catch { ms = null; }  // Fehler lassen durch
  let st = null;
  try { st = frisch.length ? stufenFehlen(cwd, alle, frisch) : null; } catch { st = null; }
  if (st) ms = ms ? ms + " " + st : st;
  let tr = null;
  try { tr = frisch.length ? treueFehlt(cwd, alle, frisch) : null; } catch { tr = null; }
  if (tr) ms = ms ? ms + " " + tr : tr;
  if (!ungemessen.length) return ms;
  const namen = ungemessen.slice(0, 3).map((d) => relative(cwd, d.p)).join(", ");
  return `Video-Abschluss: ${namen} ist noch nicht gemessen. Vor „fertig“ gilt für jedes Video, auch für reine Schnitte: ` +
    "python3 <Plugin>/fach/video/scripts/messen.py <video> … --json video/<name>/pruefung/messung.json, P0 beheben, " +
    "Prüfbilder mit boegen.py erzeugen und ansehen, nur bei „umfang: gründlich“ auch den Agenten video-kritiker rufen. Kann etwas davon nicht laufen, sag ehrlich, was und warum." +
    (ms ? " " + ms : "");
}

// Seit 3.79 (Simon, 11.12.2026: schlichte selbstgebaute 3D-Modelle gingen als fertig raus): Je Video-Ordner mit 3D
// (three.js, Blender, glTF) muss es Stilproben und einen Blindvergleich gegen den Maßstab geben
// (pruefung/massstab/massstab.json aus scripts/massstab.py). Ohne Stilproben kein Film (erst Entwürfe).
const DREI_D = /from\s*['"]three['"]|three(\.module)?(\.min)?\.js|\bTHREE\.|import bpy|\.(glb|gltf|blend)\b/;
const QUELLE = /\.(html?|m?js|ts|py)$/i;

function hat3d(liste) {
  for (const d of liste) {
    if (/\.(glb|gltf|blend)$/i.test(d.name)) return true;
    if (!QUELLE.test(d.name) || /\.min\.js$/.test(d.name)) continue;
    try { if (DREI_D.test(readFileSync(d.p, "utf8").slice(0, 400000))) return true; } catch { /* unlesbar */ }
  }
  return false;
}

// Schnelle Fassung (3.90, Simon 22.12.2026: „die zeit, des is ja unfassbar“): video/<name>/arbeit/umfang.md mit
// „umfang: schnell“. Abgegeben wird der Film aus Stationsbildern (Stufe 2) in Endauflösung, ohne vollen 3D-Aufbau.
// Dafür entfallen Maßstab-Blatt und Freigabe; Stationsbilder, Messung und Treue zu Freigegebenem gelten weiter.
function istSchnell(ordner) {
  try {
    const t = readFileSync(join(ordner, "arbeit", "umfang.md"), "utf8");
    return /^\s*umfang:\s*schnell/im.test(t) && !/^\s*umfang:\s*(gr(ü|ue)ndlich|voll)/im.test(t);  // steht beides da, gilt gründlich
  } catch { return false; }
}

export function massstabFehlt(cwd, alle, frisch = alle) {
  const wurzel = join(cwd, "video");
  const meldungen = [];
  for (const name of readdirSync(wurzel)) {
    const ordner = join(wurzel, name);
    let istOrdner = false;
    try { istOrdner = statSync(ordner).isDirectory(); } catch { /* kaputter Verweis */ }
    if (name === "MASSSTAB" || !istOrdner || istSchnell(ordner)) continue;
    // Nur Ordner, in denen gerade ein Video abgegeben wird – alte, abgeschlossene Videos bleiben unberührt.
    if (!frisch.some((d) => d.p.startsWith(ordner + sep))) continue;
    const drin = alle.filter((d) => d.p.startsWith(ordner + sep));
    if (!hat3d(drin)) continue;  // Schnitte und 2D-Filme: keine 3D-Pflichten
    const stil = drin.some((d) => d.p.startsWith(join(ordner, "stilproben") + sep) && /\.(png|jpe?g|webp)$/i.test(d.name));
    if (!stil) meldungen.push(`video/${name}: keine Stilproben (Bilder in video/${name}/stilproben/) – erst Entwürfe zeigen, dann bauen.`);
    const ms = join(ordner, "pruefung", "massstab", "massstab.json");
    if (!existsSync(ms)) {
      meldungen.push(`video/${name} zeigt 3D, aber es gibt keinen Blindvergleich gegen den Maßstab. Nach wissen/3d-modelle.md: ` +
        "massstab.py blatt …, video-kritiker urteilt blind, massstab.py urteil … → pruefung/massstab/massstab.json.");
      continue;
    }
    let erg = {};
    try {
      erg = JSON.parse(readFileSync(ms, "utf8"));
      // Nur ein Urteil zählt, das zu einem echten Blindblatt passt (schluessel.json aus massstab.py blatt).
      const s = JSON.parse(readFileSync(join(ordner, "pruefung", "massstab", "schluessel.json"), "utf8"));
      const soll = createHash("sha256").update(`${s.salz}:kandidat=${erg.kandidat_seite}`).digest("hex");
      if (soll !== s.pruefsumme) erg = {};
    } catch { erg = {}; /* fehlt oder kaputt = nicht erreicht */ }
    if (erg.erreicht !== true) meldungen.push(`video/${name}: Maßstab NICHT erreicht. Nicht „fertig“ melden – an Simon nur als ` +
      "„Entwurf, Maßstab nicht erreicht“ mit dem Vergleichsblatt (pruefung/massstab/blatt.jpg) und was fehlt.");
  }
  return meldungen.length ? "Video-Abschluss: " + meldungen.join(" ") : null;
}

// Seit 3.80 (Simon, 11.12.2026: „erst nen Stil festlegen, dann das Video als Probe mit Sprecherstimme, niedrig
// aufgelöst, noch keine krassen 3D-Objekte, und wenn das passt, wird es krass aufgebaut“ – „und wir müssen
// sicherstellen, dass wirklich danach gearbeitet wird“). Drei Stufen je 3D-Video, jede erst nach der vorigen:
//   Stufe 1 Stil:  stilproben/<bilder> + stilproben/WAHL.md (gewählter Stil, wer gewählt hat)
//   Stufe 2 Probe: probe/<video>, gemessen (probe/messung*.json), danach probe/FREIGABE.md mit „quelle:“ (Simons Ja
//                  oder sein Auftrag, der den vollen Aufbau schon verlangt)
//   Stufe 3 Voll:  jedes andere frische Video (ausgabe/ …) erst nach der Freigabe.
// Die Reihenfolge prüft die Sperre an den Zeitstempeln: Wahl < Probevideo < Freigabe < volles Video.
// Breite und Höhe einer PNG-Datei aus dem Kopf (IHDR) – ohne Zusatzpaket. Unlesbar = 0×0.
function pngGroesse(pfad) {
  try {
    const b = readFileSync(pfad).subarray(0, 24);
    if (b.length < 24 || b.toString("latin1", 12, 16) !== "IHDR") return [0, 0];
    return [b.readUInt32BE(16), b.readUInt32BE(20)];
  } catch { return [0, 0]; }
}

// Seit 3.80.1 (Simon, 11.12.2026: Platzhalter-Formen in der Probe „zu schlecht aufgelöst, da kann ich mir nix
// drunter vorstellen“): Die Probe zeigt jede Station als Standbild in Stilbild-Qualität, mindestens 2 Bilder.
function stationsbilder(drin, ordner) {
  const st = join(ordner, "probe", "stationen") + sep;
  // Echte Bilder: ab 1280×720, mindestens 50 KB (ein Kopf allein zählt nicht), gleiche Inhalte nur einmal.
  const gesehen = new Set();
  for (const d of drin) {
    if (!d.p.startsWith(st) || !/\.png$/i.test(d.name)) continue;
    const [w, h] = pngGroesse(d.p);
    if (w < 1280 || h < 720) continue;
    try {
      const daten = readFileSync(d.p);
      if (daten.length < 50000) continue;
      gesehen.add(createHash("sha256").update(daten).digest("hex"));
    } catch { /* unlesbar zählt nicht */ }
  }
  return gesehen.size;
}

function zeitVon(drin, pfad) {
  const d = drin.find((x) => x.p === pfad);
  return d ? d.zeit : 0;
}

export function stufenFehlen(cwd, alle, frisch) {
  const wurzel = join(cwd, "video");
  const meldungen = [];
  for (const name of readdirSync(wurzel)) {
    const ordner = join(wurzel, name);
    let istOrdner = false;
    try { istOrdner = statSync(ordner).isDirectory(); } catch { /* kaputter Verweis */ }
    if (name === "MASSSTAB" || !istOrdner) continue;
    const neu = frisch.filter((d) => d.p.startsWith(ordner + sep));
    if (!neu.length) continue;
    const drin = alle.filter((d) => d.p.startsWith(ordner + sep));
    if (!hat3d(drin)) continue;
    if (istSchnell(ordner)) {
      if (stationsbilder(drin, ordner) < 2) meldungen.push(`video/${name}: schnelle Fassung ohne Stationsbilder – mindestens zwei Szenen in ` +
        `Stilbild-Qualität (PNG ab 1280×720) in video/${name}/probe/stationen/, keine Platzhalter-Formen.`);
      continue;
    }
    const probeOrdner = join(ordner, "probe") + sep;
    const wahl = zeitVon(drin, join(ordner, "stilproben", "WAHL.md"));
    const probeVideos = drin.filter((d) => d.p.startsWith(probeOrdner) && /\.(mp4|mov|webm)$/i.test(d.name));
    const neueProbe = neu.filter((d) => d.p.startsWith(probeOrdner));
    const voll = neu.filter((d) => !d.p.startsWith(probeOrdner));
    const v = `video/${name}`;
    if (!wahl) {
      meldungen.push(`${v}: Stufe 1 fehlt – kein festgelegter Stil (${v}/stilproben/WAHL.md mit gewähltem Stil und wer ` +
        "gewählt hat). Erst Stilbilder zeigen und den Stil festlegen, dann das Probevideo.");
      continue;
    }
    if (neueProbe.some((d) => d.zeit < wahl)) meldungen.push(`${v}: Das Probevideo ist älter als die Stilwahl – erst Stil, dann Probe.`);
    if ((neueProbe.length || voll.length) && probeVideos.length && stationsbilder(drin, ordner) < 2) {
      meldungen.push(`${v}: Probe ohne Stationsbilder – jede Station gehört als Standbild in Stilbild-Qualität (echte Modelle, ` +
        `echtes Licht, PNG ab 1280×720) nach ${v}/probe/stationen/, keine einfachen Formen oder Platzhalter.`);
    }
    if (!voll.length) continue;
    const probe = probeVideos.length ? Math.max(...probeVideos.map((d) => d.zeit)) : 0;
    const gemessen = drin.some((d) => d.p.startsWith(probeOrdner) && /^messung.*\.json$/.test(d.name) && d.zeit >= probe - 1000);
    const freigabePfad = join(ordner, "probe", "FREIGABE.md");
    const freigabe = zeitVon(drin, freigabePfad);
    let quelle = false;
    try { quelle = /^\s*quelle:\s*\S.{3,}/im.test(readFileSync(freigabePfad, "utf8")); } catch { quelle = false; }
    const frueh = Math.min(...voll.map((d) => d.zeit));
    if (!probe || probe < wahl) {
      meldungen.push(`${v}: Stufe 2 fehlt – vor dem vollen Aufbau kommt ein Probevideo (${v}/probe/probevideo.mp4): ` +
        "ganze Länge mit Gemini-Sprecher, Film höchstens 1280×720, jede Station als Standbild in Stilbild-Qualität in " +
        `${v}/probe/stationen/ (keine Platzhalter-Formen). ` +
        "Simon zeigen, dann erst voll bauen.");
    } else if (!gemessen) {
      meldungen.push(`${v}: Das Probevideo ist nicht gemessen (messen.py … --json ${v}/probe/messung.json).`);
    } else if (!freigabe || freigabe < probe || !quelle) {
      meldungen.push(`${v}: Stufe 3 ohne Freigabe – ${v}/probe/FREIGABE.md fehlt, ist älter als das Probevideo oder ohne ` +
        "„quelle:“ (Simons Ja zum vollen Aufbau oder sein Auftrag, der ihn schon verlangt, wörtlich).");
    } else if (frueh < freigabe) {
      meldungen.push(`${v}: Das volle Video ist älter als die Freigabe der Probe – erst Probe abnehmen, dann voll bauen.`);
    }
  }
  return meldungen.length ? "Video-Stufen: " + meldungen.join(" ") : null;
}

// Seit 3.81.3 (Simon, 11.12.2026: „Das schaut gut aus, nur eben besser aufgelöst soll es sein – und du machst auf
// einmal aus dem Büro einen Holztisch“): Liegt in video/<name>/FREIGEGEBEN.md eine freigegebene Fassung, ist jedes
// neuere Abgabe-Video eine Aufwertung. Sie braucht ein Treue-Urteil (pruefung/treue/treue.json aus scripts/treue.py,
// jünger als das Video, treu: true). Abweichende Szenen blockieren.
export function treueFehlt(cwd, alle, frisch) {
  const wurzel = join(cwd, "video");
  const meldungen = [];
  for (const name of readdirSync(wurzel)) {
    const ordner = join(wurzel, name);
    const fg = join(ordner, "FREIGEGEBEN.md");
    if (!existsSync(fg)) continue;
    const drin = alle.filter((d) => d.p.startsWith(ordner + sep));
    const fgZeit = zeitVon(drin, fg);
    let frei = "";
    try { frei = (readFileSync(fg, "utf8").match(/^\s*video:\s*(\S+)/im) || [])[1] || ""; } catch { frei = ""; }
    const neu = frisch.filter((d) => d.abgabe && d.p.startsWith(ordner + sep) && d.zeit > fgZeit &&
      !(frei && d.p === join(ordner, frei)));
    if (!neu.length) continue;
    const v = `video/${name}`;
    const tj = join(ordner, "pruefung", "treue", "treue.json");
    const jung = Math.max(...neu.map((d) => d.zeit));
    let erg = null;
    try { erg = JSON.parse(readFileSync(tj, "utf8")); } catch { erg = null; }
    if (!erg || zeitVon(drin, tj) < jung - 1000) {
      meldungen.push(`${v}: Aufwertung der freigegebenen Fassung ohne Treue-Prüfung. Nur die Ausführung wird besser, ` +
        "Motive und Szenenfolge bleiben: python3 <Plugin>/fach/video/scripts/treue.py blatt --freigabe <freigegeben> " +
        `--neu <neu> --ziel ${v}/pruefung/treue, video-kritiker urteilt je Zeile, treue.py urteil ….`);
    } else if (erg.treu === null || erg.treu === undefined) {
      meldungen.push(`${v}: Treue-Blatt liegt vor, aber das Urteil fehlt – video-kritiker je Zeile urteilen lassen, dann ` +
        `treue.py urteil --ziel ${v}/pruefung/treue ….`);
    } else if (erg.treu !== true) {
      const ab = Array.isArray(erg.abweichend) && erg.abweichend.length ? ` (Zeile ${erg.abweichend.join(", ")})` : "";
      meldungen.push(`${v}: Szenen weichen von der Freigabe ab${ab} – Blocker. Szene wie freigegeben bauen, nur die ` +
        "Ausführung aufwerten, dann neu prüfen.");
    }
  }
  return meldungen.length ? "Video-Treue: " + meldungen.join(" ") : null;
}

if (process.argv[1]?.endsWith("abschluss.mjs")) {
  let roh = "";
  process.stdin.on("data", (d) => (roh += d));
  process.stdin.on("end", () => {
    let eingabe = {};
    try { eingabe = JSON.parse(roh || "{}"); } catch { process.exit(0); }
    const g = pruefe(eingabe);
    if (g) process.stdout.write(JSON.stringify({ decision: "block", reason: g }));
    process.exit(0);
  });
}
