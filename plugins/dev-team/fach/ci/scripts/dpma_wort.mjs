#!/usr/bin/env node
// Markenvorrecherche, Wortteil: DPMAregister-Basisrecherche per Playwright, eine Suche je Nizza-Klasse.
// Gibt Tabellenzeilen für vorlagen/markenrecherche.md aus und legt je Klasse ein Bildschirmfoto ab.
//
// Aufruf:  node dpma_wort.mjs "<Wort>" <klassen, z. B. 29,30,31> <zielordner>
//
// Probelauf Hofladen (30.11.2026): Das Formular lud in 3 von 5 Versuchen, sonst leere Seite (Bot-Sperre vermutet).
// Das Feld „Klasse(n)“ nimmt nur EINE Klasse ohne Fehler („29,31“ → „Klasse(n) ungültig“), darum je Klasse eine Suche.
// Lädt das Formular nicht, steht „nicht geprüft“ da – nie aus dem Gedächtnis ergänzen. Bildsuche, TMview und WIPO
// macht dieses Skript nicht. Ergebnis ist eine Vorrecherche, keine Rechtsprüfung.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
let pw;
for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }

const [wort, klassenArg, ziel] = process.argv.slice(2);
if (!wort || !klassenArg || !ziel) { console.error('Aufruf: node dpma_wort.mjs "<Wort>" <29,30,31> <zielordner>'); process.exit(2); }
fs.mkdirSync(ziel, { recursive: true });
const klassen = klassenArg.split(",").map((k) => k.trim()).filter(Boolean);
const browser = await pw.chromium.launch();

async function suche(klasse) {
  const p = await browser.newPage({ viewport: { width: 1300, height: 1400 } });
  try {
    await p.goto("https://register.dpma.de/DPMAregister/marke/einsteiger", { waitUntil: "load", timeout: 30000 });
    await p.waitForSelector("#marke", { timeout: 20000 });
    await p.fill("#marke", wort);
    await p.fill("#klassen", klasse);
    await Promise.all([p.waitForLoadState("load"), p.click("input[type=submit], button[type=submit] >> nth=0").catch(() => p.press("#marke", "Enter"))]);
    await p.waitForTimeout(3000);
    const text = await p.evaluate(() => document.body.innerText);
    if (/ungültig/i.test(text) && !/Trefferliste/.test(text)) return { fehler: "Formular meldet Fehler: " + (text.match(/[^\n]*ungültig[^\n]*/) || [""])[0] };
    const anzahl = (text.match(/Trefferliste:\s*(\d+)\s*Treffer/) || [])[1] ?? (/keine Treffer/i.test(text) ? "0" : null);
    const zeilen = await p.$$eval("table tr", (r) => r.slice(1, 31).map((x) => x.innerText.replace(/in Auswahl übernehmen/g, "").replace(/\s+/g, " ").trim()));
    const bild = path.join(ziel, `dpma-${wort.replace(/[^\wäöüÄÖÜß-]+/g, "_")}-${klasse}.png`);
    await p.evaluate(() => scrollTo(0, 0));
    await p.screenshot({ path: bild });
    if (anzahl === null) return { fehler: "keine Trefferliste erkannt (Bild ansehen)", bild };
    return { anzahl, zeilen, bild };
  } catch (e) {
    return { fehler: "Formular lud nicht (" + e.message.split("\n")[0].slice(0, 80) + ")" };
  } finally { await p.close(); }
}

console.log(`| Datenbank | Suche | Treffer | Einschätzung |\n|---|---|---|---|`);
for (const k of klassen) {
  let r;
  for (let v = 0; v < 3; v++) { r = await suche(k); if (!r.fehler) break; }
  if (r.fehler) { console.log(`| DPMAregister | Wort „${wort}“, Klasse ${k} | – | nicht geprüft (${r.fehler}) |`); continue; }
  const liste = r.zeilen.filter(Boolean).join("; ").slice(0, 900);
  console.log(`| DPMAregister | Wort „${wort}“, Klasse ${k} (Bild: ${path.basename(r.bild)}) | ${r.anzahl} Treffer${liste ? ": " + liste : ""} | <selbst einschätzen: auffällig / nicht auffällig> |`);
}
await browser.close();
console.log("\nVorrecherche, keine Rechtsprüfung. Bildklassen, Bildähnlichkeit, TMview und WIPO fehlen noch.");
