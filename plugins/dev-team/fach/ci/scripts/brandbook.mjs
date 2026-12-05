#!/usr/bin/env node
// Brandbook: HTML (handytauglich, eine Datei) → PDF mit Playwright (Chromium), dazu Vorschaubilder der Seiten.
//
// Aufruf:  node brandbook.mjs <brandbook.html> [ziel.pdf] [--format A4|A4quer] [--bilder <ordner>]
//
// Das HTML gestaltest du je Marke neu (vorlagen/brandbook/ gibt nur die Kapitel vor). Für den Druck:
//   @page { size: A4; margin: 0 }  und je Kapitel  section { box-sizing: border-box; break-after: page; height: 297mm; overflow: hidden }
// Das Skript blockt jede Anfrage an fremde Server (Lieferdatei muss eigenständig sein) und meldet sie als FEHLER.
// Ehrlich: Chromium-PDFs sind RGB. Für die Druckerei zählen die Druck-PDFs der Logos (Inkscape), nicht das Brandbook.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
let pw;
for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }

const args = process.argv.slice(2);
if (!args[0]) { console.error("Aufruf: node brandbook.mjs <brandbook.html> [ziel.pdf] [--format A4|A4quer] [--bilder <ordner>]"); process.exit(2); }
const quelle = path.resolve(args[0]);
const ziel = args[1] && !args[1].startsWith("--") ? path.resolve(args[1]) : quelle.replace(/\.html?$/i, ".pdf");
const opt = (n, d) => { const i = args.indexOf(n); return i > -1 ? args[i + 1] : d; };
const format = opt("--format", null);
const bilder = opt("--bilder", null);

const browser = await pw.chromium.launch();
const fremd = [];
const ctx = await browser.newContext();
await ctx.route("**/*", (r) => { const u = r.request().url(); if (/^(file|data|blob|about):/.test(u)) return r.continue(); fremd.push(u); return r.abort(); });
const page = await ctx.newPage();
const fehler = [];
page.on("pageerror", (e) => fehler.push(e.message));
await page.goto(pathToFileURL(quelle).href, { waitUntil: "load" });
await page.evaluate(() => document.fonts.ready);
await page.emulateMedia({ media: "print" });
const pdfOpt = { path: ziel, printBackground: true, preferCSSPageSize: !format };
if (format === "A4") pdfOpt.format = "A4";
if (format === "A4quer") { pdfOpt.format = "A4"; pdfOpt.landscape = true; }
await page.pdf(pdfOpt);
const seiten = (fs.readFileSync(ziel).toString("latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
if (bilder) {
  // Handy-Ansicht für die Durchsicht (Simon liest das HTML am Handy)
  fs.mkdirSync(bilder, { recursive: true });
  await page.emulateMedia({ media: "screen" });
  await page.setViewportSize({ width: 390, height: 844 });
  const hoehe = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0, i = 1; y < hoehe && i <= 12; y += 844 * 2, i++) {
    await page.evaluate((yy) => window.scrollTo(0, yy), y);
    await page.screenshot({ path: path.join(bilder, `handy-${String(i).padStart(2, "0")}.png`) });
  }
}
await browser.close();
const kb = Math.round(fs.statSync(ziel).size / 1024);
console.log(`PDF: ${ziel} (${seiten} Seiten, ${kb} KB)`);
for (const f of fehler) console.log("FEHLER Skript:", f);
for (const u of [...new Set(fremd)]) console.log("FEHLER fremder Server (blockiert):", u);
process.exit(fremd.length || fehler.length ? 1 : 0);
