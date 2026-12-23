#!/usr/bin/env node
// Stop-Sperre des Website-Bauers: Eine geänderte Seite darf nicht als fertig gemeldet werden, solange sie nicht mit
// scripts/pruefen.mjs geprüft wurde (eine pruefung*.json, die neuer ist als die neueste Datei in site/).
// Vorbild: Abschluss-Sperre des Video-Editors (Probearbeit 18.11.2026: Pflichtschritte wurden sonst übersprungen).
// Läuft nur einmal je Stopp (stop_hook_active), damit nie eine Endlosschleife entsteht.
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { createHash } from "node:crypto";
import { rechtLuecken } from "../scripts/recht.mjs";

const NIE = new Set(["node_modules", ".git", ".cache"]);

function neueste(ordner, tiefe = 0) {
  let zeit = 0;
  if (tiefe > 8 || !existsSync(ordner)) return 0;
  for (const name of readdirSync(ordner)) {
    if (NIE.has(name)) continue;
    const p = join(ordner, name);
    let s; try { s = statSync(p); } catch { continue; }
    zeit = Math.max(zeit, s.isDirectory() ? neueste(p, tiefe + 1) : s.mtimeMs);
  }
  return zeit;
}
function pruefungen(ordner, tiefe = 0, liste = []) {
  if (tiefe > 6 || !existsSync(ordner)) return liste;
  for (const name of readdirSync(ordner)) {
    if (NIE.has(name)) continue;
    const p = join(ordner, name);
    let s; try { s = statSync(p); } catch { continue; }
    if (s.isDirectory()) pruefungen(p, tiefe + 1, liste);
    else if (/^pruefung.*\.json$/.test(name)) liste.push(s.mtimeMs);
  }
  return liste;
}

function finde(ordner, test, tiefe = 0, liste = []) {
  if (tiefe > 8 || !existsSync(ordner)) return liste;
  for (const name of readdirSync(ordner)) {
    if (name === "node_modules" || name === ".git") continue;
    const p = join(ordner, name);
    if (test(name)) liste.push(p);
    let s; try { s = statSync(p); } catch { continue; }
    if (s.isDirectory()) finde(p, test, tiefe + 1, liste);
  }
  return liste;
}

function istSchnell(ordner) {
  try {
    const t = readFileSync(join(ordner, "arbeit", "umfang.md"), "utf8");
    return /^\s*umfang:\s*schnell/im.test(t) && !/^\s*umfang:\s*(gr(ü|ue)ndlich|voll)/im.test(t);  // steht beides da, gilt gründlich
  } catch { return false; }
}

