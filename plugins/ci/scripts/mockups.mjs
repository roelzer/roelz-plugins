#!/usr/bin/env node
// Anwendungs-Mockups einer Route: HTML-Szenen → PNG per Playwright (kostenlos, lokal, ohne Bildgenerator).
//
// Aufruf:  node mockups.mjs <route.json> <zielordner> [--szenen visitenkarte,briefbogen,...] [--breite 1600]
//
// route.json (Pfade relativ zur Datei):
// {
//   "name": "Route A – Fuge", "firma": "Schreinerei Muster", "zeile": "Küchen · Treppen · Innenausbau",
//   "farben": { "grund": "#1f2326", "text": "#1f2326", "akzent": "#b5703a", "papier": "#f3efe6", "tisch": "#d9d4ca" },
//   "schrift": { "titel": { "familie": "Fraunces", "datei": "schrift/Fraunces.woff2" },
//                "text":  { "familie": "Source Sans 3", "datei": "schrift/SourceSans3.woff2" } },
//   "logo": { "quer": "logo/logo-quer.svg", "zeichen": "logo/logo-zeichen.svg" },
//   "kontakt": { "name": "[Vorname Nachname]", "rolle": "[Rolle]", "telefon": "[Telefon]", "mail": "[E-Mail]",
//                "web": "[Web]", "adresse": "[Straße Nr · PLZ Ort]", "pflicht": "[Pflichtangaben nach Rechtsform]" },
//   "satz": "Ein Satz im Ton der Route.",
//   "szenen": ["visitenkarte", "briefbogen", "signatur", "social", "website", "fahrzeug", "schild", "stempel"],
//   "fotos": [ { "datei": "fotos/transporter.jpg", "ecken": [[x1,y1],[x2,y2],[x3,y3],[x4,y4]], "logo": "quer",
//                "fassung": "weiss", "mischung": "normal", "name": "fahrzeug-foto" } ]
// }
// Fotos nur frei lizenziert (Unsplash, Pexels, Openverse, eigenes Material) mit Eintrag in QUELLEN.md.
// Ecken = Fläche im Foto (oben links, oben rechts, unten rechts, unten links) in Foto-Pixeln; das Logo wird
// perspektivisch hineingesetzt (matrix3d). Platzhalter in eckigen Klammern bleiben sichtbar: nichts erfinden.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
let pw;
for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }

