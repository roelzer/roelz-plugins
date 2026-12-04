#!/usr/bin/env node
// Kommandozeile: node auswertung.js stundenzettel.csv [--csv ergebnis.csv] [--fehler fehler.csv]
'use strict';
const fs = require('fs');
const { auswerten, ergebnisAlsCsv, fehlerAlsCsv, zahlDE } = require('./stundenzettel-core.js');

const args = process.argv.slice(2);
const opt = name => { const i = args.indexOf(name); if (i < 0) return null; const v = args[i + 1]; args.splice(i, 2); return v; };
const csvOut = opt('--csv');
const fehlerOut = opt('--fehler');
const datei = args[0];

if (!datei || datei === '-h' || datei === '--help') {
  console.log('Aufruf: node auswertung.js <stundenzettel.csv> [--csv ergebnis.csv] [--fehler fehler.csv]');
  process.exit(datei ? 0 : 1);
}

const res = auswerten(fs.readFileSync(datei, 'utf8'));

const kopf = ['Mitarbeiter', 'Monat', 'Tage', 'Arbeitsstd.', 'Überstd.', 'Wochenendstd.', 'Fehlerh. Zeilen'];
const rows = res.ergebnisse.map(r => [r.mitarbeiter, r.monat, String(r.arbeitstage), zahlDE(r.arbeitsstunden),
  zahlDE(r.ueberstunden), zahlDE(r.wochenendstunden), String(r.fehlerhafteZeilen)]);
const breite = kopf.map((k, i) => Math.max(k.length, ...rows.map(r => r[i].length)));
const fmt = r => r.map((c, i) => i < 2 ? c.padEnd(breite[i]) : c.padStart(breite[i])).join('  ');
console.log(fmt(kopf));
console.log(breite.map(b => '-'.repeat(b)).join('  '));
rows.forEach(r => console.log(fmt(r)));
console.log(`\n${res.zeilenGesamt} Datenzeilen, ${res.zeilenOk} gültig, ${res.fehler.length} fehlerhaft.`);

if (res.fehler.length) {
  console.log('\nFehlerhafte Zeilen:');
  res.fehler.forEach(f => console.log(`  Zeile ${f.nr}: ${f.grund}  →  ${f.zeile}`));
}

if (csvOut) { fs.writeFileSync(csvOut, '﻿' + ergebnisAlsCsv(res)); console.log(`\nErgebnis gespeichert: ${csvOut}`); }
if (fehlerOut) { fs.writeFileSync(fehlerOut, '﻿' + fehlerAlsCsv(res)); console.log(`Fehlerliste gespeichert: ${fehlerOut}`); }
