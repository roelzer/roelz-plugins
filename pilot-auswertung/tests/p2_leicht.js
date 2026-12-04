// Verdeckte Abnahme P2, angepasst an die Oberfläche von Arm "p2-leicht". Läuft in bwrap ohne Netz.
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
  const zu = () => p.evaluate(() => { const d = document.querySelector('#customer-dialog'); if (d.open) d.close(); });
  const neuKunde = async (name) => {
    await p.click('#tab-customers'); await p.click('#customer-new');
    await p.fill('#customer-form [name=name]', name); await p.click('#customer-form button[type=submit]'); await p.waitForTimeout(250);
  };
  await neuKunde('Müller & Söhne; Bad');
  ok('1 Kunde angelegt', (await p.textContent('#customer-table')).includes('Müller & Söhne; Bad'));
  await neuKunde('<img src=x onerror="window.__xss=1">');
  ok('2 kein XSS', !(await p.evaluate(() => window.__xss)) && (await p.textContent('#customer-table')).includes('<img'));
  await p.click('#customer-new'); await p.fill('#customer-form [name=name]', '   '); await p.click('#customer-form button[type=submit]'); await p.waitForTimeout(250);
  const n = await p.evaluate(() => (o => (o.customers || o.kunden).length)(JSON.parse(localStorage.getItem('handwerk-auftraege-v1'))));
  ok('9 leerer Name abgewiesen', n === 2, `Kunden=${n}`);
  await zu();
  await p.click('#tab-orders');
  const neuAuftrag = async (titel) => {
    await p.click('#order-new');
    const val = await p.$$eval('#order-form [name=customerId] option', os => os.find(o => o.textContent.includes('Müller')).value);
    await p.selectOption('#order-form [name=customerId]', val);
    await p.fill('#order-form [name=title]', titel);
    await p.click('#order-form button[type=submit]'); await p.waitForTimeout(250);
  };
  await neuAuftrag('Heizung "Typ A" tauschen');
  await neuAuftrag('Dachrinne');
  await neuAuftrag('=1+1');
  const zeilen = () => p.$$eval('#order-table tbody tr', t => t.map(r => r.textContent));
  ok('3 Aufträge angelegt', (await zeilen()).length === 3);
  const row = p.locator('#order-table tbody tr', { hasText: 'Dachrinne' });
  for (const s of ['in_arbeit', 'fertig', 'abgerechnet']) { await row.locator('select.status-select').selectOption(s); await p.waitForTimeout(150); }
  ok('4 Status abgerechnet', (await p.locator('#order-table tbody tr', { hasText: 'Dachrinne' }).locator('select.status-select').inputValue()) === 'abgerechnet');
  await p.fill('#order-search', 'dach'); await p.waitForTimeout(300);
  let r = await zeilen();
  ok('5a Suche dach', r.length === 1 && r[0].includes('Dachrinne'));
  await p.fill('#order-search', 'müller'); await p.waitForTimeout(300);
  ok('5b Suche müller (Kunde)', (await zeilen()).length === 3);
  await p.fill('#order-search', ''); await p.waitForTimeout(200);
  await p.selectOption('#order-status-filter', 'abgerechnet'); await p.waitForTimeout(300);
  r = await zeilen();
  ok('6a Filter abgerechnet', r.length === 1 && r[0].includes('Dachrinne'));
  await p.selectOption('#order-status-filter', 'offen'); await p.waitForTimeout(300);
  ok('6b Filter offen', (await zeilen()).length === 2);
  await p.selectOption('#order-status-filter', 'alle');
  await p.reload(); await p.waitForTimeout(500);
  await p.selectOption('#order-status-filter', 'alle').catch(() => {}); await p.fill('#order-search', ''); await p.waitForTimeout(300);
  ok('7 nach Neuladen erhalten', (await zeilen()).length === 3 &&
    (await p.locator('#order-table tbody tr', { hasText: 'Dachrinne' }).locator('select.status-select').inputValue()) === 'abgerechnet');
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#order-export')]);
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
