#!/usr/bin/env node
// Echte Landkarte als Bild für die Vorlage „karte“: einmal beim Bauen geholt, zur Laufzeit kein fremder Server.
// karte_bild.mjs <ziel.jpg> --punkte punkte.json [--groesse 1040x860] [--grund f2f0ea] [--rand 90]
// punkte.json: [{"id":"moser","lng":11.9,"lat":48.3}, …]. Daneben entsteht <ziel>.json mit der Lage jedes Punkts in Prozent.
// Karten: OpenFreeMap (frei, auch gewerblich), Daten OpenStreetMap. Der Quellenvermerk in der Vorlage muss stehen bleiben.
// Nie echte Kundenadressen eingeben, ohne dass der Auftrag es verlangt: der Kartenausschnitt wird beim Anbieter abgerufen.
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
const [ziel, ...r] = process.argv.slice(2);
const o = (n, s) => { const i = r.indexOf("--" + n); return i < 0 ? s : r[i + 1]; };
if (!ziel || !o("punkte")) { console.error("Aufruf: karte_bild.mjs <ziel.jpg> --punkte punkte.json"); process.exit(2); }
const punkte = JSON.parse(readFileSync(o("punkte"), "utf8")), [b, h] = o("groesse", "1040x860").split("x").map(Number);
let pw; for (const von of [import.meta.url, process.cwd() + "/", "/opt/node22/lib/node_modules/"]) { try { pw = createRequire(von)("playwright"); break; } catch {} }
if (!pw) { console.error("Playwright fehlt"); process.exit(2); }
const browser = await pw.chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
try {
  const p = await browser.newPage({ viewport: { width: b, height: h }, deviceScaleFactor: 2 });
  await p.setContent(`<style>body{margin:0}#k{width:${b}px;height:${h}px}</style><div id="k"></div>`);
  await p.addScriptTag({ url: "https://cdn.jsdelivr.net/npm/maplibre-gl@5/dist/maplibre-gl.js" });
  const lage = await p.evaluate(async ({ punkte, rand, grund }) => {
    const s = await (await fetch("https://tiles.openfreemap.org/styles/positron")).json();
    for (const l of s.layers) {   // Grund in der Farbe der Seite, Wasser und Wald leise, Straßen weiß
      if (l.type === "background") l.paint = { "background-color": "#" + grund };
      if (/water/.test(l.id) && l.type === "fill") l.paint = { "fill-color": "#c3d5dc" };
      if (/wood|park|forest/.test(l.id) && l.type === "fill") l.paint = { "fill-color": "#dde3d3" };
    }
    s.layers = s.layers.filter((l) => !/poi|airport|highway-shield|highway_name|label_other|label_village/.test(l.id));
    const g = new maplibregl.LngLatBounds(); punkte.forEach((q) => g.extend([q.lng, q.lat]));
    const m = new maplibregl.Map({ container: "k", style: s, bounds: g, fitBoundsOptions: { padding: rand, maxZoom: 14 }, attributionControl: false, fadeDuration: 0, interactive: false });
    const fehler = []; m.on("error", (e) => fehler.push(String(e.error?.message || e.error || "unbekannt")));
    await new Promise((ok, nein) => { m.once("idle", ok); setTimeout(() => nein(new Error("Karte lädt nicht")), 40000); });
    if (fehler.length) throw new Error("Kacheln fehlen: " + fehler[0]);
    const c = m.getContainer();
    return punkte.map((q) => { const x = m.project([q.lng, q.lat]); return { id: q.id, x: +(x.x / c.clientWidth * 100).toFixed(2), y: +(x.y / c.clientHeight * 100).toFixed(2) }; });
  }, { punkte, rand: +o("rand", 90), grund: o("grund", "f2f0ea") });
  await p.screenshot({ path: ziel, type: "jpeg", quality: 82 });
  writeFileSync(ziel + ".json", JSON.stringify(lage)); console.log(JSON.stringify(lage));
} catch (e) { console.error("Karte nicht geholt: " + e.message.split("\n")[0]); process.exitCode = 1; } finally { await browser.close(); }
