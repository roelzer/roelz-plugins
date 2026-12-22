#!/usr/bin/env node
// KI-Look-Prüfung für jede Oberfläche (App, Werkzeug, Spielmenü, Seite): Bildschirm rendern, messbare KI-Merkmale melden.
// Aufruf: node ki_look.mjs <ordner-mit-index.html | datei.html | http://localhost:3000> <ziel.json>
// Exit 0 = kein P0, 1 = P0 gefunden, 2 = Prüfung nicht möglich (dann keine Zieldatei). Nur lokale Adressen.
import { createRequire } from "node:module";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { stilAnalyse, kiBefunde } from "./ki_merkmale.mjs";

const require = createRequire(import.meta.url);
let pw;
for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }

const [quelle, ziel] = process.argv.slice(2);
if (!quelle || !ziel) { console.error("Aufruf: node ki_look.mjs <ordner|datei.html|http://localhost…> <ziel.json>"); process.exit(2); }
let url = quelle, server = null;
if (/^https?:/.test(quelle)) {
  if (!["localhost", "127.0.0.1"].includes(new URL(quelle).hostname)) { console.error("Nur eigene, lokale Seiten prüfen."); process.exit(2); }
} else {
  const voll = path.resolve(quelle);
  const datei = fs.existsSync(voll) && fs.statSync(voll).isDirectory() ? path.join(voll, "index.html") : voll;
  if (!fs.existsSync(datei)) { console.error("Nicht gefunden: " + datei); process.exit(2); }
  const root = path.dirname(datei);
  const typen = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".jpg": "image/jpeg", ".png": "image/png", ".webp": "image/webp" };
  server = http.createServer((req, res) => {
    let pfad; try { pfad = decodeURIComponent(req.url.split("?")[0]); } catch { res.writeHead(400); return res.end(); }
    const f = path.join(root, pfad);
    if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { "Content-Type": typen[path.extname(f).toLowerCase()] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
  }).listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  url = `http://127.0.0.1:${server.address().port}/${encodeURIComponent(path.basename(datei))}`;
}

let browser;
try { browser = await pw.chromium.launch(); } catch (e) { console.error("Prüfung nicht möglich, Browser startet nicht: " + String(e).split("\n")[0]); process.exit(2); }
let info;
try {
  const seite = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await seite.goto(url, { waitUntil: "load", timeout: 30000 });
  await seite.waitForTimeout(1200);
  info = await stilAnalyse(seite);
} catch (e) { info = { fehler: String(e) }; }
await browser.close();
server?.close();
if (info.fehler) { console.error("Prüfung nicht möglich: " + info.fehler); process.exit(2); }

const befunde = kiBefunde(info);
const p0 = befunde.filter((b) => b.stufe === "P0").length;
fs.mkdirSync(path.dirname(path.resolve(ziel)), { recursive: true });
fs.writeFileSync(ziel, JSON.stringify({ quelle, p0, befunde }, null, 2));
for (const b of befunde) console.log(`${b.stufe}: ${b.titel}${b.beleg ? " – " + b.beleg : ""}`);
console.log(p0 ? `${p0} KI-Merkmal(e) beheben` : "Keine harten KI-Merkmale. Ob es gut aussieht, sagt nur das Blatt neben den Vorbildern.");
process.exit(p0 ? 1 : 0);
