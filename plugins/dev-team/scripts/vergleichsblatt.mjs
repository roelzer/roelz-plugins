#!/usr/bin/env node
// Vergleichsblatt: legt Bildschirmfotos nebeneinander auf ein Bild, damit ein Entwurf direkt neben echten Vorbildern
// beurteilt wird statt aus der Erinnerung (Designer-Messung 10.12.2026: Vorbilder nur genannt, nie angesehen).
// Aufruf: node vergleichsblatt.mjs <ziel.jpg> <bild1> [<bild2> …] [--breite 900]
// Die Bildunterschrift ist der Ordner- und Dateiname. Läuft mit Playwright, ohne ImageMagick (auch unter Windows).
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
let pw;
for (const ort of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) { try { pw = require(require.resolve("playwright", { paths: [ort] })); break; } catch {} }
if (!pw) { try { pw = require("playwright"); } catch { console.error("Playwright fehlt: npm i -D playwright && npx playwright install chromium"); process.exit(2); } }

const args = process.argv.slice(2);
const bi = args.indexOf("--breite");
const breite = bi >= 0 ? Number(args.splice(bi, 2)[1]) || 900 : 900;
const [ziel, ...bilder] = args;
if (!ziel || !bilder.length) { console.error("Aufruf: node vergleichsblatt.mjs <ziel.jpg> <bild1> [<bild2> …] [--breite 900]"); process.exit(2); }
const fehlt = bilder.filter((b) => !fs.existsSync(b));
if (fehlt.length) { console.error("Bild fehlt: " + fehlt.join(", ")); process.exit(2); }

const typ = (b) => ({ ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp" })[path.extname(b).toLowerCase()] || "png";
const name = (b) => path.basename(path.dirname(path.resolve(b))) + "/" + path.basename(b);
const zellen = bilder.map((b) => `<figure><img src="data:image/${typ(b)};base64,${fs.readFileSync(b).toString("base64")}"><figcaption>${name(b).replace(/[<&]/g, "")}</figcaption></figure>`).join("");
const spalten = bilder.length === 4 ? 2 : Math.min(bilder.length, 3);
const html = `<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#888;font:14px system-ui,sans-serif}
main{display:grid;grid-template-columns:repeat(${spalten},${breite}px);gap:16px;padding:16px;width:max-content;align-items:start}
figure{margin:0;background:#fff}img{display:block;width:100%}figcaption{padding:6px 8px;color:#222}</style><main>${zellen}</main>`;

const browser = await pw.chromium.launch();
const seite = await browser.newPage({ viewport: { width: spalten * (breite + 16) + 16, height: 600 } });
await seite.setContent(html, { waitUntil: "load" });
fs.mkdirSync(path.dirname(path.resolve(ziel)), { recursive: true });
await seite.locator("main").screenshot({ path: ziel, type: /\.png$/i.test(ziel) ? "png" : "jpeg", quality: /\.png$/i.test(ziel) ? undefined : 80 });
await browser.close();
console.log("Vergleichsblatt: " + ziel);
