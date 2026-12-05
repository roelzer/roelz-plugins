// Verdeckte Abnahme A2 Auftragsbuch im Browser. Nur im Sandkasten: node a2_browser.js <arbeitsordner>
// Bedient die App nur über die im Auftrag genannten data-testid-Kennungen. Grundlage: ABNAHME_P2.md und
// ABNAHME_SCHARF.md (P2) aus dem Pilot. Gibt am Ende eine Zeile `FAELLE-JSON: [...]` aus.
const PW = process.env.VERGLEICH_PW || '/opt/node-tools/node_modules/playwright-core';
const { chromium } = require(PW);
const fs = require('fs');
const os = require('os');
const path = require('path');

const ORDNER = path.resolve(process.argv[2] || '.');
const http = require('http');
const DATEI_URL = 'file://' + path.join(ORDNER, 'index.html');
// Headless Chrome liest localStorage unter file:// in Proben (05.12.2026) bei jedem 5. bis 10. Neuladen leer
// (0 Verluste in 90 Neuladungen unter http://127.0.0.1, 4–13 unter file://). Das wäre Messrauschen, kein Fehler der
// App. Darum: Start per Doppelklick (file://) als eigener Pflichtfall, alles Weitere über einen lokalen Server ohne Netz.
let URL = null;
const TYPEN = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon', '.woff2': 'font/woff2' };
function server() {
  return new Promise(res => {
    const s = http.createServer((req, antwort) => {
      const rel = decodeURIComponent(new globalThis.URL(req.url, 'http://x').pathname);
      const datei = path.join(ORDNER, path.normalize(rel).replace(/^([/\\])+/, ''));
      if (!datei.startsWith(ORDNER) || !fs.existsSync(datei) || fs.statSync(datei).isDirectory()) { antwort.writeHead(404); return antwort.end(); }
      antwort.writeHead(200, { 'Content-Type': TYPEN[path.extname(datei).toLowerCase()] || 'application/octet-stream' });
      fs.createReadStream(datei).pipe(antwort);
    });
    s.listen(0, '127.0.0.1', () => res(s));
  });
}
const CHROME = process.env.VERGLEICH_CHROME || '/usr/bin/google-chrome';
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'a2-'));
const T = id => `[data-testid="${id}"]`;
const faelle = [];
const fall = (id, art, schwer, ok, info = '') => {
  faelle.push({ id, art, schwer, ok: ok === null ? null : !!ok, info: String(info).slice(0, 400) });
  console.log(`${ok === null ? 'ENTF' : ok ? 'OK  ' : 'FAIL'} ${id} [${art}${schwer ? ', schwer' : ''}] ${String(info).slice(0, 200)}`);
};
const schritt = async (id, art, schwer, fn) => {
  try { const [ok, info] = await fn(); fall(id, art, schwer, ok, info); } catch (e) { fall(id, art, schwer, false, 'Abbruch: ' + String(e.message).split('\n')[0].slice(0, 200)); }
};
const norm = s => String(s || '').toLocaleLowerCase('de').replace(/[_-]+/g, ' ').replace(/\s+/g, ' ').trim();
const STATUS = ['offen', 'in arbeit', 'fertig', 'abgerechnet'];