export function pruefe(eingabe, jetzt = Date.now()) {
  if (eingabe.stop_hook_active) return null;
  const cwd = eingabe.cwd || process.cwd();
  const wurzel = join(cwd, "website");
  if (!existsSync(wurzel)) return null;
  const offen = [];
  let nurSchnell = true;
  for (const name of readdirSync(wurzel)) {
    const site = join(wurzel, name, "site");
    if (!existsSync(site)) continue;
    const geaendert = neueste(site);
    if (!geaendert || jetzt - geaendert > 6 * 3600 * 1000) continue;
    const letzte = Math.max(0, ...pruefungen(join(wurzel, name, "arbeit")));
    if (geaendert > letzte + 1000) {
      if (!istSchnell(join(wurzel, name))) nurSchnell = false;
      offen.push(`${relative(cwd, site)} (ungeprüft)`); continue; }
    // Rechtsseiten vollständig (recht.md 3; Vergleich 05.12.2026: alle Dev-Team-Seiten ohne Beschwerderecht)
    for (const l of rechtLuecken(site, { streng: false })) offen.push(`${relative(cwd, site)} (${l} – recht.md Abschnitt 3, Prüfung: node <Plugin>/fach/website/scripts/recht.mjs ${relative(cwd, site)})`);
    // Pflichtschritte, die im Probelauf übersprungen wurden: Vorbilder wirklich angesehen, Kritiker gerufen
    // foto.mjs --folge legt kleine JPEGs ab, auch in Unterordnern je Vorbild (Café/Praxis-Training 30.11.2026)
    // holen.py (3.92) legt sie nach arbeit/material/vorbilder
    const vorbilder = [["vorbilder"], ["material", "vorbilder"]].reduce((n, o) => n + finde(join(wurzel, name, "arbeit", ...o), (f) => /\.(png|jpe?g|webp)$/i.test(f)).length, 0);
    if (vorbilder < 3) offen.push(`${relative(cwd, site)} (weniger als 3 Vorbild-Bildschirmfotos in arbeit/vorbilder – node <Plugin>/fach/website/scripts/foto.mjs <adresse> <ziel> --folge)`);
    // Schneller Weg (3.90, Simon 22.12.2026: „die zeit, des is ja unfassbar“): kein Kritiker, keine drei Richtungen, kein
    // Blindvergleich. Prüfung, Recht, Vorbilder, Leistung und Wünsche beim Umbau gelten weiter.
    const schnell = istSchnell(join(wurzel, name));
    if (!schnell) nurSchnell = false;
    const runden = join(wurzel, name, "arbeit", "runden");
    const kritik = existsSync(runden) && readdirSync(runden).some((r) => existsSync(join(runden, r, "kritik.md")));
    if (!kritik && !schnell) offen.push(`${relative(cwd, site)} (keine Kritik in arbeit/runden/<n>/kritik.md – website-kritiker nicht gerufen?)`);
    // SFH-Test 19.11.2026: Handy-Leistung fiel unbemerkt von 98 auf 62 → Lighthouse-Messung ist Pflicht, Ziel ≥ 90
    const leistung = finde(join(wurzel, name, "arbeit"), (n) => n === "leistung.json").map((p) => ({ p, t: statSync(p).mtimeMs })).sort((a, b) => b.t - a.t)[0];
    let leistungOk = false;
    if (leistung && leistung.t + 1000 >= geaendert) { try { leistungOk = JSON.parse(readFileSync(leistung.p, "utf8")).ok === true; } catch {} }
    if (!leistungOk) offen.push(`${relative(cwd, site)} (Leistung im Handy-Profil nicht gemessen oder unter 90 – node <Plugin>/fach/website/scripts/leistung.mjs ${relative(cwd, site)})`);
    // Umbau: Wünsche aus dem bisherigen Stand müssen erfasst sein, sonst gehen sie verloren (SFH: die „50“ mit Foto fehlte)
    const umbau = existsSync(join(wurzel, name, "arbeit", "inhaltsliste.md")) || existsSync(join(wurzel, name, "arbeit", "original"));
    if (umbau && !existsSync(join(wurzel, name, "arbeit", "wuensche.md"))) offen.push(`${relative(cwd, site)} (Umbau ohne arbeit/wuensche.md – frühere Wünsche des Auftraggebers erfassen und mitnehmen)`);
    // Probearbeit 20.11.2026: alle Seiten fehlerfrei, aber ohne Moment („haut mich jetz alles nicht so um“).
    // Gilt auch für ruhige Websites (Skill 2d): ein starker Moment, der Rest normal scrollend. Wie viel Bewegung passt,
    // prüft W20 im Prüfskript nach dem Zweck im Drehbuch – die Sperre verlangt keine lauten Drittel.
    // Neue Seiten brauchen eine Hauptidee und ein Merk-Urteil des Kritikers; bleibt es in allen Runden „langweilig“, ehrlich sagen.
    if (!umbau && !schnell) {
      const arbeit = join(wurzel, name, "arbeit");
      // Erst Entwurf, dann bauen – auch bei „mach einfach“ (Simon, 10.12.2026): Bildserie des Durchstichs in arbeit/entwurf/
      // Ältere Seiten (Hauptidee älter als 6 Stunden) brauchen für eine Korrektur keinen neuen Entwurf (Review 3.75).
      const hauptidee = join(arbeit, "hauptidee.md");
      const neueSeite = !existsSync(hauptidee) || jetzt - statSync(hauptidee).mtimeMs < 6 * 3600 * 1000;
      if (neueSeite && ![join(arbeit, "entwurf"), join(arbeit, "richtungen")].some((o) => finde(o, (f) => /\.(png|jpe?g|webp)$/i.test(f)).length)) offen.push(`${relative(cwd, site)} (kein Entwurf in arbeit/richtungen/ oder arbeit/entwurf/ – drei erste Bildschirme nach dem Design-Skill bauen und fotografieren, bei 3D-Momenten den Durchstich, Bildserie mit ablauf.mjs dorthin und Simon zeigen, auch bei „mach einfach“)`);
      // Blindvergleich gegen ein Spitzen-Vorbild (3.81, Simon 13.12.2026: „haut mich alles nicht so um“): Der Kritiker sieht
      // nur ein A/B-Blatt (fach/video/scripts/massstab.py), ohne zu wissen, welche Seite unsere ist. Nur ein Urteil, das
      // zum Blatt passt (schluessel.json), zählt. Nicht erreicht → nicht „fertig“, sondern ehrlich mit dem Blatt melden.
      // Nur bei einem 3D-Moment: vorab gerenderte Fahrt in site/ oder 3D/Kamerafahrt/Reise in hauptidee.md (Review 3.81).
      let idee = ""; try { idee = readFileSync(hauptidee, "utf8"); } catch {}
      const dreiD = finde(site, (n) => n === "fahrt.json").length > 0 || /\b3D\b|Blender|Kamerafahrt|Erklär-Reise|three\.js|WebGL/i.test(idee);
      if (neueSeite && vorbilder >= 3 && dreiD) {
        const mo = join(arbeit, "massstab");
        let erg = null;
        try {
          erg = JSON.parse(readFileSync(join(mo, "massstab.json"), "utf8"));
          const s = JSON.parse(readFileSync(join(mo, "schluessel.json"), "utf8"));
          if (createHash("sha256").update(`${s.salz}:kandidat=${erg.kandidat_seite}`).digest("hex") !== s.pruefsumme) erg = null;
        } catch { erg = null; }
        if (!erg) offen.push(`${relative(cwd, site)} (kein Blindvergleich in arbeit/massstab/ – massstab.py blatt mit den Bildern des Moments gegen das stärkste Vorbild, website-kritiker urteilt nur über blatt.jpg, dann massstab.py urteil; fach/website/wissen/abgabe.md Abschnitt 5)`);
        else if (erg.erreicht !== true && !(existsSync(join(arbeit, "ehrlich.md")) && readFileSync(join(arbeit, "ehrlich.md"), "utf8").trim().length > 40)) offen.push(`${relative(cwd, site)} (Blindvergleich: Vorbild-Niveau NICHT erreicht – Moment verbessern (Rendergüte, Licht, Material) und neu vergleichen, oder in arbeit/ehrlich.md begründen und Simon „Entwurf, Vorbild-Niveau nicht erreicht“ mit blatt.jpg melden)`);
      }
      if (!existsSync(join(arbeit, "hauptidee.md"))) offen.push(`${relative(cwd, site)} (keine arbeit/hauptidee.md – den einen Moment festlegen, den man sich merkt, handwerk.md Abschnitt 1b)`);
      if (kritik) {
        const urteile = readdirSync(runden).map((r) => join(runden, r, "kritik.md")).filter((k) => existsSync(k))
          .map((k) => (readFileSync(k, "utf8").match(/Merk-Urteil:\s*\**\s*(merkt man sich|langweilig)/i) || [])[1]?.toLowerCase()).filter(Boolean);
        if (!urteile.length) offen.push(`${relative(cwd, site)} (Kritik ohne Merk-Urteil – website-kritiker muss mit „Merk-Urteil: merkt man sich“ oder „Merk-Urteil: langweilig“ beginnen)`);
        else if (!urteile.includes("merkt man sich") && !existsSync(join(arbeit, "ehrlich.md")))
          offen.push(`${relative(cwd, site)} (der Kritiker nennt jede Runde „langweilig“ – am Moment arbeiten, nicht an Details; nach 3 Runden in arbeit/ehrlich.md begründen und Simon ehrlich sagen)`);
      }
    }
    // Müll im Projekt (SFH: eingecheckte __pycache__-Datei)
    const muell = finde(join(wurzel, name), (n) => n === "__pycache__" || n === ".DS_Store" || /\.pyc$/.test(n));
    if (muell.length) offen.push(`${relative(cwd, join(wurzel, name))} (Müll im Projekt: ${muell.slice(0, 2).map((m) => relative(cwd, m)).join(", ")} – löschen und in .gitignore aufnehmen)`);
  }
  if (!offen.length) return null;
  if (nurSchnell) return `Website-Abschluss: ${offen.slice(0, 4).join("; ")}. Vor „fertig“ im schnellen Weg: pruefen.mjs (P0 beheben), leistung.mjs, recht.mjs ` +
    "nach der letzten Änderung, 3 Vorbilder. Kein Kritiker, keine neue Runde. Kann etwas davon nicht laufen, sag ehrlich, was und warum.";
  return `Website-Abschluss: ${offen.slice(0, 4).join("; ")}. Vor „fertig“: ` +
    "mindestens 3 Vorbilder fotografieren, node <Plugin>/fach/website/scripts/pruefen.mjs website/<name>/site, P0 beheben, Bildschirmfotos ansehen, node <Plugin>/fach/website/scripts/leistung.mjs (Handy ≥ 90), bei neuen Seiten arbeit/hauptidee.md schreiben, den Agenten website-kritiker rufen und seine Antwort (mit Merk-Urteil) als arbeit/runden/<n>/kritik.md sichern, Unterlagen (QUELLEN.md, Design-Notizen) mit anpassen. " +
    "Kann etwas davon nicht laufen, sag ehrlich, was und warum.";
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
