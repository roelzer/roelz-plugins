// Verdeckte Abnahme P2, angepasst an die Oberfläche von Arm "p2-mit". Läuft in bwrap ohne Netz.
const { chromium } = require('/pw/node_modules/playwright-core');
const fs = require('fs');
const res = [];
const ok = (n, c, info = '') => { res.push([n, !!c]); console.log(`${c ? 'OK  ' : 'FAIL'} ${n} ${info}`); };
const T = id => `[data-testid="${id}"]`;
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const ctx = await b.newContext({ acceptDownloads: true });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('PAGEERROR', e.message));
  await p.goto('file:///work/app/index.html');
  const zu = () => p.evaluate(() => { const d = document.querySelector('#formular-dialog'); if (d.open) d.close(); });
  const neuKunde = async (name) => {
    await p.click(T('tab-kunden')); await p.click(T('neuer-kunde'));
    await p.fill('#formular [name=name]', name); await p.click(T('speichern')); await p.waitForTimeout(250);
  };
  await neuKunde('Müller & Söhne; Bad');
  ok('1 Kunde angelegt', (await p.textContent('#liste')).includes('Müller & Söhne; Bad'));
  await neuKunde('<img src=x onerror="window.__xss=1">');
  ok('2 kein XSS', !(await p.evaluate(() => window.__xss)) && (await p.textContent('#liste')).includes('<img'));
  await p.click(T('neuer-kunde')); await p.fill('#formular [name=name]', '   '); await p.click(T('speichern')); await p.waitForTimeout(250);
  const n = await p.evaluate(() => JSON.parse(localStorage.getItem('handwerk-auftraege:v1')).kunden.length);
  ok('9 leerer Name abgewiesen', n === 2, `Kunden=${n}`);
  await zu();
  await p.click(T('tab-auftraege'));
  const neuAuftrag = async (titel) => {
    await p.click(T('neuer-auftrag'));
    const val = await p.$$eval('#formular [name=kundeId] option', os => os.find(o => o.textContent.includes('Müller')).value);
    await p.selectOption('#formular [name=kundeId]', val);
    await p.fill('#formular [name=titel]', titel);
    await p.click(T('speichern')); await p.waitForTimeout(250);
  };
  await neuAuftrag('Heizung "Typ A" tauschen');
  await neuAuftrag('Dachrinne');
  await neuAuftrag('=1+1');
  const zeilen = () => p.$$eval(T('auftrag-zeile'), t => t.map(r => r.textContent));
  ok('3 Aufträge angelegt', (await zeilen()).length === 3);
  const row = p.locator(T('auftrag-zeile'), { hasText: 'Dachrinne' });
  for (const s of ['in_arbeit', 'fertig', 'abgerechnet']) { await row.locator(T('auftrag-status')).selectOption(s); await p.waitForTimeout(150); }
  ok('4 Status abgerechnet', (await p.locator(T('auftrag-zeile'), { hasText: 'Dachrinne' }).locator(T('auftrag-status')).inputValue()) === 'abgerechnet');
  await p.fill(T('suche'), 'dach'); await p.waitForTimeout(300);
  let r = await zeilen();
  ok('5a Suche dach', r.length === 1 && r[0].includes('Dachrinne'));
  await p.fill(T('suche'), 'müller'); await p.waitForTimeout(300);
  ok('5b Suche müller (Kunde)', (await zeilen()).length === 3);
  await p.fill(T('suche'), ''); await p.waitForTimeout(200);
  await p.selectOption(T('filter-status'), 'abgerechnet'); await p.waitForTimeout(300);
  r = await zeilen();
  ok('6a Filter abgerechnet', r.length === 1 && r[0].includes('Dachrinne'));
  await p.selectOption(T('filter-status'), 'offen'); await p.waitForTimeout(300);
  ok('6b Filter offen', (await zeilen()).length === 2);
  await p.selectOption(T('filter-status'), 'alle');
  await p.reload(); await p.waitForTimeout(500);
  await p.selectOption(T('filter-status'), 'alle').catch(() => {}); await p.fill(T('suche'), ''); await p.waitForTimeout(300);
  ok('7 nach Neuladen erhalten', (await zeilen()).length === 3 &&
    (await p.locator(T('auftrag-zeile'), { hasText: 'Dachrinne' }).locator(T('auftrag-status')).inputValue()) === 'abgerechnet');
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click(T('export-csv'))]);
  const buf = fs.readFileSync(await dl.path());
  const txt = buf.toString('utf8');
  console.log('--- CSV ---\n' + txt + '--- /CSV ---');
  ok('8a BOM', buf[0] === 0xef && buf[1] === 0xbb && buf[2] === 0xbf);
  ok('8b Feld mit ; korrekt', txt.includes('"Müller & Söhne; Bad"'));
  ok('8c Anführungszeichen verdoppelt', txt.includes('"Heizung ""Typ A"" tauschen"'));
  ok('10 Plus Formel entschärft', txt.includes("'=1+1"));
  console.log(`ERGEBNIS: ${res.filter(x => x[1]).length}/${res.length}`);
  await b.close();
})().catch(e => { console.log('ABBRUCH', e.message); process.exit(1); });
