#!/usr/bin/env node
// Ein Befehl für den Schluss des schnellen Wegs: Kopfzeilen, dann Prüfung, Leistung, Recht und Vorschau zugleich.
// Aufruf: node fertig.mjs website/<name>/site        (Exit 1, solange etwas zu beheben ist; Einzelheiten in arbeit/pruefung/)
//         node fertig.mjs website/<name>/site --recht '{"name":"…","art":"verein|firma|person","ort":"…","telefon":"…","email":"…","css":"stil.css"}'
//           legt impressum.html und datenschutz.html mit markierten Platzhaltern an (nie über vorhandene Dateien)
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const [ordner, art, angaben] = process.argv.slice(2);
if (!ordner || !fs.existsSync(ordner)) { console.error("Aufruf: node fertig.mjs <site-ordner> [--recht '{…}']"); process.exit(2); }
const HIER = path.dirname(fileURLToPath(import.meta.url)), site = path.resolve(ordner), arbeit = path.join(site, "../arbeit"), name = path.basename(path.dirname(site));

if (art === "--recht") {
  const d = JSON.parse(angaben || "{}"), t = (s) => String(s).replace(/[&<>"]/g, (z) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[z]);
  const feld = (w, ersatz) => (w ? t(w) : `<span class="offen">[${ersatz}]</span>`), firma = t(d.name || "[Name]"), verein = d.art === "verein";
  const mail = d.email ? `<a href="mailto:${t(d.email)}">${t(d.email)}</a>` : `<span class="offen">[E-Mail-Adresse]</span>`;
  const seite = (titel, inhalt) => `<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${titel} – ${firma}</title><meta name="description" content="${titel} von ${firma}"><meta name="robots" content="noindex"><link rel="stylesheet" href="${t(d.css || "stil.css")}"></head>
<body class="rechtsseite"><header><a href="index.html">${firma} – zur Startseite</a></header><main class="recht"><h1>${titel}</h1>
${inhalt}
</main><footer><nav aria-label="Rechtliches"><a href="impressum.html">Impressum</a> <a href="datenschutz.html">Datenschutz</a></nav></footer></body></html>
`;
  const anschrift = `${firma}<br>${feld(d.strasse, "Straße und Hausnummer")}<br>${feld(d.plz, "PLZ")} ${feld(d.ort, "Ort")}`;
  const seiten = {
    "impressum.html": seite("Impressum", `<p>Angaben nach § 5 DDG</p><p>${anschrift}</p>
<h2>${verein ? "Vertreten durch den Vorstand" : d.art === "firma" ? "Vertreten durch" : "Inhaberin oder Inhaber"}</h2><p>${feld(d.vertreten, "Vor- und Nachname")}</p>
<h2>Kontakt</h2><p>Telefon: ${feld(d.telefon, "Nummer")}<br>E-Mail: ${mail}</p>
${verein || d.art === "firma" ? `<h2>${verein ? "Vereinsregister" : "Handelsregister"}</h2><p>Registergericht: ${feld(d.gericht, "Amtsgericht")}<br>Registernummer: ${feld(d.register, verein ? "VR-Nummer" : "HRA/HRB-Nummer, sonst streichen")}</p>\n` : ""}<h2>Umsatzsteuer</h2><p>USt-IdNr.: ${feld(d.ust, "nur falls vorhanden, sonst streichen")}</p>
<h2>Bildnachweise</h2><p>${feld(d.bilder, "Urheber und Lizenz aus QUELLEN.md")}</p>`),
    "datenschutz.html": seite("Datenschutz", `<h2>Verantwortlicher</h2><p>${anschrift}<br>E-Mail: ${mail}</p>
<h2>Aufruf der Website</h2><p>Beim Aufruf verarbeitet unser Hosting-Anbieter <span class="offen">[Name und Anschrift des Hosters]</span> als Auftragsverarbeiter technisch nötige Daten: IP-Adresse, Zeitpunkt, abgerufene Datei und Browserkennung. Zweck ist die sichere Auslieferung der Seite. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO. Die Server-Protokolle werden gelöscht nach <span class="offen">[Speicherdauer beim Hoster]</span>.</p>
<h2>Keine Cookies, kein Tracking</h2><p>Diese Website setzt keine Cookies, misst kein Nutzungsverhalten und lädt nichts von fremden Servern. Schriften und Bilder liegen auf dem eigenen Webspace.</p>
<h2>Kontakt per E-Mail oder Telefon</h2><p>Wer uns schreibt oder anruft, dessen Angaben verarbeiten wir, um die Anfrage zu beantworten. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO, sonst lit. f. Wir löschen die Daten, wenn die Anfrage erledigt ist und keine gesetzliche Aufbewahrungsfrist gilt.</p>
<h2>Rechte der Betroffenen</h2><p>Es besteht ein Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch (Art. 15 bis 21 DSGVO). Eine erteilte Einwilligung kann jederzeit mit Wirkung für die Zukunft widerrufen werden (Widerruf nach Art. 7 Abs. 3 DSGVO).</p>
<h2>Beschwerde</h2><p>Es besteht ein Beschwerderecht bei einer Datenschutz-Aufsichtsbehörde (Art. 77 DSGVO). Zuständig ist: <span class="offen">[Behörde des Bundeslandes]</span>.</p>
<p>Dieser Text ist ein Gerüst und wird vor der Veröffentlichung geprüft und ergänzt.</p>`),
  };
  for (const [datei, text] of Object.entries(seiten)) {
    const p = path.join(site, datei);
    if (fs.existsSync(p)) { console.log(`${datei}: gibt es schon, nicht überschrieben`); continue; }
    fs.writeFileSync(p, text); console.log(`${datei} angelegt (Platzhalter: class="offen"; Kopf, .recht und .offen gestaltest du in deinem CSS)`);
  }
  process.exit(0);
}

const lauf = (skript, ...a) => new Promise((r) => { const k = spawn("node", [path.join(HIER, skript), ...a]); let t = ""; k.stdout.on("data", (d) => (t += d)); k.stderr.on("data", (d) => (t += d)); k.on("close", (c) => r({ skript, code: c, text: t.trim() })); });
fs.mkdirSync(path.join(arbeit, "pruefung"), { recursive: true });
const kopf = await lauf("kopfzeilen.mjs", site);
const erg = [kopf, ...(await Promise.all([lauf("pruefen.mjs", site), lauf("leistung.mjs", site), lauf("recht.mjs", site), lauf("vorschau.mjs", site, path.join(arbeit, `${name}-vorschau.html`), "--pruefen", path.join(arbeit, "vorschau"))]))];
fs.writeFileSync(path.join(arbeit, "pruefung/fertig.txt"), erg.map((e) => `## ${e.skript} (${e.code})\n${e.text}`).join("\n\n"));
for (const e of erg) {
  const wichtig = e.text.split("\n").filter((z) => /^\s*(P0|FEHLER|LÜCKE)|unter 90|Error|Hinweis/.test(z)).map((z) => z.slice(0, 260));
  console.log(`${e.code ? "✗" : "✓"} ${e.skript}${wichtig.length ? "\n   " + wichtig.slice(0, 9).join("\n   ") : ""}${e.code && !wichtig.length ? "\n   " + e.text.slice(-300) : ""}`);
}
const rot = erg.filter((e) => e.code).length;
console.log(rot ? `\n${rot} Prüfung(en) rot: beheben, dann noch einmal.` : `\nAlles grün. Vorschau: ${path.join(arbeit, `${name}-vorschau.html`)} · Bilder: ${path.join(arbeit, "pruefung")}`);
process.exit(rot ? 1 : 0);
