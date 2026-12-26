#!/usr/bin/env node
// Stop-Sperre des Design-Skills für Apps und Werkzeuge (Ordner design/): ein Entwurf ist erst fertig, wenn die drei
// Richtungen als Bilder da sind, Vorbilder angesehen wurden und der KI-Look nach der letzten Änderung geprüft ist.
// Simon, 22.12.2026: „alles, was KI-typisch is, muss raus“ und Vorbilder „vor 2.“ (vor den Richtungen).
// Website, Logo, Spiel und Video haben eigene Sperren. Gilt nur für einen neuen Referenz-Bildschirm: in Git noch nicht
// eingetragen oder vor höchstens 6 Stunden dazugekommen. Ältere Entwürfe bleiben frei, auch frisch geklont (Dateialter
// „jetzt“) oder bei einer kleinen Korrektur (Review 3.89). Einmal je Stopp.
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { spawnSync } from "node:child_process";

const FRISCH = 6 * 3600 * 1000;
const zeit = (p) => { try { return statSync(p).mtimeMs; } catch { return 0; } };
const liste = (p) => { try { return readdirSync(p); } catch { return []; } };
function neueste(ordner, tiefe = 0) {
  if (tiefe > 4) return 0;
  return Math.max(0, ...liste(ordner).filter((n) => !["node_modules", ".git"].includes(n)).map((n) => {
    const p = join(ordner, n); let s; try { s = statSync(p); } catch { return 0; }
    return s.isDirectory() ? neueste(p, tiefe + 1) : /\.(html|css|js|mjs)$/i.test(n) ? s.mtimeMs : 0;
  }));
}
const bildIn = (ordner, tiefe = 0) => liste(ordner).some((n) => /\.(png|jpe?g|webp)$/i.test(n) || (tiefe < 2 && bildIn(join(ordner, n), tiefe + 1)));

// Wann kam die Datei ins Repo? null = noch nicht eingetragen oder kein Git
function eingetragen(ordner, datei) {
  const r = spawnSync("git", ["log", "--diff-filter=A", "--format=%at", "--", datei], { cwd: ordner, encoding: "utf8", timeout: 5000 });
  const zeiten = r.status === 0 ? r.stdout.trim().split("\n").filter(Boolean).map(Number) : [];
  return zeiten.length ? Math.min(...zeiten) * 1000 : null;
}

export function pruefe(eingabe, jetzt = Date.now()) {
  if (eingabe.stop_hook_active) return null;
  const design = join(eingabe.cwd || process.cwd(), "design");
  const referenz = join(design, "referenz");
  if (!existsSync(join(referenz, "index.html"))) return null;
  const geaendert = neueste(referenz);
  if (jetzt - geaendert > FRISCH) return null;
  const seit = eingetragen(design, "referenz/index.html");
  if (seit !== null && jetzt - seit > FRISCH) return null;
  const fehlt = [];
  // Startvorlage (Skill Schritt 1): sie ersetzt Vorbilder und drei Richtungen, der KI-Look bleibt Pflicht
  const vorlage = (() => { try { return /^(material|foto|karte|leitwarte|modell)$/i.test(readFileSync(join(design, "vorlage.md"), "utf8").trim()); } catch { return false; } })();
  const notiz = (() => { try { return readFileSync(join(design, "vorbilder.md"), "utf8"); } catch { return ""; } })();
  if (!vorlage && !bildIn(join(design, "vorbilder")) && !/ohne netz/i.test(notiz)) fehlt.push("keine angesehenen Vorbilder in design/vorbilder/ (ohne Netz: „ohne Netz nicht gesehen“ in design/vorbilder.md)");
  if (!vorlage && liste(join(design, "richtungen")).filter((n) => /\.html$/i.test(n)).length < 3) fehlt.push("keine drei Richtungen als echte Bildschirme in design/richtungen/");
  const look = join(design, "ki-look.json");
  if (zeit(look) + 1000 < geaendert) fehlt.push("KI-Look nach der letzten Änderung nicht geprüft (design/ki-look.json)");
  else { try { const p0 = JSON.parse(readFileSync(look, "utf8")).p0; if (p0 > 0) fehlt.push(`${p0} KI-Merkmal(e) offen in design/ki-look.json`); } catch { fehlt.push("design/ki-look.json nicht lesbar"); } }
  if (!fehlt.length) return null;
  return `Design-Abschluss: ${fehlt.join("; ")}. Mit Startvorlage genügt ihr Name in design/vorlage.md, sonst wissen/design/ohne-vorlage.md; Prüfung: node <Plugin>/scripts/ki_look.mjs design/referenz design/ki-look.json. Kann etwas davon nicht laufen, sag ehrlich, was und warum.`;
}
