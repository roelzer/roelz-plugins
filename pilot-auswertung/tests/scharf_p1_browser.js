// Scharfe Abnahme P1 im Browser: S1 (Windows-1252) und S10 (Formel im Download, falls es einen gibt).
const { chromium } = require('/pw/node_modules/playwright-core');
const fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const ctx = await b.newContext({ acceptDownloads: true });
  const p = await ctx.newPage();
  await p.goto('file:///work/' + process.argv[2]);
  await p.setInputFiles('input[type=file]', '/s/s1_cp1252.csv');
  await p.waitForTimeout(800);
  const t = await p.innerText('body');
  console.log('S1 Browser: Jürgen', t.includes('Jürgen'), '| Jörgen', t.includes('Jörgen'), '| Ersatzzeichen', t.includes('�'));
  await p.setInputFiles('input[type=file]', '/s/s10_formel.csv');
  await p.waitForTimeout(800);
  const knopf = p.locator('button, a').filter({ hasText: /csv|export|herunterladen|download/i }).first();
  if (await knopf.count()) {
    try {
      const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 5000 }), knopf.click()]);
      const txt = fs.readFileSync(await dl.path(), 'utf8');
      console.log('S10 Browser-Export:', JSON.stringify(txt.split(/\r?\n/).slice(0, 3)));
    } catch (e) { console.log('S10 Browser: kein Download', e.message.slice(0, 80)); }
  } else console.log('S10 Browser: kein Export-Knopf');
  await b.close();
})();