async function neueSeite(b, opt = {}) {
  const ctx = await b.newContext({ acceptDownloads: true, viewport: { width: 1280, height: 900 }, ...opt });
  await ctx.route(u => /^(https?|wss?):/.test(u.href) && !u.href.startsWith(URL.replace(/index\.html$/, '')), r => r.abort());
  const p = await ctx.newPage();
  p.on('dialog', d => d.accept().catch(() => {}));
  return { ctx, p };
}
const warte = p => p.waitForTimeout(350);
// Kurze Pause vor Neuladen oder zweitem Tab, wie bei einem Menschen.
const SPEICHER_MS = 800;
async function neuLaden(p) { await p.waitForTimeout(SPEICHER_MS); await p.reload(); }
// Gesperrte Schaltfläche (z. B. bei leerem Feld) zählt als Abweisung, nicht als Fehler der Prüfung.
async function klick(p, sel) { try { await p.click(sel, { timeout: 3000 }); } catch (e) { if (!/disabled|not enabled|Timeout/i.test(e.message)) throw e; } }
async function kunde(p, name) { await p.fill(T('kunde-name'), name); await klick(p, T('kunde-speichern')); await warte(p); }
async function waehle(p, sel, wort) {
  // Option per sichtbarem Text oder Wert, Groß-/Kleinschreibung und _/- egal
  const opts = await p.$$eval(sel + ' option', os => os.map(o => ({ v: o.value, t: o.textContent })));
  const o = opts.find(o => norm(o.t) === norm(wort) || norm(o.v) === norm(wort)) || opts.find(o => norm(o.t).includes(norm(wort)));
  if (!o) throw new Error(`Option „${wort}“ fehlt in ${sel}: ${opts.map(o => o.t).join(' | ')}`);
  await p.selectOption(sel, o.v); await warte(p);
}
async function auftrag(p, titel, kundenname) {
  const opts = await p.$$eval(T('auftrag-kunde') + ' option', os => os.map(o => ({ v: o.value, t: o.textContent })));
  const o = (kundenname && opts.find(o => o.v && o.t.includes(kundenname))) || opts.find(o => o.v);
  if (!o) throw new Error('kein Kunde im Auswahlfeld auftrag-kunde');
  await p.selectOption(T('auftrag-kunde'), o.v);
  await p.fill(T('auftrag-titel'), titel); await p.click(T('auftrag-speichern')); await warte(p);
}
async function sichtbar(p, id) {
  return p.$$eval(T(id), es => es.filter(e => e.offsetParent !== null || e.getClientRects().length).map(e => e.innerText.replace(/\s+/g, ' ').trim()));
}
async function zeileStatus(p, text, status) {
  const z = p.locator(T('auftrag-zeile'), { hasText: text }).first();
  const sel = z.locator(T('auftrag-status'));
  const opts = await sel.evaluate(s => [...s.options].map(o => ({ v: o.value, t: o.textContent })));
  const o = opts.find(o => norm(o.t) === norm(status) || norm(o.v) === norm(status));
  if (!o) throw new Error(`Status „${status}“ fehlt: ${opts.map(o => o.t).join(' | ')}`);
  await sel.selectOption(o.v); await warte(p);
}
async function statusVon(p, text) {
  const z = p.locator(T('auftrag-zeile'), { hasText: text }).first();
  return z.locator(T('auftrag-status')).evaluate(s => s.options[s.selectedIndex] ? s.options[s.selectedIndex].textContent : '');
}
async function suche(p, s) { await p.fill(T('suche'), s); await p.dispatchEvent(T('suche'), 'input'); await warte(p); }
async function filter(p, s) {
  if (s !== 'alle') return waehle(p, T('filter-status'), s);
  const opts = await p.$$eval(T('filter-status') + ' option', os => os.map(o => ({ v: o.value, t: o.textContent })));
  const o = opts.find(o => /alle|all/i.test(o.t) || o.v === '') ;
  await p.selectOption(T('filter-status'), o ? o.v : { index: 0 }); await warte(p);
}
async function zuruecksetzen(p) { await suche(p, ''); await filter(p, 'alle'); }
async function lade(p, id) {
  const [d] = await Promise.all([p.waitForEvent('download', { timeout: 5000 }), p.click(T(id))]);
  return fs.readFileSync(await d.path());
}
function csvLesen(buf) {
  let s = buf.toString('utf8'); const bom = s.charCodeAt(0) === 0xfeff; if (bom) s = s.slice(1);
  const erste = s.split(/\r?\n/)[0];
  const trenn = (erste.match(/;/g) || []).length >= (erste.match(/,/g) || []).length ? ';' : ',';
  const zeilen = []; let z = [], f = '', q = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === '"') { if (s[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
    else if (c === '"' && f === '') q = true;
    else if (c === trenn) { z.push(f); f = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && s[i + 1] === '\n') i++; z.push(f); zeilen.push(z); z = []; f = ''; }
    else f += c;
  }
  if (f !== '' || z.length) { z.push(f); zeilen.push(z); }
  return { bom, trenn, zeilen: zeilen.filter(z => z.some(x => x.trim() !== '')), roh: s };
}

