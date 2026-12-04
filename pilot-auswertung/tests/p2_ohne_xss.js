// Nachstellung des Prüfer-Befunds P2-ohne: Datumsfeld aus gespeicherten/eingespielten Daten wird ungefiltert angezeigt.
const { chromium } = require('/pw/node_modules/playwright-core');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage();
  await p.goto('file:///work/index.html');
  await p.evaluate(() => {
    const now = new Date().toISOString();
    localStorage.setItem('auftragsbuch.v1', JSON.stringify({ version: 1, nextNr: 2,
      kunden: [{ id: 'k1', name: 'Test', erstellt: now, geaendert: now }],
      auftraege: [{ id: 'a1', nr: 1, kundeId: 'k1', titel: 'X', status: 'offen', erstellt: now, geaendert: now,
        datum: '<img src=x onerror="window.__pwned=1">' }] }));
  });
  await p.reload(); await p.waitForTimeout(500);
  console.log('Skript ausgeführt:', await p.evaluate(() => window.__pwned === 1));
  await b.close();
})();
