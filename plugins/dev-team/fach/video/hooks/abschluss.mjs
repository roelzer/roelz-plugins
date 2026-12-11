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
  if (!ungemessen.length) return ms;
  const namen = ungemessen.slice(0, 3).map((d) => relative(cwd, d.p)).join(", ");
  return `Video-Abschluss: ${namen} ist noch nicht gemessen. Vor „fertig“ gilt für jedes Video, auch für reine Schnitte: ` +
    "python3 <Plugin>/fach/video/scripts/messen.py <video> … --json video/<name>/pruefung/messung.json, P0 beheben, " +
    "Prüfbilder mit boegen.py erzeugen und den Agenten video-kritiker rufen. Kann etwas davon nicht laufen, sag ehrlich, was und warum." +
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

export function massstabFehlt(cwd, alle, frisch = alle) {
  const wurzel = join(cwd, "video");
  const meldungen = [];
  for (const name of readdirSync(wurzel)) {
    const ordner = join(wurzel, name);
    let istOrdner = false;
    try { istOrdner = statSync(ordner).isDirectory(); } catch { /* kaputter Verweis */ }
    if (name === "MASSSTAB" || !istOrdner) continue;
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
