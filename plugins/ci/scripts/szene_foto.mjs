#!/usr/bin/env node
// Logo auf freiem Foto mit Licht und Material: Gravur, Brandzeichen, Stempel mit Farbauftrag, Prägung, Folie, Druck,
// Karte (Papierkarte mit Schatten). Ohne Bildgenerator: Perspektive per CSS matrix3d (Homographie aus 4 Ecken),
// Material per SVG-Filter (Displacement aus Rauschen, Innenschatten/Lichtkante, Fleckigkeit) und Mischmodus
// (multiply / hard-light), damit Maserung und Papier durch das Logo hindurch sichtbar bleiben.
// Kritik Runde 2 (Holzmann): „flache Vektor-Clipart, Holz als Streifenmuster, Logo schwebt an der Wand statt in der
// Wange“ → echtes Foto, Logo folgt der Fläche, Material sichtbar.
//
// Als Modul: import { szeneHtml, rendere } from "./szene_foto.mjs"  (mockups.mjs nutzt es für "fotos").
// Allein:    node szene_foto.mjs <szene.json> <ziel.png> [--breite 1600] [--html]
// szene.json (Pfade relativ zur Datei):
// { "foto": "fotos/treppe.jpg",
//   "flaechen": [ { "ecken": [[x,y],[x,y],[x,y],[x,y]],   // oben links, oben rechts, unten rechts, unten links (Foto-Pixel)
//                   "logo": "../routen/a/logo/logo-zeichen.svg", "farbe": "#2c3338",   // Logo umfärben (optional)
//                   "art": "gravur|brand|stempel|praegung|folie|druck|karte", "tiefe": 4, "rand": 0.06,
//                   "deckkraft": 1, "karte": "#f2efe8", "logo_mischung": "normal",   // karte: Papierfarbe; helles Logo auf dunkler Karte: logo_mischung normal
//                   "maske": [[[x,y],…], [[x,y],…]] } ] }   // optional (0.4.0): Logo nur innerhalb dieser Polygone (Foto-Pixel)
// Szenen-Physik (Kritik Runde 3: Brandzeichen lief scharf über Brettfugen, Stempel über die Papierkante): mit "maske"
// je Brett/Blatt ein Polygon angeben – das Logo bricht an Fugen und Kanten ab wie echtes Material. Ein Stempel, der über
// die Papierkante reicht, wird so an der Kante abgeschnitten (Abriss) statt auf dem Untergrund weiterzulaufen.
// Fotos nur frei lizenziert (CC0, Unsplash-/Pexels-Lizenz, CC BY mit Nennung), ohne erkennbare Personen und fremde
// Marken; Quelle und Lizenz in arbeit/fotos/LIZENZEN.md (Skill, Abschnitt Anwendungen).
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

export const ARTEN = ["gravur", "brand", "stempel", "praegung", "folie", "druck", "karte"];

// Perspektive: 4 Ecken → matrix3d
export function homographie(w, h, q) {
  const [x0, y0, x1, y1, x2, y2, x3, y3] = q.flat();
  const A = [], b = [];
  const src = [[0, 0], [w, 0], [w, h], [0, h]], dst = [[x0, y0], [x1, y1], [x2, y2], [x3, y3]];
  for (let i = 0; i < 4; i++) {
    const [x, y] = src[i], [u, v] = dst[i];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
  }
  for (let i = 0; i < 8; i++) {
    let m = i; for (let r = i + 1; r < 8; r++) if (Math.abs(A[r][i]) > Math.abs(A[m][i])) m = r;
    [A[i], A[m]] = [A[m], A[i]]; [b[i], b[m]] = [b[m], b[i]];
    for (let r = 0; r < 8; r++) if (r !== i) { const f = A[r][i] / A[i][i]; for (let c = i; c < 8; c++) A[r][c] -= f * A[i][c]; b[r] -= f * b[i]; }
  }
  const [a, bb, c, d, e, f, g, hh] = b.map((v, i) => v / A[i][i]);
  return `matrix3d(${a},${d},0,${g},${bb},${e},0,${hh},0,0,1,0,${c},${f},0,1)`;
}