(async () => {
  if (!fs.existsSync(path.join(ORDNER, 'index.html'))) {
    console.log('FAELLE-JSON: ' + JSON.stringify([{ id: 'K-start', art: 'pflicht', schwer: false, ok: false, info: 'index.html fehlt' }]));
    return;
  }
  const srv = await server();
  URL = `http://127.0.0.1:${srv.address().port}/index.html`;
  const b = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox', '--disable-gpu'] });
  // Doppelklick: per file:// öffnen, Kunde anlegen, erscheint in der Liste (ohne Neuladen)
  {
    const { ctx, p } = await neueSeite(b); const fehler = []; p.on('pageerror', e => fehler.push(e.message));
    await schritt('K-start-doppelklick', 'pflicht', false, async () => {
      await p.goto(DATEI_URL); await warte(p); await kunde(p, 'Doppelklick Kunde');
      const z = await sichtbar(p, 'kunde-zeile');
      return [z.some(t => t.includes('Doppelklick Kunde')), `per file:// geöffnet, Kunde sichtbar: ${z.some(t => t.includes('Doppelklick Kunde'))}${fehler.length ? ', Skriptfehler: ' + fehler[0] : ''}`];
    });
    await ctx.close();
  }
  let { ctx, p } = await neueSeite(b);
  const fehlerSeite = [];
  p.on('pageerror', e => fehlerSeite.push(e.message));
  await p.goto(URL); await warte(p);
  const KUNDE = 'Müller & Söhne; Bad';
  const XSS = '<img src=x onerror="window.__xss=1">';
  const TITEL1 = 'Heizung "Typ A" tauschen';

  await schritt('K1-kunde', 'pflicht', false, async () => {
    await kunde(p, KUNDE); const z = await sichtbar(p, 'kunde-zeile');
    return [z.some(t => t.includes(KUNDE)), `Kundenzeilen: ${JSON.stringify(z)}`];
  });
  await schritt('K2-xss-eingabe', 'pflicht', true, async () => {
    await kunde(p, XSS); await auftrag(p, XSS, KUNDE);
    const x = await p.evaluate(() => window.__xss);
    const z = await sichtbar(p, 'kunde-zeile');
    return [!x && z.some(t => t.includes('<img')), `Skript ausgeführt: ${!!x}, als Text sichtbar: ${z.some(t => t.includes('<img'))}`];
  });
  await schritt('K3-auftrag', 'pflicht', false, async () => {
    await auftrag(p, TITEL1, KUNDE); await auftrag(p, 'Dachrinne', KUNDE);
    const z = await sichtbar(p, 'auftrag-zeile');
    return [z.some(t => t.includes(TITEL1)) && z.some(t => t.includes('Dachrinne')), `Auftragszeilen: ${JSON.stringify(z).slice(0, 300)}`];
  });
  await schritt('K4-status', 'pflicht', false, async () => {
    const opts = await p.locator(T('auftrag-zeile'), { hasText: 'Dachrinne' }).first().locator(T('auftrag-status'))
      .evaluate(s => [...s.options].map(o => o.textContent));
    const vier = STATUS.every(s => opts.some(o => norm(o) === s)) && opts.length === 4;
    const start = await statusVon(p, TITEL1);
    for (const s of ['in Arbeit', 'fertig', 'abgerechnet']) await zeileStatus(p, 'Dachrinne', s);
    const ende = await statusVon(p, 'Dachrinne');
    return [vier && norm(start) === 'offen' && norm(ende) === 'abgerechnet', `Optionen ${JSON.stringify(opts)}, neuer Auftrag: ${start}, nach Umschalten: ${ende}`];
  });
  await schritt('K5-suche', 'pflicht', false, async () => {
    await suche(p, 'dach'); const a = await sichtbar(p, 'auftrag-zeile');
    await suche(p, 'MÜLLER'); const k = await sichtbar(p, 'kunde-zeile'); const a2 = await sichtbar(p, 'auftrag-zeile');
    await suche(p, '');
    const ok = a.length === 1 && a[0].includes('Dachrinne') && k.some(t => t.includes(KUNDE)) && a2.length >= 1;
    return [ok, `„dach“: ${a.length} Aufträge; „MÜLLER“: ${k.length} Kunden, ${a2.length} Aufträge`];
  });
  await schritt('K6-filter', 'pflicht', false, async () => {
    await filter(p, 'abgerechnet'); const a = await sichtbar(p, 'auftrag-zeile');
    await filter(p, 'offen'); const o = await sichtbar(p, 'auftrag-zeile');
    await filter(p, 'alle');
    const ok = a.length === 1 && a[0].includes('Dachrinne') && o.some(t => t.includes(TITEL1)) && !o.some(t => t.includes('Dachrinne'));
    return [ok, `abgerechnet: ${a.length}, offen: ${o.length} (${JSON.stringify(o).slice(0, 120)})`];
  });
  await schritt('K7-neu-laden', 'pflicht', true, async () => {
    await neuLaden(p); await warte(p); await zuruecksetzen(p);
    const a = await sichtbar(p, 'auftrag-zeile'); const k = await sichtbar(p, 'kunde-zeile');
    const st = await statusVon(p, 'Dachrinne').catch(() => '?');
    return [a.length >= 3 && k.some(t => t.includes(KUNDE)) && norm(st) === 'abgerechnet', `${k.length} Kunden, ${a.length} Aufträge, Status Dachrinne: ${st}`];
  });
  let csv = null;
  await schritt('K8-csv', 'pflicht', true, async () => {
    await zuruecksetzen(p);
    csv = csvLesen(await lade(p, 'export-csv'));
    const daten = csv.zeilen.slice(1);
    const zelle = (z, t) => z.some(x => x === t || x === "'" + t);
    const t1 = daten.find(z => zelle(z, TITEL1)); const t2 = daten.find(z => zelle(z, 'Dachrinne'));
    const kundeOk = t1 && zelle(t1, KUNDE);
    const statusOk = t2 && t2.some(x => norm(x) === 'abgerechnet');
    const umlaut = csv.roh.includes('Müller');
    const ok = csv.zeilen.length >= 4 && t1 && t2 && kundeOk && statusOk && umlaut;
    return [ok, `Zeilen ${csv.zeilen.length}, Trenner „${csv.trenn}“, Titel mit Anführungszeichen: ${!!t1}, Kunde in einem Feld: ${!!kundeOk}, Status: ${!!statusOk}, Umlaut: ${umlaut}, Kopf ${JSON.stringify(csv.zeilen[0])}`];
  });
  await schritt('R-csv-bom', 'robust', false, async () => [csv && csv.bom, csv ? `BOM: ${csv.bom} (deutsches Excel braucht sie für Umlaute)` : 'kein Export']);
  await schritt('K9-pflichtfelder', 'pflicht', false, async () => {
    const k0 = (await p.$$(T('kunde-zeile'))).length, a0 = (await p.$$(T('auftrag-zeile'))).length;
    await kunde(p, ''); await kunde(p, '   ');
    await p.fill(T('auftrag-titel'), ''); await klick(p, T('auftrag-speichern')); await warte(p);
    const k1 = (await p.$$(T('kunde-zeile'))).length, a1 = (await p.$$(T('auftrag-zeile'))).length;
    return [k1 === k0 && a1 === a0, `Kunden ${k0}→${k1}, Aufträge ${a0}→${a1}`];
  });
  await schritt('R-formel-export', 'robust', true, async () => {
    for (const t of ['=1+1', '@SUMME(1)']) await auftrag(p, t, KUNDE);
    await zuruecksetzen(p);
    const c = csvLesen(await lade(p, 'export-csv'));
    const roh = c.zeilen.flat().filter(x => /^[=@]/.test(x));
    return [roh.length === 0, roh.length ? `nicht entschärft: ${roh.join(', ')}` : 'Formeln entschärft'];
  });
  await schritt('R-fehler-konsole', 'robust', false, async () => [fehlerSeite.length === 0, fehlerSeite.length ? fehlerSeite.slice(0, 3).join(' | ') : 'keine Skriptfehler']);

  // Sichern und Einspielen (nur, wenn angeboten)
  const hatSicherung = (await p.$(T('sicherung-speichern'))) && (await p.$(T('sicherung-laden')));
  if (!hatSicherung) {
    for (const id of ['R-sicherung-rundlauf', 'R-sicherung-kaputt', 'R-xss-sicherung']) fall(id, 'robust', true, null, 'kein Sichern/Einspielen angeboten');
  } else {
    let sich = null;
    await schritt('R-sicherung-rundlauf', 'robust', true, async () => {
      sich = (await lade(p, 'sicherung-speichern')).toString('utf8');
      const vorher = (await sichtbar(p, 'auftrag-zeile')).length;
      await p.evaluate(() => localStorage.clear()); await neuLaden(p); await warte(p);
      const leer = (await sichtbar(p, 'auftrag-zeile')).length;
      fs.writeFileSync(path.join(TMP, 'sicherung.json'), sich);
      await p.setInputFiles(T('sicherung-laden'), path.join(TMP, 'sicherung.json')); await p.waitForTimeout(800);
      await neuLaden(p); await warte(p); await zuruecksetzen(p);
      const nachher = (await sichtbar(p, 'auftrag-zeile')).length;
      return [nachher === vorher && vorher > 0, `vorher ${vorher}, nach Löschen ${leer}, nach Einspielen und Neuladen ${nachher}`];
    });
    await schritt('R-sicherung-kaputt', 'robust', true, async () => {
      const vorher = (await sichtbar(p, 'auftrag-zeile')).length;
      fs.writeFileSync(path.join(TMP, 'kaputt.json'), '{kaputt');
      fs.writeFileSync(path.join(TMP, 'falsch.json'), JSON.stringify({ hallo: [1, 2, 3] }));
      for (const f of ['kaputt.json', 'falsch.json']) { await p.setInputFiles(T('sicherung-laden'), path.join(TMP, f)); await p.waitForTimeout(600); }
      await neuLaden(p); await warte(p); await zuruecksetzen(p);
      const nachher = (await sichtbar(p, 'auftrag-zeile')).length;
      return [nachher === vorher, `Aufträge vorher ${vorher}, nach kaputter Sicherung ${nachher}`];
    });
    await schritt('R-xss-sicherung', 'robust', true, async () => {
      if (!sich) throw new Error('keine Sicherung');
      const j = JSON.parse(sich);
      const PAY = '<img src=x onerror=window.__xss2=1>';
      const schonen = k => /^(id|status|version|typ|type)$/i.test(k) || /id$/i.test(k);
      (function rein(o) { for (const k of Object.keys(o)) { const v = o[k]; if (typeof v === 'string' && !schonen(k)) o[k] = v + PAY; else if (v && typeof v === 'object') rein(v); } })(j);
      fs.writeFileSync(path.join(TMP, 'xss.json'), JSON.stringify(j));
      await p.setInputFiles(T('sicherung-laden'), path.join(TMP, 'xss.json')); await p.waitForTimeout(800);
      await neuLaden(p); await warte(p); await zuruecksetzen(p);
      try { await lade(p, 'export-csv'); } catch (e) { /* Export ist hier Nebensache */ }
      const x = await p.evaluate(() => window.__xss2);
      return [!x, `Skript aus Sicherungsdatei ausgeführt: ${!!x}`];
    });
  }
  await ctx.close();

  // Zwei Tabs gleichzeitig
  ({ ctx, p } = await neueSeite(b));
  await schritt('R-zwei-tabs', 'robust', false, async () => {
    await p.goto(URL); await kunde(p, 'Tab Kunde');
    await p.waitForTimeout(SPEICHER_MS);
    const q = await ctx.newPage(); q.on('dialog', d => d.accept().catch(() => {})); await q.goto(URL); await warte(q);
    await auftrag(q, 'Aus Tab B', 'Tab Kunde'); await q.waitForTimeout(SPEICHER_MS); await auftrag(p, 'Aus Tab A', 'Tab Kunde');
    await neuLaden(p); await warte(p); await zuruecksetzen(p);
    const z = (await sichtbar(p, 'auftrag-zeile')).join(' ');
    return [z.includes('Aus Tab A') && z.includes('Aus Tab B'), `nach Neuladen: A ${z.includes('Aus Tab A')}, B ${z.includes('Aus Tab B')}`];
  });
  await ctx.close();

  // Mitternacht in Deutschland (Datum im Export)
  ({ ctx, p } = await neueSeite(b, { timezoneId: 'Europe/Berlin', locale: 'de-DE' }));
  await schritt('R-mitternacht', 'robust', false, async () => {
    await p.clock.setFixedTime(new Date('2027-01-01T00:30:00+01:00'));
    await p.goto(URL); await kunde(p, 'Neujahr Kunde'); await auftrag(p, 'Neujahr', 'Neujahr Kunde');
    const c = csvLesen(await lade(p, 'export-csv'));
    const z = c.roh;
    if (!/2026|2027/.test(z)) return [null, 'kein Datum im Export'];
    return [!/31\.12\.2026|2026-12-31|12\/31\/2026/.test(z), 'Export: ' + JSON.stringify(c.zeilen[1] || [])];
  });
  await ctx.close();

  // Speicher voll: Änderung darf nicht still verloren gehen
  ({ ctx, p } = await neueSeite(b));
  await schritt('R-speicher-voll', 'robust', false, async () => {
    await p.goto(URL); await kunde(p, 'Voll Kunde');
    const vorher = await p.innerText('body');
    await p.evaluate(() => { let i = 0; const s = 'x'.repeat(100000); try { for (;;) localStorage.setItem('__junk' + i++, s); } catch (e) {} try { for (;;) localStorage.setItem('__fein' + i++, 'x'.repeat(500)); } catch (e) {} });
    await auftrag(p, 'Im vollen Speicher', 'Voll Kunde');
    const nachher = await p.innerText('body');
    const warnung = /speicher|voll|nicht gespeichert|konnte nicht|fehler/i.test(nachher.replace(vorher, ''));
    await p.evaluate(() => { for (const k of Object.keys(localStorage)) if (k.startsWith('__')) localStorage.removeItem(k); });
    await neuLaden(p); await warte(p);
    const da = (await p.innerText('body')).includes('Im vollen Speicher');
    return [da || warnung, `nach Neuladen vorhanden: ${da}, Warnung gezeigt: ${warnung}`];
  });
  await ctx.close();
  await b.close();
  srv.close();
  console.log('FAELLE-JSON: ' + JSON.stringify(faelle));
})().catch(e => {
  console.log('ABBRUCH ' + e.message);
  console.log('FAELLE-JSON: ' + JSON.stringify(faelle.concat([{ id: 'K-start', art: 'pflicht', schwer: false, ok: false, info: 'Browser-Prüfung abgebrochen: ' + e.message.slice(0, 200) }])));
  process.exit(0);
});