const args = process.argv.slice(2);
if (args.length < 2) { console.error("Aufruf: node mockups.mjs <route.json> <zielordner> [--szenen a,b] [--breite 1600]"); process.exit(2); }
const [routePfad, ziel] = args;
const opt = (n, d) => { const i = args.indexOf(n); return i > -1 ? args[i + 1] : d; };
const basis = path.dirname(path.resolve(routePfad));
const R = JSON.parse(fs.readFileSync(routePfad, "utf8"));
const F = { grund: "#222", text: "#1d1d1b", akzent: "#999", papier: "#f6f4ef", tisch: "#d8d3ca", ...(R.farben || {}) };
const K = { name: "[Vorname Nachname]", rolle: "[Rolle]", telefon: "[Telefon]", mail: "[E-Mail]", web: "[Web]", adresse: "[Straße Nr · PLZ Ort]", pflicht: "[Pflichtangaben nach Rechtsform: Sitz, Registergericht, HR-Nr., Geschäftsführung]", ...(R.kontakt || {}) };
const BREITE = Number(opt("--breite", 1600));
const SZENEN = (opt("--szenen", null) || (R.szenen || ["visitenkarte", "briefbogen", "signatur", "social", "website", "schild"]).join(",")).split(",").map((s) => s.trim()).filter(Boolean);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function lies(rel) { const p = path.resolve(basis, rel); if (!fs.existsSync(p)) { console.error("fehlt:", p); process.exit(2); } return fs.readFileSync(p); }
function umfaerben(svg, farbe) {
  svg = svg.replace(/((?:fill|stroke)\s*=\s*["'])([^"']+)(["'])/gi, (m, a, w, b) => (/^(none|transparent)$/i.test(w.trim()) || /^url\(/i.test(w) ? m : a + farbe + b));
  svg = svg.replace(/((?:fill|stroke)\s*:\s*)([^;"']+)/gi, (m, a, w) => (/^(none|transparent)$/i.test(w.trim()) || /^url\(/i.test(w) ? m : a + farbe));
  if (!/<svg[^>]*\sfill\s*=/i.test(svg)) svg = svg.replace(/<svg\b/i, `<svg fill="${farbe}"`);
  return svg;
}
const svgRoh = {};
for (const [k, rel] of Object.entries(R.logo || {})) svgRoh[k] = lies(rel).toString("utf8");
if (!svgRoh.quer && !svgRoh.zeichen) { console.error("route.json: logo.quer oder logo.zeichen fehlt"); process.exit(2); }
svgRoh.quer ||= svgRoh.zeichen; svgRoh.zeichen ||= svgRoh.quer;
const daten = (svg) => "data:image/svg+xml;base64," + Buffer.from(svg).toString("base64");
const logo = (art = "quer", fassung = "farbig") => {
  const s = svgRoh[art];
  if (fassung === "weiss") return daten(svgRoh[`${art}_weiss`] || umfaerben(s, "#ffffff"));
  if (fassung === "schwarz") return daten(umfaerben(s, F.text));
  if (fassung.startsWith("#")) return daten(umfaerben(s, fassung));
  return daten(s);
};
function schriftCss() {
  let css = "";
  for (const rolle of ["titel", "text"]) {
    const s = R.schrift?.[rolle];
    if (s?.datei) {
      const art = path.extname(s.datei).slice(1).replace("ttf", "truetype").replace("otf", "opentype");
      css += `@font-face{font-family:"${s.familie}";src:url(data:font/${path.extname(s.datei).slice(1)};base64,${lies(s.datei).toString("base64")}) format("${art}");font-weight:100 900;font-display:block}`;
    } else if (s) console.warn(`HINWEIS: Schrift ${rolle} ohne Datei – Systemschrift als Ersatz, Mockup zeigt nicht die echte Schrift`);
  }
  return css;
}
const titel = R.schrift?.titel ? `"${R.schrift.titel.familie}", Georgia, serif` : "Georgia, serif";
const text = R.schrift?.text ? `"${R.schrift.text.familie}", system-ui, sans-serif` : "system-ui, sans-serif";
// Papierstruktur und Licht: feines Rauschen (SVG-Filter im Szenen-HTML, nicht im Logo)
const KORN = `url("data:image/svg+xml;utf8,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.55 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>')}")`;
const GRUND_CSS = `*{box-sizing:border-box;margin:0}html,body{width:${BREITE}px;height:${Math.round(BREITE * 0.625)}px;overflow:hidden}
body{font-family:${text};color:${F.text};background:${F.tisch};position:relative}
body::before{content:"";position:absolute;inset:0;background:radial-gradient(120% 90% at 20% 10%,#ffffff55,transparent 60%),radial-gradient(90% 80% at 90% 100%,#00000030,transparent 70%);pointer-events:none;z-index:5}
body::after{content:"";position:absolute;inset:0;background:${KORN};opacity:.18;mix-blend-mode:multiply;pointer-events:none;z-index:6}
.papier{position:relative;background:${F.papier};box-shadow:0 1px 1px #0002,0 6px 12px -4px #0003,0 28px 50px -18px #0006}
.papier::after{content:"";position:absolute;inset:0;background:${KORN};opacity:.22;mix-blend-mode:multiply;pointer-events:none}
.titel{font-family:${titel}}.klein{font-size:11px;letter-spacing:.02em}.platz{opacity:.75}`;
const seite = (inhalt, extra = "") => `<!doctype html><html lang="de"><head><meta charset="utf-8"><style>${schriftCss()}${GRUND_CSS}${extra}</style></head><body>${inhalt}</body></html>`;
const MM = 6; // px je mm für Drucksachen

const SZENE = {
  visitenkarte: () => seite(`
    <div class="karte papier vorne" style="background:${F.grund}"><img src="${logo("quer", "weiss")}"></div>
    <div class="karte papier hinten"><div class="titel n">${esc(K.name)}</div><div class="r">${esc(K.rolle)}</div>
      <div class="kt">${esc(K.telefon)}<br>${esc(K.mail)}<br>${esc(K.web)}<br>${esc(K.adresse)}</div><img class="z" src="${logo("zeichen")}"></div>`,
    `.karte{position:absolute;width:${85 * MM}px;height:${55 * MM}px;border-radius:2px}
     .vorne{left:${BREITE * 0.17}px;top:150px;transform:rotate(-7deg);display:grid;place-items:center}.vorne img{width:62%;max-height:45%}
     .hinten{left:${BREITE * 0.47}px;top:330px;transform:rotate(4deg);padding:34px 38px}
     .n{font-size:26px}.r{font-size:14px;opacity:.75;margin-top:4px}.kt{position:absolute;left:38px;bottom:34px;font-size:13px;line-height:1.55}
     .z{position:absolute;right:34px;bottom:34px;height:58px}.vorne::after{opacity:.12}`),
  briefbogen: () => seite(`
    <div class="a4 papier">
      <img class="kopf" src="${logo("quer")}">
      <div class="ruecks klein">${esc(R.firma || "")} · ${esc(K.adresse)}</div>
      <div class="anschrift">[Empfänger]<br>[Straße Nr]<br>[PLZ Ort]</div>
      <div class="info klein">Ihr Zeichen<br><b>[ ]</b><br><br>Datum<br><b>[TT.MM.JJJJ]</b></div>
      <div class="betreff titel">[Betreff]</div>
      <div class="rumpf">${"<p></p>".repeat(9)}</div>
      <div class="fuss klein">${esc(R.firma || "")} · ${esc(K.adresse)} · ${esc(K.telefon)} · ${esc(K.mail)}<br>${esc(K.pflicht)}</div>
      <i class="falz" style="top:${105 * MM * 0.5}px"></i><i class="falz" style="top:${210 * MM * 0.5}px"></i><i class="loch" style="top:${148.5 * MM * 0.5}px"></i>
    </div>`,
    // DIN 5008 Form B: Kopf 45 mm, Anschriftfeld 85 × 45 mm ab 20 mm links / 45 mm oben, Falzmarken 105/210 mm, Lochmarke 148,5 mm
    `.a4{position:absolute;left:50%;top:50px;width:${210 * MM * 0.5}px;height:${297 * MM * 0.5}px;transform:translateX(-50%) rotate(-1.2deg);--m:${MM * 0.5}px}
     .kopf{position:absolute;left:calc(25*var(--m));top:calc(16*var(--m));height:calc(14*var(--m))}
     .ruecks{position:absolute;left:calc(25*var(--m));top:calc(47*var(--m));font-size:7px;text-decoration:underline;opacity:.8}
     .anschrift{position:absolute;left:calc(25*var(--m));top:calc(62.7*var(--m));font-size:10px;line-height:1.45}
     .info{position:absolute;left:calc(125*var(--m));top:calc(50*var(--m));font-size:8px;line-height:1.4}
     .betreff{position:absolute;left:calc(25*var(--m));top:calc(103.4*var(--m));font-size:13px}
     .rumpf{position:absolute;left:calc(25*var(--m));right:calc(20*var(--m));top:calc(118*var(--m))}.rumpf p{height:7px;margin:0 0 9px;background:${F.text};opacity:.13;border-radius:2px}.rumpf p:nth-child(4n){width:62%}
     .fuss{position:absolute;left:calc(25*var(--m));right:calc(20*var(--m));bottom:calc(12*var(--m));font-size:6.5px;line-height:1.5;opacity:.8;border-top:1px solid ${F.akzent};padding-top:6px}
     .falz,.loch{position:absolute;left:calc(4*var(--m));width:calc(5*var(--m));height:1px;background:${F.text};opacity:.5}.loch{width:calc(7*var(--m))}`),
  signatur: () => seite(`
    <div class="fenster"><div class="leiste"><i></i><i></i><i></i><span>Neue Nachricht</span></div>
      <div class="zeile"><b>An</b> [Empfänger]</div><div class="zeile"><b>Betreff</b> [Betreff]</div>
      <div class="mail"><p>Guten Tag [Name],</p><p class="grau"></p><p class="grau kurz"></p><p>Viele Grüße</p>
      <table class="sig"><tr><td class="l"><img src="${logo("zeichen")}"></td><td><div class="titel n">${esc(K.name)}</div><div class="r">${esc(K.rolle)} · ${esc(R.firma || "")}</div>
      <div class="k">${esc(K.telefon)} · ${esc(K.mail)} · ${esc(K.web)}</div><div class="p">${esc(K.adresse)}<br>${esc(K.pflicht)}</div></td></tr></table></div></div>`,
    `body{background:linear-gradient(160deg,${F.tisch},#bdb8af)}.fenster{position:absolute;left:50%;top:70px;transform:translateX(-50%);width:980px;height:${Math.round(BREITE * 0.625) - 140}px;background:#fff;border-radius:12px;box-shadow:0 30px 80px -20px #0007;overflow:hidden}
     .leiste{height:44px;background:#f1f1f1;display:flex;align-items:center;gap:8px;padding:0 16px}.leiste i{width:12px;height:12px;border-radius:50%;background:#d0d0d0}.leiste span{margin-left:12px;font:13px system-ui;color:#666}
     .zeile{font:14px system-ui;color:#444;padding:12px 28px;border-bottom:1px solid #eee}.zeile b{color:#999;font-weight:400;margin-right:10px}
     .mail{padding:28px;font:15px/1.6 system-ui;color:#222}.grau{height:9px;background:#e6e6e6;border-radius:3px;margin:12px 0}.kurz{width:55%}
     .sig{margin-top:22px;border-collapse:collapse}.sig td{vertical-align:top;font-family:${text};color:${F.text}}.l{padding-right:18px;border-right:2px solid ${F.akzent}}.l img{height:64px}
     .sig td+td{padding-left:18px}.n{font-size:18px}.r{font-size:13px;opacity:.8}.k{font-size:13px;margin-top:8px}.p{font-size:10px;opacity:.65;margin-top:8px;line-height:1.4}`),
  social: () => seite(`
    <div class="handy"><div class="schirm">
      <div class="banner"><img src="${logo("zeichen", "weiss")}"></div>
      <div class="avatar"><img src="${logo("zeichen")}"></div>
      <div class="name titel">${esc(R.firma || "")}</div><div class="bio">${esc(R.zeile || "")}</div>
      <div class="knopf">Folgen</div><div class="raster">${Array.from({ length: 6 }, (_, i) => `<i style="background:${[F.grund, F.papier, F.akzent][i % 3]}"></i>`).join("")}</div>
    </div></div>`,
    `body{background:linear-gradient(140deg,${F.tisch},#a9a49b)}.handy{position:absolute;left:50%;top:40px;transform:translateX(-50%) rotate(-4deg);width:400px;height:${Math.round(BREITE * 0.625) - 40}px;border-radius:56px;background:#111;padding:14px;box-shadow:0 40px 80px -24px #000a,inset 0 0 0 2px #333}
     .schirm{width:100%;height:100%;border-radius:44px;background:#fff;overflow:hidden;position:relative;font-family:system-ui}
     .banner{height:150px;background:${F.grund};display:grid;place-items:center;overflow:hidden}.banner img{height:260px;opacity:.16;transform:translate(90px,20px)}
     .avatar{position:absolute;left:22px;top:104px;width:96px;height:96px;border-radius:50%;background:${F.papier};border:4px solid #fff;display:grid;place-items:center;overflow:hidden}.avatar img{width:64%}
     .name{margin:62px 22px 0;font-size:22px;color:#111}.bio{margin:4px 22px;font-size:14px;color:#555}.knopf{margin:14px 22px;background:#111;color:#fff;border-radius:20px;padding:8px 0;text-align:center;font-size:14px}
     .raster{display:grid;grid-template-columns:repeat(3,1fr);gap:2px;margin-top:10px}.raster i{aspect-ratio:1;opacity:.9}`),
  website: () => seite(`
    <div class="browser"><div class="leiste"><i></i><i></i><i></i><span>${esc(K.web)}</span></div>
      <div class="kopf"><img src="${logo("quer")}"><nav>Leistungen&nbsp;&nbsp; Arbeiten&nbsp;&nbsp; Werkstatt&nbsp;&nbsp; Kontakt</nav></div>
      <div class="held"><h1 class="titel">${esc(R.satz || R.zeile || "")}</h1><div class="cta">${esc(K.telefon)}</div></div></div>
    <div class="handy"><div class="schirm"><div class="hk"><img src="${logo("quer")}"><b>☰</b></div><h2 class="titel">${esc(R.satz || R.zeile || "")}</h2><div class="cta">Anrufen</div></div></div>`,
    `body{background:linear-gradient(150deg,${F.tisch},#b1aca3)}.browser{position:absolute;left:90px;top:70px;width:1060px;height:660px;background:${F.papier};border-radius:10px;overflow:hidden;box-shadow:0 30px 80px -20px #0008}
     .leiste{height:38px;background:#e9e7e2;display:flex;gap:8px;align-items:center;padding:0 14px}.leiste i{width:11px;height:11px;border-radius:50%;background:#cfccc6}.leiste span{margin-left:14px;font:12px system-ui;color:#777;background:#fff;padding:4px 14px;border-radius:12px}
     .kopf{display:flex;justify-content:space-between;align-items:center;padding:26px 48px}.kopf img{height:40px;max-width:45%;object-fit:contain;object-position:left}.kopf nav{font-size:15px}
     .held{padding:90px 48px;background:${F.grund};color:${F.papier};height:100%}.held h1{font-size:58px;line-height:1.05;max-width:760px;font-weight:500}
     .cta{display:inline-block;margin-top:34px;background:${F.akzent};color:${F.papier};padding:14px 26px;border-radius:4px;font-size:16px}
     .handy{position:absolute;right:120px;top:150px;width:300px;height:620px;border-radius:44px;background:#111;padding:11px;box-shadow:0 40px 70px -20px #000a}
     .schirm{height:100%;border-radius:34px;overflow:hidden;background:${F.grund};color:${F.papier}}.hk{background:${F.papier};display:flex;justify-content:space-between;align-items:center;padding:42px 20px 16px}.hk img{height:26px;max-width:72%;object-fit:contain;object-position:left}.hk b{color:${F.text}}
     .schirm h2{font-size:32px;line-height:1.1;padding:36px 20px 0;font-weight:500}.schirm .cta{margin:26px 20px}`),
  // Fahrzeug gezeichnet ist nur ein Notbehelf (PowerPoint-Test knapp): besser freies Foto + "fotos" in route.json
  fahrzeug: () => seite(`
    <svg class="van" viewBox="0 0 1200 520"><defs><linearGradient id="lack" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient></defs>
      <path d="M60 400V150q0-40 40-40h700q40 0 70 30l170 150q40 30 60 70v40q0 20-20 20H80q-20 0-20-20z" fill="${F.papier}"/>
      <path d="M840 150l130 125H820V150z" fill="#2a3036"/><path d="M60 400V150q0-40 40-40h700q40 0 70 30l170 150q40 30 60 70v40q0 20-20 20H80q-20 0-20-20z" fill="url(#lack)"/>
      <rect x="60" y="360" width="1140" height="12" fill="#000" opacity=".12"/>
      <g fill="#1b1b1b"><circle cx="260" cy="430" r="62"/><circle cx="960" cy="430" r="62"/></g><g fill="#888"><circle cx="260" cy="430" r="26"/><circle cx="960" cy="430" r="26"/></g>
      <ellipse cx="620" cy="500" rx="560" ry="16" fill="#000" opacity=".25"/>
      <image href="${logo("quer")}" x="130" y="170" width="560" height="120" preserveAspectRatio="xMinYMid meet"/>
      <text x="132" y="335" font-family='${text.replace(/"/g, "")}' font-size="26" fill="${F.text}">${esc(K.telefon)} · ${esc(K.web)}</text></svg>`,
    `body{background:linear-gradient(180deg,#cfd6dc 0,#e8e6e1 62%,#9c978e 62.2%,#bdb7ad 100%)}.van{position:absolute;left:150px;top:200px;width:1300px}`),
  schild: () => seite(`<div class="wand"></div><div class="schild"><img src="${logo("quer", "weiss")}"><i></i><i></i><i></i><i></i></div>`,
    `body{background:#b9b3a8}.wand{position:absolute;inset:0;background:linear-gradient(90deg,#00000018,transparent 30%,transparent 70%,#00000022),#c8c1b4}
     .schild{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:760px;height:300px;background:${F.grund};display:grid;place-items:center;
       box-shadow:18px 26px 30px -10px #0006,2px 3px 0 #0003}.schild img{width:72%;max-height:60%}
     .schild i{position:absolute;width:14px;height:14px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#eee,#888);box-shadow:3px 4px 4px #0005}
     .schild i:nth-of-type(1){left:18px;top:18px}.schild i:nth-of-type(2){right:18px;top:18px}.schild i:nth-of-type(3){left:18px;bottom:18px}.schild i:nth-of-type(4){right:18px;bottom:18px}`),
  stempel: () => seite(`<div class="kraft papier"><img class="abdruck" src="${logo("zeichen", F.akzent)}"><div class="zeile titel">${esc(R.firma || "")}</div></div>`,
    `body{background:${F.tisch}}.kraft{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(3deg);width:720px;height:480px;background:#c9a77c;display:grid;place-items:center;align-content:center;gap:22px}
     .abdruck{height:210px;opacity:.86;mix-blend-mode:multiply;-webkit-mask-image:${KORN};mask-image:${KORN};-webkit-mask-size:180px;transform:rotate(-6deg)}
     .zeile{font-size:28px;color:${F.akzent};mix-blend-mode:multiply;opacity:.85;transform:rotate(-6deg)}`),
};

// Perspektive: 4 Ecken → matrix3d (Homographie, wie bei Logo-auf-Foto-Mockups)
function homographie(w, h, q) {
  const [x0, y0, x1, y1, x2, y2, x3, y3] = q.flat();
  const A = [], b = [];
  const src = [[0, 0], [w, 0], [w, h], [0, h]], dst = [[x0, y0], [x1, y1], [x2, y2], [x3, y3]];
  for (let i = 0; i < 4; i++) {
    const [x, y] = src[i], [u, v] = dst[i];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
  }
  for (let i = 0; i < 8; i++) { // Gauß-Elimination
    let m = i; for (let r = i + 1; r < 8; r++) if (Math.abs(A[r][i]) > Math.abs(A[m][i])) m = r;
    [A[i], A[m]] = [A[m], A[i]]; [b[i], b[m]] = [b[m], b[i]];
    for (let r = 0; r < 8; r++) if (r !== i) { const f = A[r][i] / A[i][i]; for (let c = i; c < 8; c++) A[r][c] -= f * A[i][c]; b[r] -= f * b[i]; }
  }
  const [a, bb, c, d, e, f, g, hh] = b.map((v, i) => v / A[i][i]);
  return `matrix3d(${a},${d},0,${g},${bb},${e},0,${hh},0,0,1,0,${c},${f},0,1)`;
}
function fotoSzene(foto) {
  const bild = lies(foto.datei);
  const typ = /\.png$/i.test(foto.datei) ? "png" : "jpeg";
  const quelle = `data:image/${typ};base64,${bild.toString("base64")}`;
  // Logo-Fläche vor der Verzerrung im Seitenverhältnis der Zielfläche, sonst wird das Logo gestaucht
  const [[ax, ay], [bx, by], [cx, cy], [dx, dy]] = foto.ecken;
  const breiteZ = (Math.hypot(bx - ax, by - ay) + Math.hypot(cx - dx, cy - dy)) / 2;
  const hoeheZ = (Math.hypot(dx - ax, dy - ay) + Math.hypot(cx - bx, cy - by)) / 2;
  const L = 1000, H = Math.max(1, Math.round(1000 * hoeheZ / breiteZ));
  // Logo-Größe aus der viewBox selbst ausrechnen (object-fit auf SVG ohne Breite/Höhe ist unzuverlässig)
  const vb = (svgRoh[foto.logo || "quer"].match(/viewBox\s*=\s*["']([^"']+)/i) || [])[1]?.trim().split(/[\s,]+/).map(Number) || [0, 0, 4, 1];
  const seitenv = vb[2] / vb[3], rand = foto.rand ?? 0.06;
  let lw = L * (1 - 2 * rand), lh = lw / seitenv;
  if (lh > H * (1 - 2 * rand)) { lh = H * (1 - 2 * rand); lw = lh * seitenv; }
  return { breite: foto.breite, html: seite(`<div class="buehne"><img class="foto" src="${quelle}"><div class="flaeche"><img src="${logo(foto.logo || "quer", foto.fassung || "farbig")}" style="width:${lw.toFixed(1)}px;height:${lh.toFixed(1)}px"></div></div>`,
    `body{background:#000}.buehne{position:absolute;left:0;top:0;transform-origin:0 0}.foto{display:block}
     .flaeche{position:absolute;left:0;top:0;width:${L}px;height:${H}px;transform-origin:0 0;transform:${homographie(L, H, foto.ecken)};display:grid;place-items:center;mix-blend-mode:${foto.mischung || "multiply"};opacity:${foto.deckkraft ?? 0.92}}
     .flaeche img{display:block}body::before,body::after{display:none}`) };
}

fs.mkdirSync(ziel, { recursive: true });
const browser = await pw.chromium.launch();
const page = await browser.newPage({ viewport: { width: BREITE, height: Math.round(BREITE * 0.625) }, deviceScaleFactor: 1 });
const fertig = [];
for (const s of SZENEN) {
  if (!SZENE[s]) { console.warn("unbekannte Szene:", s, "– bekannt:", Object.keys(SZENE).join(", ")); continue; }
  await page.setContent(SZENE[s](), { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  const p = path.join(ziel, `${s}.png`);
  await page.screenshot({ path: p });
  fertig.push(p);
}
for (const [i, foto] of (R.fotos || []).entries()) {
  const { html } = fotoSzene(foto);
  if (args.includes("--html")) fs.writeFileSync(path.join(ziel, `${foto.name || "foto-" + (i + 1)}.html`), html);
  await page.setContent(html, { waitUntil: "load" });
  const g = await page.evaluate(() => { const i = document.querySelector(".foto"); return { w: i.naturalWidth, h: i.naturalHeight }; });
  const fak = BREITE / g.w;
  await page.setViewportSize({ width: BREITE, height: Math.round(g.h * fak) });
  // Höhe fest setzen: mit height:auto schneidet body (overflow:hidden, position:relative) die Bühne auf 0 px ab
  await page.evaluate(([f, h]) => { document.querySelector(".buehne").style.transform = `scale(${f})`; document.documentElement.style.height = document.body.style.height = h + "px"; }, [fak, Math.round(g.h * fak)]);
  const p = path.join(ziel, `${foto.name || "foto-" + (i + 1)}.png`);
  await page.screenshot({ path: p });
  await page.setViewportSize({ width: BREITE, height: Math.round(BREITE * 0.625) });
  fertig.push(p);
}
await browser.close();
console.log(`${fertig.length} Mockups → ${ziel}`);
for (const p of fertig) console.log("  " + p);
