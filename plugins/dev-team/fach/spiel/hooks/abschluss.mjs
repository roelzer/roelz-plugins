#!/usr/bin/env node
// Stop-Sperre des Spiele-Bauers: Ein geändertes Spiel darf nicht als fertig gemeldet werden, solange scripts/spielpruefen.mjs
// es nicht geprüft hat (arbeit/pruefung.json neuer als die neueste Spieldatei). Probelauf 24.11.2026: Bildrate, Einbetten
// und Hochkant wurden ohne Pflichtschritt nie geprüft. Läuft nur einmal je Stopp (stop_hook_active), nie in Schleife.
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

const NIE = new Set(["node_modules", ".git", "arbeit"]);
function neueste(ordner, tiefe = 0) {
  let zeit = 0;
  if (tiefe > 6 || !existsSync(ordner)) return 0;
  for (const name of readdirSync(ordner)) {
    if (NIE.has(name)) continue;
    const p = join(ordner, name);
    let s; try { s = statSync(p); } catch { continue; }
    zeit = Math.max(zeit, s.isDirectory() ? neueste(p, tiefe + 1) : s.mtimeMs);
  }
  return zeit;
}

export function pruefe(eingabe, jetzt = Date.now()) {
  if (eingabe.stop_hook_active) return null;
  const cwd = eingabe.cwd || process.cwd();
  const wurzel = join(cwd, "spiele");
  if (!existsSync(wurzel)) return null;
  const offen = [];
  for (const name of readdirSync(wurzel)) {
    const spiel = join(wurzel, name);
    if (!existsSync(join(spiel, "index.html"))) continue;
    const geaendert = neueste(spiel);
    if (!geaendert || jetzt - geaendert > 6 * 3600 * 1000) continue;
    const pruefung = join(spiel, "arbeit", "pruefung.json");
    const zeit = existsSync(pruefung) ? statSync(pruefung).mtimeMs : 0;
    // Erst Entwurf, dann bauen – auch bei „mach einfach“ (Simon, 10.12.2026): ein neues Spiel (arbeit/idee.md in den letzten
    // 6 Stunden geschrieben) hat die Skizze. Reparaturen älterer Spiele berühren idee.md nicht und bleiben frei (Review 3.75).
    const idee = join(spiel, "arbeit", "idee.md");
    // Schneller Weg (3.93): „umfang: schnell“ zeigt statt der Ideen-Skizze das Blatt mit echten Spielbildern (spiel.mjs foto).
    let schnell = false;
    try { const u = readFileSync(join(spiel, "arbeit", "umfang.md"), "utf8"); schnell = /^\s*umfang:\s*schnell/im.test(u) && !/^\s*umfang:\s*(gr(ü|ue)ndlich|voll)/im.test(u); } catch {}
    if (schnell && !existsSync(join(spiel, "arbeit", "fotos", "blatt.jpg")))
      offen.push(`${relative(cwd, spiel)} (keine arbeit/fotos/blatt.jpg – node <Plugin>/fach/spiel/scripts/spiel.mjs foto, ansehen, Simon zeigen)`);
    if (!schnell && existsSync(idee) && jetzt - statSync(idee).mtimeMs < 6 * 3600 * 1000 && !existsSync(join(spiel, "arbeit", "ideen.html")))
      offen.push(`${relative(cwd, spiel)} (keine arbeit/ideen.html – erst die 2–3 Ideen als anklickbare Skizze zeigen, auch bei „mach einfach“)`);
    if (geaendert > zeit + 1000) offen.push(`${relative(cwd, spiel)} (ungeprüft)`);
    else if (!existsSync(join(spiel, "arbeit", "leistung.json"))) offen.push(`${relative(cwd, spiel)} (keine arbeit/leistung.json)`);
  }
  if (!offen.length) return null;
  return `Spiele-Abschluss: ${offen.slice(0, 3).join("; ")}. Vor der Übergabe: node <Plugin>/fach/spiel/scripts/spielpruefen.mjs spiele/<name> spiele/<name>/arbeit --bot, ` +
    "FEHLER beheben, Fotos ansehen, im gründlichen Weg den Agenten spiele-pruefer rufen. Kann etwas davon nicht laufen, sag ehrlich, was und warum.";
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
