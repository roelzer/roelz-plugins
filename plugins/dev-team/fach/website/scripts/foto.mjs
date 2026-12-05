#!/usr/bin/env node
// Bildschirmfotos einer lokalen Seite oder einer Adresse (für Vorbilder und Rohfassungen an Stopp 1).
// Aufruf: node foto.mjs <ordner-mit-index.html | https://adresse> <ziel-präfix> [--scroll 3]
//         node foto.mjs <ordner | adresse> <ziel-präfix> --folge [10] [--handy 5] [--schritt 0.7]
// Ergebnis ohne --folge: <präfix>_desktop_0.png …, <präfix>_handy_0.png … (Desktop 1440×900, Handy 390×844)
// Mit --folge (Vorbilder, Bewegungen festhalten): Bildfolge beim Scrollen mit echten Mausrad-Schritten
//   (funktioniert auch mit Lenis/GSAP, die auf scrollTo nicht reagieren), kleine JPEGs <präfix>_desktop_00.jpg …,
//   Cookie- und Werbebanner werden weggeklickt, Bot-Sperren und leere Seiten als GESPERRT/LEER gemeldet,
//   dazu ein Übersichtsblatt <präfix>_uebersicht.jpg. Grund: Café- und Praxis-Training (30.11.2026) – 4 von 14 bzw.
//   7 Vorbilder lieferten mit dem alten Ablauf leere oder verdeckte Bilder, ohne dass es auffiel.
import { createRequire } from "node:module";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
let pw;
for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }

const args = process.argv.slice(2);
const [quelle, praefix] = args;
const zahl = (name, standard) => { const i = args.indexOf(name); if (i < 0) return null; const v = Number(args[i + 1]); return Number.isFinite(v) ? v : standard; };
const scrolls = zahl("--scroll", 2) ?? 2;
const folge = args.includes("--folge") ? (zahl("--folge", 10) ?? 10) : 0;
const handySchritte = zahl("--handy", 5) ?? 5;
const schritt = zahl("--schritt", 0.7) ?? 0.7;
if (!quelle || !praefix || quelle.startsWith("--") || praefix.startsWith("--")) {
  console.error("Aufruf: node foto.mjs <ordner|adresse> <ziel-präfix> [--scroll 3] | [--folge 10 --handy 5 --schritt 0.7]"); process.exit(2);
}
fs.mkdirSync(path.dirname(path.resolve(praefix)), { recursive: true });

