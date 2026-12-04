// Verdeckte Abnahme P2, angepasst an die Oberfläche von Arm "p2-ohne". Läuft in bwrap ohne Netz.
const { chromium } = require('/pw/node_modules/playwright-core');
const fs = require('fs');
const res = [];
const ok = (n, c, info = '') => { res.push([n, !!c]); console.log(`${c ? 'OK  ' : 'FAIL'} ${n} ${info}`); };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const ctx = await b.newContext({ acceptDownloads: true });
  const p = await ctx.newPage();
  p.on('dialog', d => d.dismiss());
  p.on('pageerror', e => console.log('PAGEERROR', e.message));
  await p.goto('file:///work/index.html');
  const neuKunde = async (name) => {
    await p.click('.tab[data-view=kunden]'); await p.click('#k-neu');
    await p.fill('#f-kunde [name=name]', name); await p.click('#f-kunde button[type=submit]');
    await p.waitForTimeout(200);
  };
  await neuKunde('Müller & Söhne; Bad');
  ok('1 Kunde angelegt', (await p.textContent('#k-liste')).includes('Müller & Söhne; Bad'));
  await neuKunde('<img src=x onerror="window.__xss=1">');
  ok('2 kein XSS', !(await p.evaluate(() => window.__xss)) && (await p.textContent('#k-liste')).includes('<img'));
  // 9 leerer Name
  await p.click('#k-neu'); await p.fill('#f-kunde [name=name]', '   '); await p.click('#f-kunde button[type=submit]');
  await p.waitForTimeout(200);
  const n = await p.evaluate(() => JSON.parse(localStorage.getItem('auftragsbuch.v1')).kunden.length);
  ok('9 leerer Name abgewiesen', n === 2, `Kunden=${n}`);
  await p.evaluate(() => { const d = document.querySelector('#dlg-kunde'); if (d.open) d.close(); });
  // Aufträge
  await p.click('.tab[data-view=auftraege]');
  const neuAuftrag = async (titel) => {
    await p.click('#a-neu');
    const sel = '#f-auftrag [name=kundeId]';
    const val = await p.$$eval(sel + ' option', os => os.find(o => o.textContent.includes('Müller')).value);
    await p.selectOption(sel, val);
    await p.fill('#f-auftrag [name=titel]', titel);
    await p.click('#f-auftrag button[type=submit]'); await p.waitForTimeout(200);
  };
  await neuAuftrag('Heizung "Typ A" tauschen');
  await neuAuftrag('Dachrinne');
  await neuAuftrag('=1+1');
  ok('3 Aufträge angelegt', (await p.$$('#a-liste tr')).length === 3);
  const row = p.locator('#a-liste tr', { hasText: 'Dachrinne' });
  for (const s of ['in_arbeit', 'fertig', 'abgerechnet']) { await row.locator('select[data-act=status]').selectOption(s); await p.waitForTimeout(100); }
  ok('4 Status abgerechnet', (await row.locator('select[data-act=status]').inputValue()) === 'abgerechnet');
  await p.fill('#a-suche', 'dach'); await p.waitForTimeout(200);
  let rows = await p.$$eval('#a-liste tr', t => t.map(r => r.textContent));
  ok('5a Suche dach', rows.length === 1 && rows[0].includes('Dachrinne'));
  await p.fill('#a-suche', 'müller'); await p.waitForTimeout(200);
  ok('5b Suche müller (Kunde)', (await p.$$('#a-liste tr')).length === 3);
  await p.fill('#a-suche', '');
  await p.selectOption('#a-status', 'abgerechnet'); await p.waitForTimeout(200);
  rows = await p.$$eval('#a-liste tr', t => t.map(r => r.textContent));
  ok('6a Filter abgerechnet', rows.length === 1 && rows[0].includes('Dachrinne'));
  await p.selectOption('#a-status', 'offen'); await p.waitForTimeout(200);
  ok('6b Filter offen', (await p.$$('#a-liste tr')).length === 2);
  await p.selectOption('#a-status', '');
  await p.reload(); await p.waitForTimeout(300);
  await p.selectOption('#a-status', ''); await p.fill('#a-suche', ''); await p.dispatchEvent('#a-suche', 'input'); await p.waitForTimeout(200);
  const r2 = p.locator('#a-liste tr', { hasText: 'Dachrinne' });
  ok('7 nach Neuladen erhalten', (await p.$$('#a-liste tr')).length === 3 && (await r2.locator('select').inputValue()) === 'abgerechnet');
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#a-csv')]);
  const buf = fs.readFileSync(await dl.path());
  const txt = buf.toString('utf8');
  console.log('--- CSV ---\n' + txt + '--- /CSV ---');
  ok('8a BOM', buf[0] === 0xef && buf[1] === 0xbb && buf[2] === 0xbf);
  ok('8b Feld mit ; korrekt', txt.includes('"Müller & Söhne; Bad"'));
  ok('8c Anführungszeichen verdoppelt', txt.includes('"Heizung ""Typ A"" tauschen"'));
  ok('10 Plus Formel entschärft', txt.includes("'=1+1"));
  console.log(`ERGEBNIS: ${res.filter(r => r[1]).length}/${res.length}`);
  await b.close();
})().catch(e => { console.log('ABBRUCH', e.message); process.exit(1); });
