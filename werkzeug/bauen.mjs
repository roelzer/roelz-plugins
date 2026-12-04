// Baut stundenzettel.html: Vorlage + Kernlogik + Beispieldaten in EINER Datei,
// damit das Werkzeug per Doppelklick (file://) ohne Server läuft.
// Aufruf: node werkzeug/bauen.mjs   (Prüfung, ob aktuell: --pruefen)
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const p = (rel) => new URL(`../${rel}`, import.meta.url);
export function baue() {
  // '</script' im eingebetteten Text würde den <script>-Block vorzeitig beenden.
  const schutz = (t) => t.replace(/<\/script/gi, '<\\/script');
  const kern = schutz(readFileSync(p('src/stundenzettel.js'), 'utf8').replace(/^export /gm, ''));
  const beispiel = schutz(readFileSync(p('beispiel/stundenzettel.csv'), 'utf8').replace(/[\\`$]/g, '\\$&'));
  return readFileSync(p('werkzeug/vorlage.html'), 'utf8')
    .replace('/*KERN*/', () => kern)
    .replace('/*BEISPIEL*/', () => beispiel);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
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
