#!/usr/bin/env node
// PreToolUse: die Fach-Sperren (Website, CI, Spiel, Video) in einem Node-Aufruf statt vier.
// Jede Fach-Sperre gilt nur in ihrem Arbeitsordner (website/, ci/<name>/, spiele/, video/) bzw. bei ihren Befehlen.
// Veröffentlichen prüft sie nicht mehr: das macht die eine Veröffentlichen-Sperre (scripts/deploy_sperre.py).
// Strengstes Urteil gewinnt (deny vor ask vor allow). Fehler in einer Fach-Sperre lassen durch (nie blockierend).
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HIER = dirname(fileURLToPath(import.meta.url));
const FAECHER = [["website", "Website-Sperre"], ["ci", "CI-Sperre"], ["spiel", "Spiele-Sperre"], ["video", "Video-Sperre"]];

export async function pruefeAlle(eingabe) {
  const urteile = [];
  for (const [fach, name] of FAECHER) {
    const datei = join(HIER, fach, "hooks", "sperre.mjs");
    if (!existsSync(datei)) continue;
    try {
      const g = (await import(pathToFileURL(datei).href)).pruefe(eingabe);
      if (!g) continue;
      const u = typeof g === "string" ? { art: "deny", grund: g } : g;
      urteile.push({ art: u.art, grund: `${name}: ${u.grund}` });
    } catch {}
  }
  for (const art of ["deny", "ask", "allow"]) { const u = urteile.find((x) => x.art === art); if (u) return u; }
  return null;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  let roh = "";
  process.stdin.on("data", (d) => (roh += d));
  process.stdin.on("end", async () => {
    let eingabe = {};
    try { eingabe = JSON.parse(roh || "{}"); } catch { process.exit(0); }
    const u = await pruefeAlle(eingabe);
    if (u) process.stdout.write(JSON.stringify({ hookSpecificOutput: { hookEventName: "PreToolUse", permissionDecision: u.art, permissionDecisionReason: u.grund } }));
    process.exit(0);
  });
}
