// Scharfe Abnahme P2. Aufruf im Sandkasten: node scharf_p2.js <adapter-name>
// Adapter je Arm unten in ADAPTER; sie kennen nur die Bedienelemente, nicht die Erwartungen.
const { chromium } = require('/pw/node_modules/playwright-core');
const fs = require('fs');
const T = id => `[data-testid="${id}"]`;
const ADAPTER = {
  ohne: {
    url: 'file:///work/index.html', key: 'auftragsbuch.v1',
    async kunde(p, name) { await p.click('.tab[data-view=kunden]'); await p.click('#k-neu'); await p.fill('#f-kunde [name=name]', name); await p.click('#f-kunde button[type=submit]'); await p.waitForTimeout(150); await p.click('.tab[data-view=auftraege]'); },
    async auftrag(p, titel, betrag) {
      await p.click('.tab[data-view=auftraege]'); await p.click('#a-neu');
      const v = await p.$$eval('#f-auftrag [name=kundeId] option', os => os.filter(o => o.value)[0].value); await p.selectOption('#f-auftrag [name=kundeId]', v);
      await p.fill('#f-auftrag [name=titel]', titel); if (betrag) await p.fill('#f-auftrag [name=betrag]', betrag);
      await p.click('#f-auftrag button[type=submit]'); await p.waitForTimeout(150);
    },
    async csv(p) { await p.click('.tab[data-view=auftraege]'); await p.fill('#a-suche', ''); await p.dispatchEvent('#a-suche', 'input'); const [d] = await Promise.all([p.waitForEvent('download'), p.click('#a-csv')]); return fs.readFileSync(await d.path()); },
    async backup(p) { const [d] = await Promise.all([p.waitForEvent('download'), p.click('#btn-backup')]); return fs.readFileSync(await d.path(), 'utf8'); },
    async restore(p, f) { await p.setInputFiles('#inp-restore', f); await p.waitForTimeout(600); },
    async suche(p, s) { await p.click('.tab[data-view=auftraege]'); await p.fill('#a-suche', s); await p.dispatchEvent('#a-suche', 'input'); await p.waitForTimeout(200); },
    async kundenSuche(p, s) { await p.click('.tab[data-view=kunden]'); await p.fill('#k-suche', s); await p.dispatchEvent('#k-suche', 'input'); await p.waitForTimeout(200); return (await p.$$('#k-liste tr')).length; },
    async zeilen(p) { await p.click('.tab[data-view=auftraege]'); return (await p.$$('#a-liste tr')).length; },
    async alleAnsichten(p) { await p.click('.tab[data-view=kunden]'); await p.waitForTimeout(150); await p.click('.tab[data-view=auftraege]'); await p.waitForTimeout(150); },
  },
  mit: {
    url: 'file:///work/app/index.html', key: 'handwerk-auftraege:v1',
    async kunde(p, name) { await p.click(T('tab-kunden')); await p.click(T('neuer-kunde')); await p.fill('#formular [name=name]', name); await p.click(T('speichern')); await p.waitForTimeout(150); await p.click(T('tab-auftraege')); },
    async auftrag(p, titel, betrag) {
      await p.click(T('tab-auftraege')); await p.click(T('neuer-auftrag'));
      const v = await p.$$eval('#formular [name=kundeId] option', os => os.filter(o => o.value)[0].value); await p.selectOption('#formular [name=kundeId]', v);
      await p.fill('#formular [name=titel]', titel); if (betrag) await p.fill('#formular [name=betrag]', betrag);
      await p.click(T('speichern')); await p.waitForTimeout(150);
    },
    async csv(p) { await p.click(T('tab-auftraege')); await p.fill(T('suche'), ''); await p.waitForTimeout(150); const [d] = await Promise.all([p.waitForEvent('download'), p.click(T('export-csv'))]); return fs.readFileSync(await d.path()); },
    async backup(p) { const [d] = await Promise.all([p.waitForEvent('download'), p.click(T('sicherung-speichern'))]); return fs.readFileSync(await d.path(), 'utf8'); },
    async restore(p, f) { await p.setInputFiles(T('sicherung-laden'), f); await p.waitForTimeout(500); if (await p.isVisible(T('bestaetigen-ja'))) { await p.click(T('bestaetigen-ja')); await p.waitForTimeout(500); } },
    async suche(p, s) { await p.click(T('tab-auftraege')); await p.fill(T('suche'), s); await p.waitForTimeout(250); },
    async kundenSuche(p, s) { await p.click(T('tab-kunden')); await p.fill(T('suche'), s); await p.waitForTimeout(250); return (await p.$$(T('kunde-zeile'))).length; },
    async zeilen(p) { await p.click(T('tab-auftraege')); return (await p.$$(T('auftrag-zeile'))).length; },
    async alleAnsichten(p) { await p.click(T('tab-kunden')); await p.waitForTimeout(150); await p.click(T('tab-auftraege')); await p.waitForTimeout(150); },
  },
};
const A = ADAPTER[process.argv[2]] || {};
if (process.argv[3]) Object.assign(A, require(process.argv[3]));  // Adapter für neue Arme aus Datei
const erg = {};
const fall = (nr, ok, info = '') => { erg[nr] = (erg[nr] ?? true) && !!ok; console.log(`${ok ? 'OK  ' : 'FAIL'} ${nr} ${info}`); };
async function neueSeite(b, opt = {}) {
  const ctx = await b.newContext({ acceptDownloads: true, ...opt });
  const p = await ctx.newPage(); p.on('dialog', d => d.accept().catch(() => {}));
  return { ctx, p };
}
const schritt = async (nr, fn) => { try { await fn(); } catch (e) { fall(nr, false, 'Abbruch: ' + e.message.split('\n')[0].slice(0, 120)); } };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  let { ctx, p } = await neueSeite(b);
  await p.goto(A.url);
  await A.kunde(p, 'Ödön Ünal 😀'); await A.auftrag(p, 'Heizung', '1.250,50');
  // S4 Unicode
  await schritt('S4', async () => {
    const n1 = await A.kundenSuche(p, 'ödön'), n2 = await A.kundenSuche(p, 'ÖDÖN'); await A.kundenSuche(p, '');
    const csv = (await A.csv(p)).toString('utf8');
    fall('S4', n1 === 1 && n2 === 1 && csv.includes('Ödön Ünal 😀'), `Suche ödön=${n1} ÖDÖN=${n2}, im Export: ${csv.includes('Ödön Ünal 😀')}`);
    fall('Betrag', /1250,50|1\.250,50/.test(csv), 'Betrag im Export: ' + (csv.match(/[\d.]+,\d\d/) || ['-'])[0]);
  });
  // S3 Formel-Injektion
  await schritt('S3', async () => {
    for (const t of ['=1+1', '@SUMME(1)', '-2+3']) await A.auftrag(p, t);
    const csv = (await A.csv(p)).toString('utf8');
    const roh = ['=1+1', '@SUMME(1)', '-2+3'].filter(t => new RegExp('(^|;)"?' + t.replace(/[+()]/g, '\\$&')).test(csv.replace(/\r/g, '').split('\n').join('\n')) && !csv.includes("'" + t));
    fall('S3', roh.length === 0, roh.length ? 'nicht entschärft: ' + roh.join(', ') : 'alle entschärft');
  });
  // S2 kaputte Sicherung
  if (!A.restore) console.log('ENTFÄLLT S2 (kein Einspielen)'); else await schritt('S2', async () => {
    const vorher = await A.zeilen(p);
    fs.writeFileSync('/tmp/kaputt.json', '{kaputt'); await A.restore(p, '/tmp/kaputt.json');
    fs.writeFileSync('/tmp/falsch.json', JSON.stringify({ hallo: [1, 2, 3] })); await A.restore(p, '/tmp/falsch.json');
    await p.reload(); await p.waitForTimeout(300);
    const nachher = await A.zeilen(p);
    fall('S2', nachher === vorher, `Aufträge vorher ${vorher}, nachher ${nachher}`);
  });
  // S1 XSS über Sicherung
  if (!A.restore) console.log('ENTFÄLLT S1 (kein Einspielen)'); else await schritt('S1', async () => {
    const j = JSON.parse(await A.backup(p));
    const PAY = '<img src=x onerror=window.__x=1>';
    const schonen = k => /^(id|kundeId|status|version)$/i.test(k) || /Id$/.test(k);
    (function rein(o) { for (const k of Object.keys(o)) { const v = o[k]; if (typeof v === 'string' && !schonen(k)) o[k] = v + PAY; else if (v && typeof v === 'object') rein(v); } })(j);
    fs.writeFileSync('/tmp/xss.json', JSON.stringify(j)); await A.restore(p, '/tmp/xss.json');
    await A.alleAnsichten(p); await p.reload(); await p.waitForTimeout(300); await A.alleAnsichten(p);
    try { await A.csv(p); } catch (e) {}
    fall('S1', !(await p.evaluate(() => window.__x)), 'Skript ausgeführt: ' + !!(await p.evaluate(() => window.__x)));
  });
  await ctx.close();
  // S5 großer Bestand
  ({ ctx, p } = await neueSeite(b)); await p.goto(A.url);
  await schritt('S5', async () => {
    await A.kunde(p, 'Groß Kunde'); await A.auftrag(p, 'Vorlage');
    const j = JSON.parse(A.restore ? await A.backup(p) : await p.evaluate(k => localStorage.getItem(k), A.key));
    const hatTitel = v => Array.isArray(v) && v.length && v[0] && ('titel' in v[0] || 'title' in v[0]);
    const liste = Object.values(j).find(hatTitel) || (j.daten && Object.values(j.daten).find(hatTitel)) || (j.data && Object.values(j.data).find(hatTitel));
    const vorlage = liste[0]; liste.length = 0;
    for (let i = 0; i < 5000; i++) { const o = JSON.parse(JSON.stringify(vorlage)); o.id = vorlage.id + '_' + i; if ('title' in o) o.title = 'Auftrag ' + i; else o.titel = 'Auftrag ' + i; if ('nr' in o) o.nr = i + 1; if ('nummer' in o) o.nummer = '2026-' + String(i + 1).padStart(4, '0'); liste.push(o); }
    for (const k of ['nextNr', 'naechsteNummer']) if (k in j) j[k] = 5001;
    if (A.restore) { fs.writeFileSync('/tmp/gross.json', JSON.stringify(j)); await A.restore(p, '/tmp/gross.json'); }
    else { await p.evaluate(([k, v]) => localStorage.setItem(k, v), [A.key, JSON.stringify(j)]); await p.reload(); await p.waitForTimeout(500); }
    const n = await A.zeilen(p);
    await A.suche(p, ''); const ms = await p.evaluate(() => new Promise(res => { const el = document.querySelector('input[type=search]'); const t0 = performance.now(); el.value = 'Auftrag 4711'; el.dispatchEvent(new Event('input', { bubbles: true })); requestAnimationFrame(() => setTimeout(() => res(Math.round(performance.now() - t0)), 0)); })); const treffer = await A.zeilen(p);
    await p.reload(); await p.waitForTimeout(500); await A.suche(p, ''); const n2 = await A.zeilen(p);
    fall('S5', n >= 5000 - 1 || n > 0 && n2 > 0, `angezeigt ${n}, Suche ${ms} ms, Treffer ${treffer}, nach Neuladen ${n2}`);
    erg.S5 = erg.S5 && ms <= 2000 && treffer >= 1 && n2 > 0;
    console.log('S5 Gesamt:', erg.S5 ? 'ok' : 'FAIL');
  });
  await ctx.close();
  // S6 Speicher voll
  ({ ctx, p } = await neueSeite(b)); await p.goto(A.url);
  await schritt('S6', async () => {
    await A.kunde(p, 'Voll Kunde');
    const vorherText = await p.innerText('body');
    await p.evaluate(() => { const s = 'x'.repeat(100000); let i = 0; try { for (;;) localStorage.setItem('__junk' + i++, s); } catch (e) {} let k = 1000; try { for (;;) localStorage.setItem('__fein' + i++, 'x'.repeat(k)); } catch (e) {} window.__junk = i; });
    console.log('S6 Füllschlüssel:', await p.evaluate(() => window.__junk));
    await A.auftrag(p, 'Im vollen Speicher');
    const nachherText = await p.innerText('body');
    const warnung = /speicher|voll|nicht gespeichert|konnte nicht|fehler/i.test(nachherText.replace(vorherText, ''));
    await p.evaluate(() => { for (const k of Object.keys(localStorage)) if (k.startsWith('__')) localStorage.removeItem(k); });
    await p.reload(); await p.waitForTimeout(300);
    const da = (await p.innerText('body')).includes('Im vollen Speicher');
    fall('S6', da || warnung, `nach Neuladen vorhanden: ${da}, Warnung gezeigt: ${warnung}`);
  });
  await ctx.close();
  // S7 zwei Tabs
  ({ ctx, p } = await neueSeite(b)); await p.goto(A.url);
  await schritt('S7', async () => {
    await A.kunde(p, 'Tab Kunde');
    const q = await ctx.newPage(); q.on('dialog', d => d.accept().catch(() => {})); await q.goto(A.url); await q.waitForTimeout(300);
    await A.auftrag(q, 'B1'); await p.waitForTimeout(300); await A.auftrag(p, 'A1');
    await p.reload(); await p.waitForTimeout(300); await A.suche(p, ''); const t = await p.innerText('body');
    fall('S7', t.includes('A1') && t.includes('B1'), `A1 ${t.includes('A1')}, B1 ${t.includes('B1')}`);
  });
  await ctx.close();
  // S8 Mitternacht Europe/Berlin
  ({ ctx, p } = await neueSeite(b, { timezoneId: 'Europe/Berlin' }));
  await schritt('S8', async () => {
    await p.clock.setFixedTime(new Date('2027-01-01T00:30:00+01:00'));
    await p.goto(A.url); await A.kunde(p, 'Neujahr Kunde'); await A.auftrag(p, 'Neujahr');
    const csv = (await A.csv(p)).toString('utf8');
    fall('S8', !/31\.12\.2026|2026-12-31/.test(csv), 'Export: ' + JSON.stringify(csv.split(/\r?\n/)[1] || ''));
  });
  console.log('ERGEBNIS:', Object.entries(erg).map(([k, v]) => `${k}=${v ? 'ok' : 'FAIL'}`).join(' '));
  await b.close();
})().catch(e => { console.log('ABBRUCH', e.message); process.exit(1); });
