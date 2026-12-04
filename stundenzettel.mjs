#!/usr/bin/env node
// Kommandozeile: node stundenzettel.mjs <datei.csv> [--csv]
import { readFileSync } from 'node:fs';
import { auswerten, alsCsv, formatStunden, formatDezimal } from './src/stundenzettel.js';

const args = process.argv.slice(2);
const csv = args.includes('--csv');
const datei = args.find((a) => !a.startsWith('--'));
if (!datei) {
  console.error('Aufruf: node stundenzettel.mjs <datei.csv> [--csv]');
  process.exit(2);
}
let text;
let hinweis = '';
try {
  const roh = readFileSync(datei);
  text = new TextDecoder('utf-8').decode(roh);
  // Excel speichert CSV oft als Windows-1252: bei ungültigem UTF-8 neu dekodieren.
  if (text.includes('\uFFFD')) {
    text = new TextDecoder('windows-1252').decode(roh);
    hinweis = 'Hinweis: Datei ist kein gültiges UTF-8, als Windows-1252 gelesen.';
  }
} catch (e) {
  console.error(`Datei nicht lesbar: ${datei} (${e.code ?? e.message})`);
  process.exit(2);
}
const ergebnis = auswerten(text);
if (hinweis) console.error(hinweis);
if (csv) {
  process.stdout.write(alsCsv(ergebnis));
} else {
  const kopf = ['Mitarbeiter', 'Monat', 'Tage', 'Arbeitsstd.', 'Überstd.', 'Wochenendstd.'];
  const zeilen = ergebnis.ergebnisse.map((r) => [
    r.mitarbeiter, r.monat, String(r.tage),
    `${formatStunden(r.arbeitsminuten)} (${formatDezimal(r.arbeitsminuten)})`,
    `${formatStunden(r.ueberminuten)} (${formatDezimal(r.ueberminuten)})`,
    `${formatStunden(r.wochenendminuten)} (${formatDezimal(r.wochenendminuten)})`,
  ]);
  const breite = kopf.map((k, i) => Math.max(k.length, ...zeilen.map((z) => z[i].length)));
  const zeile = (z) => z.map((f, i) => (i < 3 ? f.padEnd(breite[i]) : f.padStart(breite[i]))).join('  ');
  console.log(zeile(kopf));
  console.log(breite.map((b) => '-'.repeat(b)).join('  '));
  zeilen.forEach((z) => console.log(zeile(z)));
  if (zeilen.length === 0) console.log('(keine gültigen Zeilen)');
  console.log(`\nFehlerhafte Zeilen: ${ergebnis.fehler.length}`);
  for (const f of ergebnis.fehler) console.log(`  Zeile ${f.zeile}: ${f.grund}\n    ${f.inhalt}`);
}
