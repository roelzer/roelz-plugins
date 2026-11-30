#!/usr/bin/env node
// Stop-Sperre des CI-Bauers: kein „fertig“, solange
//  - ein Logo (arbeit/routen/<r>/logo/*.svg, marke/logo/digital/*.svg) ungeprüft ist oder seine Prüfung einen P0 hat
//    (logo_pruefen.py schreibt arbeit/pruefung/logo-*.json),
//  - die Routen-Seite fehlt Markenvorrecherche je Route mit „keine Rechtsprüfung“ (P11), ist über 3 MB oder
//    ohne Kritik (arbeit/kritik/*.md),
//  - marke/ geändert wurde, aber die Paketprüfung (arbeit/pruefung/paket.json) fehlt, alt oder unvollständig ist.
// Vorbild: Abschluss-Sperre des Website-Bauers. Läuft nur einmal je Stopp (stop_hook_active).
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, resolve } from "node:path";

const NIE = new Set(["node_modules", ".git", ".cache", "__pycache__"]);

function dateien(ordner, test, tiefe = 0, liste = []) {
  if (tiefe > 8 || !existsSync(ordner)) return liste;
  for (const name of readdirSync(ordner)) {
    if (NIE.has(name)) continue;
    const p = join(ordner, name);
    let s; try { s = statSync(p); } catch { continue; }
    if (s.isDirectory()) dateien(p, test, tiefe + 1, liste);
    else if (test(name, p)) liste.push({ p, t: s.mtimeMs, groesse: s.size });
  }
  return liste;
}

function pruefungen(arbeit) {
  // Pfad → {t, ok} aus allen logo-*.json
  const stand = new Map();
  for (const j of dateien(join(arbeit, "pruefung"), (n) => /^logo-.*\.json$/.test(n))) {
    let d; try { d = JSON.parse(readFileSync(j.p, "utf8")); } catch { continue; }
    for (const e of d.dateien || []) {
      const p = resolve(e.datei || "");
      const alt = stand.get(p);
      if (!alt || alt.t < j.t) stand.set(p, { t: j.t, ok: e.ok === true });
    }
  }
  return stand;
}

export function pruefe(eingabe, jetzt = Date.now()) {
  if (eingabe.stop_hook_active) return null;
  const cwd = eingabe.cwd || process.cwd();
  const wurzel = join(cwd, "ci");
  if (!existsSync(wurzel)) return null;
  const offen = [];
  for (const name of readdirSync(wurzel)) {
    const auftrag = join(wurzel, name), arbeit = join(auftrag, "arbeit"), marke = join(auftrag, "marke");
    if (!existsSync(arbeit) && !existsSync(marke)) continue;
    const alle = dateien(auftrag, () => true);
    const neu = Math.max(0, ...alle.map((d) => d.t));
    if (!neu || jetzt - neu > 6 * 3600 * 1000) continue;
    const rel = (p) => relative(cwd, p);
    // 1. Logos geprüft und ohne P0
    const stand = pruefungen(arbeit);
    const logos = [
      ...dateien(join(arbeit, "routen"), (n, p) => /\.svg$/i.test(n) && /[\\/]logo[\\/][^\\/]+$/.test(p)),
      ...dateien(join(marke, "logo", "digital"), (n) => /\.svg$/i.test(n)),
    ];
    const ungeprueft = logos.filter((l) => { const s = stand.get(resolve(l.p)); return !s || s.t + 1000 < l.t; });
    const rot = logos.filter((l) => { const s = stand.get(resolve(l.p)); return s && s.t + 1000 >= l.t && !s.ok; });
    if (ungeprueft.length) offen.push(`${ungeprueft.length} Logo(s) ungeprüft, z. B. ${rel(ungeprueft[0].p)} – python3 <Plugin>/scripts/logo_pruefen.py <ordner>`);
    if (rot.length) offen.push(`${rot.length} Logo(s) mit P0, z. B. ${rel(rot[0].p)} – beheben oder Route verwerfen`);
    // 2. Routen-Seite (Stopp 1)
    const routenSeite = [join(arbeit, "routen", "routen.html"), join(arbeit, "routen.html")].find((p) => existsSync(p));
    if (routenSeite) {
      const mb = statSync(routenSeite).size / 1e6;
      if (mb > 3) offen.push(`${rel(routenSeite)} hat ${mb.toFixed(1)} MB (höchstens 3) – python3 <Plugin>/scripts/einbetten.py mit kleinerer --breite`);
      const routen = existsSync(join(arbeit, "routen")) ? readdirSync(join(arbeit, "routen")).filter((r) => existsSync(join(arbeit, "routen", r, "logo"))) : [];
      for (const r of routen) {
        const prot = join(arbeit, "markenrecherche", `${r}.md`);
        if (!existsSync(prot)) offen.push(`Markenvorrecherche fehlt: ${rel(prot)} (P11, vorlagen/markenrecherche.md)`);
        else if (!/keine\s+Rechtspr(ü|ue)fung/i.test(readFileSync(prot, "utf8"))) offen.push(`${rel(prot)} ohne den Satz „keine Rechtsprüfung“ (P11)`);
      }
      const kritik = dateien(join(arbeit, "kritik"), (n) => /\.md$/.test(n));
      if (!kritik.length) offen.push(`keine Kritik in ${rel(join(arbeit, "kritik"))}/ – Agent ci-kritiker rufen und seine Antwort dort sichern`);
    }
    // 3. Paket vollständig (P5, P7)
    const markeDateien = alle.filter((d) => d.p.startsWith(marke + "/") || d.p.startsWith(marke + "\\"));
    if (markeDateien.length) {
      const neuMarke = Math.max(...markeDateien.map((d) => d.t));
      const pj = join(arbeit, "pruefung", "paket.json");
      let ok = false, fehlt = [];
      if (existsSync(pj) && statSync(pj).mtimeMs + 1000 >= neuMarke) {
        try { const d = JSON.parse(readFileSync(pj, "utf8")); ok = d.ok === true; fehlt = d.fehlt || []; } catch {}
        if (!ok) offen.push(`Paket unvollständig (${fehlt.length} fehlen, z. B. ${fehlt[0] || "?"})`);
      } else offen.push(`${rel(marke)} geändert, Paket nicht geprüft – python3 <Plugin>/scripts/logo_pruefen.py --paket ${rel(marke)}`);
    }
  }
  if (!offen.length) return null;
  return `CI-Abschluss: ${offen.slice(0, 5).join("; ")}. Vor „fertig“ bzw. vor Stopp 1/2: Logos prüfen (P0 beheben), ` +
    "je gezeigter Route ein Markenvorrecherche-Protokoll, Routen-Seite unter 3 MB, ci-kritiker rufen und sichern, " +
    "bei der Abgabe das Paket prüfen. Kann etwas davon nicht laufen, sag ehrlich, was und warum.";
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
