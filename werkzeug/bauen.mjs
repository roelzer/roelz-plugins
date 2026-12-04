// Baut stundenzettel.html: Vorlage + Kernlogik + Beispieldaten in EINER Datei,
// damit das Werkzeug per Doppelklick (file://) ohne Server läuft.
// Aufruf: node werkzeug/bauen.mjs   (Prüfung, ob aktuell: --pruefen)
import { readFileSync, writeFileSync } from 'node:fs';

const p = (rel) => new URL(`../${rel}`, import.meta.url);
export function baue() {
  const kern = readFileSync(p('src/stundenzettel.js'), 'utf8').replace(/^export /gm, '');
  const beispiel = readFileSync(p('beispiel/stundenzettel.csv'), 'utf8').replace(/[\\`$]/g, '\\$&');
  return readFileSync(p('werkzeug/vorlage.html'), 'utf8')
    .replace('/*KERN*/', () => kern)
    .replace('/*BEISPIEL*/', () => beispiel);
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  const html = baue();
  if (process.argv.includes('--pruefen')) {
    const ist = readFileSync(p('stundenzettel.html'), 'utf8');
    if (ist !== html) { console.error('stundenzettel.html ist veraltet: node werkzeug/bauen.mjs'); process.exit(1); }
    console.log('stundenzettel.html ist aktuell');
  } else {
    writeFileSync(p('stundenzettel.html'), html);
    console.log('stundenzettel.html geschrieben');
  }
}
