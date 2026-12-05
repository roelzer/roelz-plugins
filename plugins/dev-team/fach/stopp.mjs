#!/usr/bin/env node
// Stop: die Abschluss-Sperren der Fächer (Website, CI, Spiel, Video) in einem Node-Aufruf – kein „fertig“, solange
// eine Seite, ein Logo-Paket, ein Spiel oder ein Video ungeprüft ist. Jede gilt nur, wenn ihr Arbeitsordner im
// Projekt liegt, und nur einmal je Stopp (stop_hook_active). Fehler lassen durch.
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HIER = dirname(fileURLToPath(import.meta.url));

export async function pruefeAlle(eingabe) {
  const gruende = [];
  for (const fach of ["website", "ci", "spiel", "video"]) {
    const datei = join(HIER, fach, "hooks", "abschluss.mjs");
    if (!existsSync(datei)) continue;
    try { const g = (await import(pathToFileURL(datei).href)).pruefe(eingabe); if (g) gruende.push(g); } catch {}
  }
  return gruende.length ? gruende.join("\n\n") : null;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  let roh = "";
  process.stdin.on("data", (d) => (roh += d));
  process.stdin.on("end", async () => {
    let eingabe = {};
    try { eingabe = JSON.parse(roh || "{}"); } catch { process.exit(0); }
    const g = await pruefeAlle(eingabe);
    if (g) process.stdout.write(JSON.stringify({ decision: "block", reason: g }));
    process.exit(0);
  });
}
