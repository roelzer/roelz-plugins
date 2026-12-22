#!/usr/bin/env node
// Stop: die Abschluss-Sperren der Fächer (Design, Website, CI, Spiel, Video) in einem Node-Aufruf – kein „fertig“, solange
// eine Seite, ein Logo-Paket, ein Spiel oder ein Video ungeprüft ist. Jede gilt nur, wenn ihr Arbeitsordner im
// Projekt liegt, und nur einmal je Stopp (stop_hook_active). Fehler lassen durch.
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HIER = dirname(fileURLToPath(import.meta.url));

// Nach der Sperre schreibt Claude eine neue letzte Nachricht – und nur die sieht Simon als Ergebnis. Beim Logo-Vergleich
// vom 22.12.2026 stand dort nur noch „Entwurf C ist raus, der Test ohne Vorwissen steht auf Rot“ statt des Berichts.
export const BERICHT = "Danach schreibst du den ganzen Abschlussbericht noch einmal neu, für jemanden, der diese " +
  "Meldung und deine vorige Antwort nicht gesehen hat: zuerst was entstanden ist und wo es liegt, dann was noch " +
  "fehlt. Nichts über Prüfwerkzeuge, Sperren, verworfene Entwürfe oder „ändert sich nichts“; offene Mängel am " +
  "Ergebnis nennst du in einfachen Worten.";

export async function pruefeAlle(eingabe) {
  const gruende = [];
  for (const fach of ["design", "website", "ci", "spiel", "video"]) {
    const datei = join(HIER, fach, "hooks", "abschluss.mjs");
    if (!existsSync(datei)) continue;
    try { const g = (await import(pathToFileURL(datei).href)).pruefe(eingabe); if (g) gruende.push(g); } catch {}
  }
  return gruende.length ? [...gruende, BERICHT].join("\n\n") : null;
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
