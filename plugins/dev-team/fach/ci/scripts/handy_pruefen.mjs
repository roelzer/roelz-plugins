#!/usr/bin/env node
// Handy-Prüfung einer Lieferdatei (Routen-Seite, Brandbook): iPhone-Profil (ganze Seite) und abgeschottete Vorschau
// (<iframe sandbox="allow-scripts" srcdoc>, wie in der Claude-App). Meldet Skriptfehler, waagrechtes Scrollen,
// Bilder, die nicht laden, die Dateigröße und interne Sätze (Training, Simon, Prüfskripte; scripts/intern.mjs).
//
// Aufruf:  node handy_pruefen.mjs <seite.html> <zielordner>
// Ergebnis: <ziel>/handy-voll.png, handy-01…png (Bildschirme), iframe.png; Exit 1 bei FEHLER.
// Probelauf Schreinerei: loading="lazy" ließ Mockups leer, ein iframe mit file:// blieb weiß – beides fängt das hier.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { blindtestStand, interneSaetze, sichtbarerText, wettbewerbBelegt } from "./intern.mjs";

const require = createRequire(import.meta.url);
let pw;
for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }

const [seite, ziel] = process.argv.slice(2);
if (!seite || !ziel) { console.error("Aufruf: node handy_pruefen.mjs <seite.html> <zielordner>"); process.exit(2); }
fs.mkdirSync(ziel, { recursive: true });
const html = fs.readFileSync(seite, "utf8");
const fehler = [], hinweise = [];
const mb = fs.statSync(seite).size / 1e6;
if (mb > 3) fehler.push(`Datei ${mb.toFixed(2)} MB (höchstens 3)`);
if (/loading\s*=\s*["']lazy/i.test(html)) fehler.push('loading="lazy" – eingebettete Bilder laden in Vorschau und Bildschirmfoto nicht zuverlässig, weglassen');
// Kundenseite ohne interne Sätze (Kritik c2: „Simon war nicht erreichbar“ im Kopf)
for (const f of interneSaetze(sichtbarerText(html), { wettbewerb: wettbewerbBelegt(seite) })) fehler.push("interner Satz auf der Kundenseite – " + f);
for (const f of blindtestStand(seite)) fehler.push(f);   // 0.5.0: Blindtest vor dem Seitenbau
if (/(src|href)\s*=\s*["']https?:\/\//i.test(html)) fehler.push("lädt von fremden Servern (src/href mit http)");

const browser = await pw.chromium.launch();
const ctx = await browser.newContext({ ...pw.devices["iPhone 13"] });
const p = await ctx.newPage();
p.on("pageerror", (e) => fehler.push("Skriptfehler: " + e.message));
await p.goto(pathToFileURL(path.resolve(seite)).href, { waitUntil: "load" });
await p.waitForTimeout(400);
const m = await p.evaluate(() => ({
  breite: document.documentElement.scrollWidth, sicht: innerWidth, hoehe: document.documentElement.scrollHeight,
  kaputt: [...document.images].filter((i) => !i.complete || i.naturalWidth === 0).map((i) => i.alt || i.src.slice(0, 40)),
}));
if (m.breite > m.sicht + 1) fehler.push(`waagrechtes Scrollen am Handy (${m.breite} px statt ${m.sicht})`);
if (m.kaputt.length) fehler.push(`${m.kaputt.length} Bild(er) laden nicht: ${m.kaputt.slice(0, 3).join(", ")}`);
await p.screenshot({ path: path.join(ziel, "handy-voll.png"), fullPage: true });
for (let y = 0, i = 1; y < m.hoehe && i <= 8; y += Math.max(844, Math.round(m.hoehe / 8)), i++) {
  await p.evaluate((yy) => scrollTo(0, yy), y);
  await p.screenshot({ path: path.join(ziel, `handy-${String(i).padStart(2, "0")}.png`) });
}
// Abgeschottete Vorschau wie in der Claude-App
const q = await browser.newPage({ viewport: { width: 390, height: 844 } });
await q.setContent('<iframe sandbox="allow-scripts" style="width:390px;height:844px;border:0"></iframe>');
await q.$eval("iframe", (f, h) => { f.srcdoc = h; }, html);
await q.waitForTimeout(1200);
const leer = await q.frames()[1]?.evaluate(() => document.body && document.body.innerText.trim().length < 20).catch(() => true);
if (leer) fehler.push("in der abgeschotteten Vorschau (iframe sandbox) bleibt die Seite leer");
await q.screenshot({ path: path.join(ziel, "iframe.png") });
await browser.close();
console.log(`${seite}: ${mb.toFixed(2)} MB, Handy ${m.sicht}×${m.hoehe} px`);
for (const h of hinweise) console.log("HINWEIS:", h);
for (const f of fehler) console.log("FEHLER:", f);
console.log(fehler.length ? `${fehler.length} FEHLER – Bilder in ${ziel} ansehen` : `ok – Bilder in ${ziel} ansehen`);
process.exit(fehler.length ? 1 : 0);
