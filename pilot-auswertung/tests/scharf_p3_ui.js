// Scharfe Abnahme P3, S8 in der Oberfläche. Aufruf: node scharf_p3_ui.js '<json-konfig>'
// Konfig: {datei, q, einheit, ls, k, erg}  (CSS-Selektoren; ls = Wert der Option l/s)
const { chromium } = require('/pw/node_modules/playwright-core');
const c = JSON.parse(process.argv[2]);
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--lang=de-DE'] });
  const p = await (await b.newContext({ locale: 'de-DE' })).newPage();
  await p.goto('file:///work/' + c.datei); await p.waitForTimeout(400);
  const setze = async (sel, text) => { await p.click(sel, { clickCount: 3 }); await p.keyboard.press('Control+A'); await p.keyboard.press('Backspace'); await p.keyboard.type(text); await p.waitForTimeout(300); };
  const mbar = async () => {
    const t = (await p.innerText(c.erg)).replace(/\s+/g, ' ');
    const m = t.match(/([\d.,]+)\s*mbar/);
    return { mbar: m ? m[1] : null, text: t.slice(0, 160) };
  };
  await setze(c.k, '0.05'); await setze(c.q, '10');
  const a = await mbar(); console.log('10 m³/h, k=0.05 :', a.mbar);
  await setze(c.k, '0,05'); const komma = await mbar(); console.log('k=0,05 (Komma)  :', komma.mbar, '|', komma.text.slice(0, 80));
  await setze(c.k, '0.05');
  if (c.einheit) { await p.selectOption(c.einheit, c.ls); await setze(c.q, '2.7777778'); const ls = await mbar(); console.log('2,7777778 l/s   :', ls.mbar); await p.selectOption(c.einheit, { index: 0 }); }
  await setze(c.q, '1.000'); const t = await mbar(); console.log('Q=1.000 m³/h    :', t.mbar, '|', t.text.slice(0, 120));
  await setze(c.q, '1'); const eins = await mbar(); console.log('Q=1 m³/h (Vergl.):', eins.mbar);
  await b.close();
})();