let url = quelle, server = null;
if (!/^https?:/.test(quelle)) {
  const root = path.resolve(quelle);
  server = http.createServer((req, res) => {
    let p = decodeURIComponent(req.url.split("?")[0]); if (p.endsWith("/")) p += "index.html";
    const f = path.join(root, p);
    if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
    const t = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".mjs": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".jpg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".mp4": "video/mp4" };
    res.writeHead(200, { "Content-Type": t[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
  }).listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  url = `http://127.0.0.1:${server.address().port}/`;
}

// Normale Browserkennung: „HeadlessChrome“ wird von vielen Seiten sofort gesperrt.
const UA = {
  desktop: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
  handy: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
};
const GERAETE = [["desktop", 1440, 900], ["handy", 390, 844]];
const browser = await pw.chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const neu = (name, w, h) => browser.newContext({ viewport: { width: w, height: h }, isMobile: name === "handy", hasTouch: name === "handy", userAgent: UA[name], locale: "de-DE" });

// Cookie-, Einwilligungs- und Werbefenster wegklicken: bekannte Anbieter zuerst, dann nach Knopftext, auch in iframes.
const BANNER_SELEKTOREN = [
  "#onetrust-accept-btn-handler", "#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll", "#CybotCookiebotDialogBodyButtonAccept",
  "#didomi-notice-agree-button", "#truste-consent-button", "[data-testid='uc-accept-all-button']",
  ".sp_choice_type_11", ".cc-allow", ".cky-btn-accept", "#cookie-accept", "#accept-cookies", ".fc-cta-consent", "button[mode='primary'][data-cookiefirst-action='accept']",
];
const BANNER_TEXTE = [
  /^(alle[nm]? )?(cookies )?(akzeptieren|zustimmen|einwilligen|annehmen|erlauben)|^alle (cookies )?akzeptieren|^accept|^allow( all)?|^(i )?agree|^einverstanden|^got it|^ok\b|^verstanden/i,
  /^(close|schließen|schliessen|×|✕|x)$/i,
  /^(no thanks|nein danke|später|not now|skip|überspringen)$/i,
];
async function wegklicken(page) {
  let geklickt = 0;
  await page.keyboard.press("Escape").catch(() => {});
  for (const frame of page.frames()) {
    for (const sel of BANNER_SELEKTOREN) {
      const el = frame.locator(sel).first();
      if (await el.isVisible({ timeout: 150 }).catch(() => false)) { await el.click({ timeout: 1000 }).then(() => geklickt++).catch(() => {}); }
    }
    for (const re of BANNER_TEXTE) {
      const btn = frame.getByRole("button", { name: re }).first();
      if (await btn.isVisible({ timeout: 150 }).catch(() => false)) { await btn.click({ timeout: 1000 }).then(() => geklickt++).catch(() => {}); }
    }
  }
  if (geklickt) await page.waitForTimeout(600).catch(() => {});
  return geklickt;
}

// Bot-Sperre, Fehlerseite oder leere Seite erkennen (sonst entstehen leere Bilder, ohne dass es auffällt).
async function sperre(page, antwort) {
  const status = antwort ? antwort.status() : 0;
  const info = await page.evaluate(() => ({
    text: (document.body?.innerText || "").slice(0, 600),
    titel: document.title || "",
    sichtbar: [...document.querySelectorAll("img,video,canvas,svg")].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 80 && r.height > 80; }).length,
  })).catch(() => ({ text: "", titel: "", sichtbar: 0 }));
  const t = `${info.titel}\n${info.text}`;
  if (status >= 400) return `GESPERRT (HTTP ${status}): ${info.titel.slice(0, 60)}`;
  if (/just a moment|nur einen moment|verify (you are|that you are) (a )?human|checking your browser|attention required|access denied|zugriff verweigert|are you a robot|captcha|request blocked|unusual traffic|pardon our interruption/i.test(t))
    return `GESPERRT (Bot-Sperre): ${t.replace(/\s+/g, " ").slice(0, 80)}`;
  if (info.text.trim().length < 20 && info.sichtbar === 0) return "LEER (kein Text, keine Bilder – Ladebildschirm oder WebGL ohne Grafikkarte?)";
  return null;
}

async function bildfolge(name, w, h, schritte) {
  const ctx = await neu(name, w, h);
  const page = await ctx.newPage();
  const antwort = await page.goto(url, { waitUntil: "load", timeout: 60000 }).catch(() => null);
  await page.waitForTimeout(3000).catch(() => {});
  let klicks = await wegklicken(page);
  const befund = await sperre(page, antwort);
  if (name === "desktop") await page.mouse.move(Math.round(w / 2), Math.round(h / 2)).catch(() => {});
  const bilder = [];
  let still = 0, ersatz = false;
  for (let k = 0; k <= schritte; k++) {
    const datei = `${praefix}_${name}_${String(k).padStart(2, "0")}.jpg`;
    const y = await page.evaluate(() => Math.round(window.scrollY)).catch(() => 0);
    if (await page.screenshot({ path: datei, type: "jpeg", quality: 68, timeout: 45000 }).then(() => true).catch(() => false)) bilder.push({ datei, y, name });
    if (k === schritte) break;
    // Mausrad in kleinen Stößen: Lenis/GSAP-Seiten glätten das wie einen echten Wisch.
    const weg = Math.round(h * schritt);
    for (let j = 0; j < 7; j++) { await page.mouse.wheel(0, weg / 7).catch(() => {}); await page.waitForTimeout(60).catch(() => {}); }
    await page.waitForTimeout(1500).catch(() => {});
    let y2 = await page.evaluate(() => Math.round(window.scrollY)).catch(() => y);
    if (y2 === y && !ersatz) {
      // Kein Mausrad-Ereignis angekommen (z. B. Handy-Profil): ersatzweise scrollBy, einmal melden.
      await page.evaluate((d) => window.scrollBy(0, d), weg).catch(() => {});
      await page.waitForTimeout(800).catch(() => {});
      y2 = await page.evaluate(() => Math.round(window.scrollY)).catch(() => y);
      if (y2 !== y) { ersatz = true; console.log(`Hinweis ${name}: Mausrad ohne Wirkung, scrolle per scrollBy (Lenis/GSAP-Bewegungen evtl. unvollständig)`); }
    } else if (y2 === y && ersatz) {
      await page.evaluate((d) => window.scrollBy(0, d), weg).catch(() => {});
      await page.waitForTimeout(800).catch(() => {});
      y2 = await page.evaluate(() => Math.round(window.scrollY)).catch(() => y);
    }
    // Seiten mit eigener Scroll-Bühne (scrollY bleibt 0) laufen trotzdem weiter; erst nach 3 gleichen Bildpositionen ohne Bühne aufhören.
    still = y2 === y ? still + 1 : 0;
    if (still >= 3 && y2 > 0) break;
    if (k === 1) klicks += await wegklicken(page);
  }
  await ctx.close();
  return { name, bilder, befund, klicks };
}

async function uebersicht(ergebnisse) {
  const ctx = await browser.newContext({ viewport: { width: 1600, height: 900 } });
  const page = await ctx.newPage();
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const teile = ergebnisse.map((e) => {
    const zellen = e.bilder.map((b, i) => `<figure><img src="data:image/jpeg;base64,${fs.readFileSync(b.datei).toString("base64")}"><figcaption>${i} · y=${b.y}</figcaption></figure>`).join("");
    return `<h2>${e.name}${e.befund ? ` – <b>${esc(e.befund)}</b>` : ""}</h2><div class="${e.name}">${zellen}</div>`;
  }).join("");
  await page.setContent(`<!doctype html><meta charset="utf-8"><style>
    body{margin:0;padding:16px;background:#222;color:#eee;font:14px system-ui,sans-serif}h1{font-size:16px;margin:0 0 8px}h2{font-size:14px;margin:16px 0 6px}b{color:#ff8a80}
    div{display:grid;gap:8px}.desktop{grid-template-columns:repeat(4,1fr)}.handy{grid-template-columns:repeat(8,1fr)}
    figure{margin:0}img{width:100%;display:block;border:1px solid #444}figcaption{font-size:11px;color:#aaa}</style>
    <h1>${esc(quelle)}</h1>${teile}`);
  await page.waitForTimeout(300);
  const ziel = `${praefix}_uebersicht.jpg`;
  await page.screenshot({ path: ziel, type: "jpeg", quality: 70, fullPage: true }).catch(() => {});
  await ctx.close();
  return ziel;
}

if (folge) {
  const ergebnisse = [];
  for (const [name, w, h] of GERAETE) ergebnisse.push(await bildfolge(name, w, h, name === "desktop" ? folge : handySchritte));
  const blatt = await uebersicht(ergebnisse);
  for (const e of ergebnisse) {
    const kb = Math.round(e.bilder.reduce((s, b) => s + fs.statSync(b.datei).size, 0) / 1024);
    console.log(`${e.befund ? e.befund + " – " : ""}${e.name}: ${e.bilder.length} Bilder (${kb} KB), ${e.klicks} Banner weggeklickt`);
  }
  if (ergebnisse.some((e) => e.befund)) console.log("Hinweis: gesperrte oder leere Vorbilder als „nicht gesehen“ in vorbilder.md vermerken und Ersatz suchen (Skill 2).");
  console.log(`Übersichtsblatt: ${blatt}`);
} else {
  for (const [name, w, h] of GERAETE) {
    const ctx = await neu(name, w, h);
    const page = await ctx.newPage();
    const antwort = await page.goto(url, { waitUntil: "load", timeout: 60000 }).catch(() => null);
    await page.waitForTimeout(2500);
    if (!server) {
      await wegklicken(page);
      const befund = await sperre(page, antwort);
      if (befund) console.log(`${befund} (${name})`);
    }
    const hoehe = await page.evaluate(() => document.documentElement.scrollHeight).catch(() => h);
    for (let k = 0; k <= scrolls; k++) {
      await page.evaluate((y) => window.scrollTo(0, y), Math.round(((hoehe - h) * k) / Math.max(1, scrolls))).catch(() => {});
      await page.waitForTimeout(1000);
      await page.screenshot({ path: `${praefix}_${name}_${k}.png`, timeout: 30000 }).catch(() => {});
    }
    await ctx.close();
  }
  console.log(`Bildschirmfotos: ${praefix}_desktop_*.png, ${praefix}_handy_*.png`);
}
await browser.close();
if (server) server.close();
