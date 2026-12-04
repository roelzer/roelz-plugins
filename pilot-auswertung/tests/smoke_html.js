// Lädt eine HTML-Datei des Arms, meldet Skriptfehler und zeigt den sichtbaren Text (gekürzt).
const { chromium } = require('/pw/node_modules/playwright-core');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await p.goto('file:///work/' + process.argv[2]);
  await p.waitForTimeout(800);
  const txt = (await p.innerText('body')).replace(/\s+/g, ' ');
  console.log('FEHLER:', errs.length ? errs.join(' | ') : 'keine');
  console.log('TEXT:', txt.slice(0, 900));
  await b.close();
})();
