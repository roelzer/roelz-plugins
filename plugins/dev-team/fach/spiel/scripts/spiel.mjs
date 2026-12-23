#!/usr/bin/env node
// Handgriffe des Spiele-Bauers, je ein Befehl:
//   spiel.mjs neu   <spiel-ordner>            Startprojekt kopieren (Kern, Anzeige, spielbares Beispiel, CREDITS)
//   spiel.mjs foto  <spiel-ordner> [1,8,20]   Blatt mit Start, Spielmomenten (Sekunden Spielzeit), Ende und Querformat → arbeit/fotos/blatt.jpg
//   spiel.mjs probe <spiel-ordner>            je 12 Runden mit Kind (6), Kind (10) und Erwachsenem im Zeitraffer: Dauer, Punkte (braucht bot in spiel.js)
//   spiel.mjs datei <spiel-ordner>            eine einzige HTML zum Verschicken → arbeit/<name>-vorschau.html
import { createRequire } from "node:module";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const [tat, ziel, zusatz] = process.argv.slice(2);
if (!["neu", "foto", "probe", "datei"].includes(tat) || !ziel) { console.error("Aufruf: spiel.mjs neu|foto|probe|datei <spiel-ordner> [Sekunden]"); process.exit(2); }
const HIER = path.dirname(fileURLToPath(import.meta.url)), ordner = path.resolve(ziel), arbeit = path.join(ordner, "arbeit");
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml", ".json": "application/json", ".mp3": "audio/mpeg", ".ogg": "audio/ogg" };

if (tat === "neu") {
  if (fs.existsSync(path.join(ordner, "index.html"))) { console.error(`${ziel} hat schon ein Spiel – nichts überschrieben.`); process.exit(2); }
  fs.cpSync(path.join(HIER, "../vorlagen/start"), ordner, { recursive: true });
  fs.mkdirSync(path.join(ordner, "assets/schriften"), { recursive: true });
  if (!fs.existsSync(path.join(ordner, "assets/schriften/schriften.css"))) fs.writeFileSync(path.join(ordner, "assets/schriften/schriften.css"), "");
  fs.mkdirSync(arbeit, { recursive: true });
  console.log(`${ziel} steht und ist spielbar. Schreib spiel.js neu; kern.js bleibt. Aufrufe stehen oben in kern.js.`);
}

