// P1 Browser-Werkzeug: Testdatei T1 über das Datei-Feld laden, sichtbaren Text prüfen.
const { chromium } = require('/pw/node_modules/playwright-core');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('file:///work/' + process.argv[2]);
  await p.setInputFiles('input[type=file]', '/tests/p1_t1.csv');
  await p.waitForTimeout(800);
  const t = (await p.innerText('body')).replace(/\s+/g, ' ');
  const has = s => t.includes(s);
  console.log('Skriptfehler:', errs.length ? errs.join(' | ') : 'keine');
  console.log('Anna 32,50:', has('32,50') || has('32:30'), '| Ben 20,75:', has('20,75') || has('20:45'),
    '| Ü 5,25:', has('5,25') || has('5:15'), '| WE 6,00:', has('6,00') || has('6:00'), '| 30.02. gemeldet:', has('30.02.2026'));
  await b.close();
})();