export function umfaerben(svg, farbe) {
  svg = svg.replace(/((?:fill|stroke)\s*=\s*["'])([^"']+)(["'])/gi, (m, a, w, b) => (/^(none|transparent)$/i.test(w.trim()) || /^url\(/i.test(w) ? m : a + farbe + b));
  svg = svg.replace(/((?:fill|stroke)\s*:\s*)([^;"']+)/gi, (m, a, w) => (/^(none|transparent)$/i.test(w.trim()) || /^url\(/i.test(w) ? m : a + farbe));
  if (!/<svg[^>]*\sfill\s*=/i.test(svg)) svg = svg.replace(/<svg\b/i, `<svg fill="${farbe}"`);
  return svg;
}
export const svgDaten = (svg) => "data:image/svg+xml;base64," + Buffer.from(svg).toString("base64");
export const seitenverhaeltnis = (svg) => { const vb = (svg.match(/viewBox\s*=\s*["']([^"']+)/i) || [])[1]?.trim().split(/[\s,]+/).map(Number) || [0, 0, 4, 1]; return vb[2] / vb[3]; };

// Material-Filter je Fläche. t = Tiefe in Pixeln der unverzerrten Fläche (1000 px breit).
function filter(id, art, t, farbe) {
  const kopf = `<filter id="${id}" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB">`;
  const kante = (dx, dy, blur, col, op, name) =>
    `<feOffset in="form" dx="${dx}" dy="${dy}" result="${name}v"/><feComposite in="form" in2="${name}v" operator="out" result="${name}k"/>` +
    `<feGaussianBlur in="${name}k" stdDeviation="${blur}" result="${name}b"/><feFlood flood-color="${col}" flood-opacity="${op}"/>` +
    `<feComposite in2="${name}b" operator="in" result="${name}f"/><feComposite in="${name}f" in2="form" operator="in" result="${name}"/>`;
  const form = (freq, skala, seed = 3) =>
    `<feTurbulence type="fractalNoise" baseFrequency="${freq}" numOctaves="2" seed="${seed}" result="rausch"/>` +
    `<feDisplacementMap in="SourceAlpha" in2="rausch" scale="${skala}" xChannelSelector="R" yChannelSelector="G" result="form"/>`;
  switch (art) {
    case "gravur": // vertieft: dunkler Grund, Schatten an der oberen linken Innenwand, Licht unten rechts
      return kopf + form(0.05, t * 0.35) +
        `<feFlood flood-color="${farbe || "#3b2414"}" flood-opacity="0.6"/><feComposite in2="form" operator="in" result="fuell"/>` +
        kante(t * 0.6, t, t * 0.35, "#120a04", 0.95, "schatten") + kante(-t * 0.4, -t * 0.7, t * 0.3, "#fff1d6", 0.6, "licht") +
        `<feMerge><feMergeNode in="fuell"/><feMergeNode in="schatten"/><feMergeNode in="licht"/></feMerge></filter>`;
    case "brand": // eingebrannt: verkohlter Kern mit ungleicher Tiefe (grobe Wolken), gerösteter Hof, unruhige Kante
      // Kritik Runde 3: „gleichmäßig dunkle Vollfläche“ – ein Brandeisen brennt nie gleich tief
      return kopf + form(0.08, t * 0.7) +
        `<feMorphology in="form" operator="dilate" radius="${t * 0.7}" result="dick"/><feGaussianBlur in="dick" stdDeviation="${t * 1.8}" result="hofb"/>` +
        `<feFlood flood-color="#4a210a" flood-opacity="0.7"/><feComposite in2="hofb" operator="in" result="hof"/>` +
        `<feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="2" seed="11" result="fein"/>` +
        `<feColorMatrix in="fein" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.4 0 0 0 0.25" result="flecken"/>` +
        `<feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="5" result="grob"/>` +
        `<feColorMatrix in="grob" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.6 0 0 0 0.05" result="tiefe"/>` +
        `<feComposite in="flecken" in2="tiefe" operator="arithmetic" k1="1" result="ungleich"/>` +
        `<feComposite in="form" in2="ungleich" operator="in" result="kern0"/><feFlood flood-color="${farbe || "#1c0f07"}" flood-opacity="0.95"/>` +
        `<feComposite in2="kern0" operator="in" result="kern"/>` +
        `<feMorphology in="form" operator="erode" radius="${t * 0.4}" result="innen"/><feComposite in="form" in2="innen" operator="out" result="kante0"/>` +
        `<feGaussianBlur in="kante0" stdDeviation="${t * 0.3}" result="kante1"/><feFlood flood-color="#120804" flood-opacity="0.8"/><feComposite in2="kante1" operator="in" result="kante"/>` +
        `<feMerge><feMergeNode in="hof"/><feMergeNode in="kern"/><feMergeNode in="kante"/></feMerge></filter>`;
    case "stempel": // Farbauftrag: fleckig (grobe und feine Wolken), Kante leicht ausgefranst, Farbe aus dem Logo
      return kopf + form(0.04, t * 0.5) +
        `<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="7" result="grob"/>` +
        `<feColorMatrix in="grob" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.1 0 0 0 0.42" result="wolken"/>` +
        `<feTurbulence type="fractalNoise" baseFrequency="0.35" numOctaves="2" seed="9" result="fein"/>` +
        `<feColorMatrix in="fein" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  9 0 0 0 -2.6" result="poren"/>` +
        `<feComposite in="wolken" in2="poren" operator="arithmetic" k1="1" result="flecken"/>` +
        `<feComposite in="form" in2="flecken" operator="in" result="tinte"/>` +
        (farbe ? `<feFlood flood-color="${farbe}"/>` : `<feOffset in="SourceGraphic" dx="0" dy="0"/>`) +
        `<feComposite in2="tinte" operator="in"/><feComponentTransfer><feFuncA type="linear" slope="0.9"/></feComponentTransfer></filter>`;
    case "praegung": // blind erhaben: Licht oben links, Schatten unten rechts, kaum Farbe
      return kopf + form(0.05, t * 0.15) +
        `<feFlood flood-color="${farbe || "#808080"}" flood-opacity="${farbe ? 0.5 : 0}"/><feComposite in2="form" operator="in" result="fuell"/>` +
        kante(t * 0.6, t * 0.8, t * 0.4, "#ffffff", 0.85, "licht") + kante(-t * 0.6, -t * 0.8, t * 0.4, "#000000", 0.55, "schatten") +
        `<feOffset in="form" dx="${t * 0.5}" dy="${t * 0.7}" result="sv"/><feGaussianBlur in="sv" stdDeviation="${t * 0.6}" result="sb"/>` +
        `<feComposite in="sb" in2="form" operator="out" result="sa"/><feFlood flood-color="#000" flood-opacity="0.35"/><feComposite in2="sa" operator="in" result="aussen"/>` +
        `<feMerge><feMergeNode in="aussen"/><feMergeNode in="fuell"/><feMergeNode in="licht"/><feMergeNode in="schatten"/></feMerge></filter>`;
    case "folie": // glatte Folie: volle Farbe, weicher Glanz
      return kopf + `<feGaussianBlur in="SourceAlpha" stdDeviation="${t}" result="b"/>` +
        `<feSpecularLighting in="b" surfaceScale="4" specularConstant="0.9" specularExponent="22" lighting-color="#ffffff" result="spec"><feDistantLight azimuth="225" elevation="38"/></feSpecularLighting>` +
        `<feComposite in="spec" in2="SourceAlpha" operator="in" result="glanz"/>` +
        `<feComponentTransfer in="SourceGraphic" result="farbe"><feFuncA type="linear" slope="1"/></feComponentTransfer>` +
        `<feComposite in="glanz" in2="farbe" operator="arithmetic" k1="0" k2="0.45" k3="1" k4="0"/></filter>`;
    default: // druck / karte: Farbe zieht ins Material, minimal unruhige Kante
      return kopf + form(0.6, t * 0.12) + `<feComposite in="SourceGraphic" in2="form" operator="in"/></filter>`;
  }
}
const MISCHUNG = { gravur: "hard-light", brand: "multiply", stempel: "multiply", praegung: "hard-light", folie: "normal", druck: "multiply", karte: "normal" };

const KORN = `url("data:image/svg+xml;utf8,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.55 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>')}")`;

// maske: ein Polygon [[x,y],…] oder mehrere [[[x,y],…],…] → Liste von Polygonen (oder null)
export function maskenPolygone(m) {
  if (!Array.isArray(m) || !m.length) return null;
  const liste = typeof m[0][0] === "number" ? [m] : m;
  return liste.filter((pg) => Array.isArray(pg) && pg.length >= 3);
}

// flaechen: [{ ecken, logoUrl, seitenv, art, tiefe, rand, deckkraft, karte }]
export function szeneHtml(fotoUrl, flaechen) {
  const defs = [], ebenen = [];
  flaechen.forEach((f, i) => {
    const art = ARTEN.includes(f.art) ? f.art : "druck";
    const [[ax, ay], [bx, by], [cx, cy], [dx, dy]] = f.ecken;
    const breiteZ = (Math.hypot(bx - ax, by - ay) + Math.hypot(cx - dx, cy - dy)) / 2;
    const hoeheZ = (Math.hypot(dx - ax, dy - ay) + Math.hypot(cx - bx, cy - by)) / 2;
    const L = 1000, H = Math.max(1, Math.round(1000 * hoeheZ / breiteZ));
    const rand = f.rand ?? (art === "karte" ? 0.22 : 0.06);
    let lw = L * (1 - 2 * rand), lh = lw / f.seitenv;
    if (lh > H * (1 - 2 * rand)) { lh = H * (1 - 2 * rand); lw = lh * f.seitenv; }
    const t = f.tiefe ?? 4;
    defs.push(filter(`m${i}`, art, t, f.farbe_material));
    const karte = art === "karte"
      ? `background:${f.karte || "#f4f1ea"};box-shadow:0 2px 2px #0003,0 14px 30px -10px #0007;` : "";
    const korn = art === "karte" ? `<div style="position:absolute;inset:0;background:${KORN};opacity:.25;mix-blend-mode:multiply"></div><div style="position:absolute;inset:0;background:linear-gradient(135deg,#ffffff38,transparent 55%,#00000018)"></div>` : "";
    const polys = maskenPolygone(f.maske);
    const misch = `mix-blend-mode:${f.mischung || MISCHUNG[art]};`;
    // Mit Maske mischt die Hülle (clip-path bildet eine eigene Ebene; die Fläche darin fände sonst nichts zum Mischen)
    let ebene = `<div class="flaeche" style="width:${L}px;height:${H}px;transform:${homographie(L, H, f.ecken)};${polys ? "" : misch}opacity:${f.deckkraft ?? 1};${karte}">` +
      `${korn}<img src="${f.logoUrl}" style="position:relative;width:${lw.toFixed(1)}px;height:${lh.toFixed(1)}px;filter:url(#m${i})${art === "karte" ? "" : " blur(.35px)"};${art === "karte" ? `mix-blend-mode:${f.logo_mischung || "multiply"}` : ""}"></div>`;
    if (polys) {
      defs.push(`<clipPath id="k${i}" clipPathUnits="userSpaceOnUse">${polys.map((pg) => `<polygon points="${pg.map((q) => q.join(",")).join(" ")}"/>`).join("")}</clipPath>`);
      ebene = `<div class="maske" style="clip-path:url(#k${i});${misch}">${ebene}</div>`;
    }
    ebenen.push(ebene);
  });
  return `<!doctype html><html lang="de"><head><meta charset="utf-8"><style>*{margin:0;box-sizing:border-box}html,body{overflow:hidden;background:#000}
.buehne{position:absolute;left:0;top:0;transform-origin:0 0;isolation:isolate}.foto{display:block}
.flaeche{position:absolute;left:0;top:0;transform-origin:0 0;display:grid;place-items:center}.maske{position:absolute;inset:0}</style></head><body>
<svg width="0" height="0" style="position:absolute">${defs.join("")}</svg>
<div class="buehne"><img class="foto" src="${fotoUrl}">${ebenen.join("")}</div></body></html>`;
}

// HTML mit .foto/.buehne auf Fotobreite → PNG in Zielbreite
export async function rendere(page, html, breite, ziel) {
  await page.setContent(html, { waitUntil: "load" });
  const g = await page.evaluate(() => { const i = document.querySelector(".foto"); return { w: i.naturalWidth, h: i.naturalHeight }; });
  const fak = breite / g.w, hoehe = Math.round(g.h * fak);
  await page.setViewportSize({ width: breite, height: hoehe });
  // Höhe fest setzen: mit height:auto schneidet body (overflow:hidden) die Bühne auf 0 px ab (Probelauf c1)
  await page.evaluate(([f, h]) => { document.querySelector(".buehne").style.transform = `scale(${f})`; document.documentElement.style.height = document.body.style.height = h + "px"; }, [fak, hoehe]);
  await page.screenshot({ path: ziel });
}

export function bildDaten(datei) {
  const typ = /\.png$/i.test(datei) ? "png" : /\.webp$/i.test(datei) ? "webp" : "jpeg";
  return `data:image/${typ};base64,${fs.readFileSync(datei).toString("base64")}`;
}

if (process.argv[1]?.endsWith("szene_foto.mjs")) {
  const args = process.argv.slice(2);
  if (args.length < 2) { console.error("Aufruf: node szene_foto.mjs <szene.json> <ziel.png> [--breite 1600] [--html]"); process.exit(2); }
  const [jsonPfad, ziel] = args;
  const i = args.indexOf("--breite");
  const breite = i > -1 ? Number(args[i + 1]) : 1600;
  const basis = path.dirname(path.resolve(jsonPfad));
  const S = JSON.parse(fs.readFileSync(jsonPfad, "utf8"));
  const flaechen = (S.flaechen || []).map((f) => {
    let svg = fs.readFileSync(path.resolve(basis, f.logo), "utf8");
    if (f.farbe) svg = umfaerben(svg, f.farbe);
    return { ...f, logoUrl: svgDaten(svg), seitenv: seitenverhaeltnis(svg) };
  });
  const html = szeneHtml(bildDaten(path.resolve(basis, S.foto)), flaechen);
  if (args.includes("--html")) fs.writeFileSync(ziel.replace(/\.png$/i, ".html"), html);
  const require = createRequire(import.meta.url);
  let pw;
  for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
  if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }
  fs.mkdirSync(path.dirname(path.resolve(ziel)), { recursive: true });
  const browser = await pw.chromium.launch();
  const page = await browser.newPage({ viewport: { width: breite, height: 1000 } });
  await rendere(page, html, breite, ziel);
  await browser.close();
  console.log("Foto-Szene →", ziel);
}