if (tat === "datei") {
  const url = (datei) => `data:${(MIME[path.extname(datei)] || "application/octet-stream").split(";")[0]};base64,${fs.readFileSync(datei).toString("base64")}`;
  const lokal = (v, basis) => { if (/^(data:|https?:|#|\/\/)/.test(v)) return null; const p = path.resolve(basis, v.split(/[?#]/)[0]); return p.startsWith(ordner) && fs.existsSync(p) && fs.statSync(p).isFile() ? p : null; };
  const css = (t, basis) => t.replace(/url\(\s*['"]?([^'")]+)['"]?\s*\)/g, (g, v) => { const p = lokal(v, basis); return p ? `url("${url(p)}")` : g; });
  let h = fs.readFileSync(path.join(ordner, "index.html"), "utf8");
  h = h.replace(/<link\b[^>]*rel=["']stylesheet["'][^>]*>/g, (t) => { const p = lokal((t.match(/href=["']([^"']+)/) || [])[1] || "#", ordner); return p ? `<style>${css(fs.readFileSync(p, "utf8"), path.dirname(p))}</style>` : t; });
  h = h.replace(/<script\b([^>]*)\bsrc=["']([^"']+)["']([^>]*)><\/script>/g, (t, a, v, b) => { const p = lokal(v, ordner); return p ? `<script${a}${b}>${fs.readFileSync(p, "utf8").replace(/<\/script/gi, "<\\/script").replace(/(["'`])((?:\.\/)?assets\/[^"'`]+)\1/g, (g, q, w) => { const d = lokal(w, ordner); return d ? q + url(d) + q : g; })}</script>` : t; });
  const datei = path.join(arbeit, `${path.basename(ordner)}-vorschau.html`);
  fs.mkdirSync(arbeit, { recursive: true }); fs.writeFileSync(datei, h);
  const offen = [...h.matchAll(/(?:src|href)=["'](?!data:|#|https?:)([^"']+\.\w+)["']/g)].map((m) => m[1]);
  console.log(`${datei} (${Math.round(h.length / 1024)} KB)${offen.length ? ` – NICHT eingebettet: ${offen.join(", ")}` : ""}`);
  if (offen.length) process.exit(1);
}

if (tat === "foto" || tat === "probe") {
  const require = createRequire(import.meta.url); let pw; for (const o of [process.cwd(), HIER]) { try { pw = require(require.resolve("playwright", { paths: [o] })); break; } catch {} } pw ||= require("playwright");
  const zeiten = (zusatz || "1,8,20").split(",").map(Number).filter((n) => n > 0).sort((a, b) => a - b), bilder = [];
  const srv = http.createServer((q, a) => { const p = path.join(ordner, decodeURIComponent(q.url.split("?")[0]).replace(/\/$/, "/index.html")); if (!p.startsWith(ordner) || !fs.existsSync(p)) { a.writeHead(404); return a.end(); } a.writeHead(200, { "content-type": MIME[path.extname(p)] || "application/octet-stream" }); a.end(fs.readFileSync(p)); });
  await new Promise((r) => srv.listen(0, "127.0.0.1", r)); const adresse = `http://127.0.0.1:${srv.address().port}/?seed=7`;
  const b = await pw.chromium.launch(), fehler = [];
  if (tat === "probe") {
    const s = await b.newPage({ viewport: { width: 390, height: 844 } }); s.on("pageerror", (e) => fehler.push(e.message)); await s.goto(adresse); await s.waitForTimeout(300);
    if (!(await s.evaluate(() => window.game?.hatBot))) { console.error("spiel.js hat kein bot(S) – Schwierigkeit nicht messbar."); await b.close(); process.exit(1); }
    const mitte = (l) => l.sort((x, y) => x - y)[Math.floor(l.length / 2)];
    for (const [wer, o] of [["Tippt wild    ", { reaktion: .5, zittern: 0, wild: true }], ["Kind, 6 Jahre ", { reaktion: .85, zittern: 34 }], ["Kind, 10 Jahre", { reaktion: .5, zittern: 20 }], ["Erwachsen     ", { reaktion: .3, zittern: 10 }]]) {
      const l = await s.evaluate((o) => window.game.probe(o), o);
      console.log(`${wer}  Punkte ${mitte(l.map((x) => x.punkte))} (${Math.min(...l.map((x) => x.punkte))}–${Math.max(...l.map((x) => x.punkte))})  Runde ${mitte(l.map((x) => Math.round(x.zeit)))} s (${Math.round(Math.min(...l.map((x) => x.zeit)))}–${Math.round(Math.max(...l.map((x) => x.zeit)))})${l.some((x) => !x.ende) ? "  endet nicht immer" : ""}`);
    }
    console.log("Gut: Auch wer nur wild tippt, spielt mindestens 20 s, bevor er verliert, und sieht warum. Das kleine Kind hält mindestens 20 s durch und punktet, der Erwachsene kommt deutlich weiter, keiner spielt ewig."); if (fehler.length) console.log("Fehler:", fehler[0]);
    await b.close(); srv.close(); process.exit(fehler.length ? 1 : 0);
  }
  // Zufallsfinger wie ein Kind: tippt und wischt, damit die Bilder echte Spielmomente zeigen. ?seed=7 macht sie wiederholbar.
  const spiele = async (s, bis, B, H) => { let z = 7; const r = () => ((z = (z * 1103515245 + 12345) % 2147483648) / 2147483648); for (let i = 0; i < 90; i++) { const st = await s.evaluate(() => JSON.parse(window.render_game_to_text())); if (/ende/.test(st.modus) || st.zeit >= bis) return st; const x = B * (.12 + .76 * r()), y = H * (.25 + .65 * r()); await s.mouse.move(x, y); await s.mouse.down(); if (r() < .5) await s.mouse.move(x + (r() - .5) * B * .5, y - r() * H * .4, { steps: 2 }); await s.mouse.up(); await s.evaluate((ms) => window.game.step(ms), Math.max(120, (bis - st.zeit) * 1000 / 12)); } return {}; };
  for (const [name, B, H] of [["hochkant", 390, 844], ["quer", 1280, 720]]) {
    const k = await b.newContext({ viewport: { width: B, height: H }, hasTouch: true }), s = await k.newPage(); s.on("pageerror", (e) => fehler.push(e.message)); await s.goto(adresse); await s.waitForTimeout(350);
    const knips = async (t) => bilder.push({ t, q: name === "quer", d: (await s.screenshot({ type: "jpeg", quality: 88 })).toString("base64") });
    if (name === "hochkant") await knips("Start");
    if (await s.evaluate(() => !window.game?.step || !window.render_game_to_text)) { fehler.push("window.game.step oder render_game_to_text fehlt"); await k.close(); continue; }
    for (const t of name === "quer" ? [zeiten[Math.floor(zeiten.length / 2)]] : zeiten) { const st = await spiele(s, t, B, H); await knips(/ende/.test(st.modus) ? "Ende" : `${name === "quer" ? "quer " : ""}${t} s`); if (/ende/.test(st.modus)) break; }
    if (name === "hochkant" && bilder.at(-1).t !== "Ende") { await s.evaluate(() => { for (let i = 0; i < 200 && !/ende/.test(JSON.parse(window.render_game_to_text()).modus); i++) window.game.step(1000); }); await s.waitForTimeout(400); await knips("Ende"); }
    await k.close();
  }
  const s = await b.newPage({ viewport: { width: 1600, height: 900 } });
  await s.setContent(`<style>body{margin:8px;background:#fff;font:16px sans-serif;display:flex;flex-wrap:wrap;gap:8px}figure{margin:0}img{height:660px;display:block}.q img{height:480px}</style>${bilder.map((x) => `<figure class="${x.q ? "q" : ""}">${x.t}<img src="data:image/jpeg;base64,${x.d}"></figure>`).join("")}`);
  fs.mkdirSync(path.join(arbeit, "fotos"), { recursive: true }); const datei = path.join(arbeit, "fotos/blatt.jpg"); await s.screenshot({ path: datei, fullPage: true, type: "jpeg", quality: 85 }); await b.close(); srv.close();
  console.log(`${datei}${fehler.length ? `\nFehler im Spiel: ${[...new Set(fehler)].slice(0, 3).join(" | ")}` : ""}`); if (fehler.length) process.exitCode = 1;
}
