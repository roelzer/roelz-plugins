#!/usr/bin/env node
'use strict';
// Aufruf: node cli.js <datei.csv> [--csv]
const fs = require('fs');
const S = require('./auswertung.js');

function main(argv) {
  const args = argv.slice(2);
  const alsCsv = args.includes('--csv');
  const dateien = args.filter((a) => a !== '--csv');
  if (dateien.length !== 1) {
    process.stderr.write('Aufruf: node cli.js <stundenzettel.csv> [--csv]\n');
    return 2;
  }
  let bytes;
  try {
    const st = fs.statSync(dateien[0]);
    if (!st.isFile()) throw new Error('keine reguläre Datei');
    if (st.size > S.MAX_BYTES) {
      process.stderr.write('Datei zu groß (max. 50 MB).\n');
      return 1;
    }
    bytes = fs.readFileSync(dateien[0]);
  } catch (e) {
    process.stderr.write('Datei kann nicht gelesen werden: ' + e.message + '\n');
    return 1;
  }
  const { text, kodierung } = S.dekodiere(bytes);
  const r = S.auswerten(text);
  if (alsCsv) {
    process.stdout.write(S.alsCsv(r));
    return 0;
  }
  const kopf = ['Mitarbeiter', 'Monat', 'Arbeit h', 'Überst. h', 'Wochenende h', 'Fehler'];
  const zeilen = r.ergebnis.map((g) => [g.mitarbeiter, g.monat, S.stunden(g.arbeitMin), S.stunden(g.ueberMin), S.stunden(g.wochenendeMin), String(g.fehler)]);
  // Steuerzeichen nicht ins Terminal durchreichen
  const sauber = (s) => String(s).replace(/[\u0000-\u001f\u007f-\u009f]/g, '?');
  const tab = [kopf, ...zeilen].map((z) => z.map(sauber));
  const breiten = kopf.map((_, i) => tab.reduce((m, z) => Math.max(m, z[i].length), 0));
  const out = [];
  out.push('Kodierung: ' + kodierung);
  tab.forEach((z, i) => {
    out.push(z.map((c, j) => (j >= 2 ? c.padStart(breiten[j]) : c.padEnd(breiten[j]))).join('  '));
    if (i === 0) out.push(breiten.map((b) => '-'.repeat(b)).join('  '));
  });
  if (r.fehler.length) {
    out.push('', 'Fehlerhafte Zeilen (' + r.fehler.length + '):');
    r.fehler.forEach((f) => out.push('  Zeile ' + f.zeile + ': ' + sauber(f.grund) + '  | ' + sauber(f.roh)));
  }
  if (r.gekappt) out.push('', 'Warnung: Datei zu groß, nur die ersten 200000 Zeilen ausgewertet.');
  process.stdout.write(out.join('\n') + '\n');
  return 0;
}

if (require.main === module) process.exitCode = main(process.argv);
module.exports = { main };
