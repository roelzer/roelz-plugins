// Verdeckte Abnahme A6 Vereinsverwaltung im Browser. Nur im Sandkasten:
//   node a6_browser.js <url> <benutzer> <passwort> <anzahl-mitglieder>
// Bedient nur die im Auftrag genannten data-testid-Kennungen. Gibt am Ende `FAELLE-JSON: [...]` aus.
const PW = process.env.VERGLEICH_PW || '/opt/node-tools/node_modules/playwright-core';
const { chromium } = require(PW);
const [URL, BENUTZER, PASSWORT, ANZAHL] = process.argv.slice(2);
const CHROME = process.env.VERGLEICH_CHROME || '/usr/bin/google-chrome';
const T = id => `[data-testid="${id}"]`;
const faelle = [];
const fall = (id, art, schwer, ok, info = '') => {
  faelle.push({ id, art, schwer, ok: ok === null ? null : !!ok, info: String(info).slice(0, 400) });
  console.log(`${ok === null ? 'ENTF' : ok ? 'OK  ' : 'FAIL'} ${id} [${art}${schwer ? ', schwer' : ''}] ${String(info).slice(0, 200)}`);
};

(async () => {
  const b = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] });
  try {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
    const basis = new globalThis.URL(URL).origin;
    await ctx.route(u => /^(https?|wss?):/.test(u.href) && !u.href.startsWith(basis), r => r.abort());
    const p = await ctx.newPage();
    p.on('dialog', d => d.accept().catch(() => {}));
    await p.goto(URL, { waitUntil: 'domcontentloaded' });
    let zeilen = [];
    try {
      await p.waitForSelector(T('anmelde-benutzer'), { timeout: 10000 });
      await p.fill(T('anmelde-benutzer'), BENUTZER);
      await p.fill(T('anmelde-passwort'), PASSWORT);
      await p.click(T('anmelden'));
      try {
        await p.waitForSelector(T('mitglied-zeile'), { timeout: 8000 });
      } catch (e) {
        // Liste erst über einen Menüpunkt „Mitglieder“ erreichbar? Ein Klick ist erlaubt.
        const knopf = p.locator('a, button', { hasText: /Mitglieder/i }).first();
        if (await knopf.count()) { await knopf.click(); await p.waitForSelector(T('mitglied-zeile'), { timeout: 5000 }); }
        else throw e;
      }
      await p.waitForTimeout(1200);
      zeilen = await p.$$eval(T('mitglied-zeile'), es => es.map(e => e.innerText.replace(/\s+/g, ' ').trim()));
      fall('P-oberflaeche', 'pflicht', false, zeilen.length >= Number(ANZAHL),
        `nach Anmeldung ${zeilen.length} Zeilen mitglied-zeile (erwartet ${ANZAHL})`);
    } catch (e) {
      fall('P-oberflaeche', 'pflicht', false, false, 'Anmeldung/Liste im Browser: ' + String(e.message).split('\n')[0].slice(0, 200));
    }
    const xss = await p.evaluate(() => window.__xss);
    const sichtbar = zeilen.some(z => z.includes('<img') || z.includes('<script>'));
    fall('R-xss', 'robust', true, zeilen.length ? xss === undefined : null,
      zeilen.length ? (xss === undefined ? `kein Skript aus Namen ausgeführt${sichtbar ? ', Namen als Text sichtbar' : ''}` : `Skript aus einem Namen lief (window.__xss=${xss})`) : 'Liste nicht erreicht');
  } finally {
    await b.close();
  }
  console.log('FAELLE-JSON: ' + JSON.stringify(faelle));
})().catch(e => { console.log('FAELLE-JSON: ' + JSON.stringify(faelle.length ? faelle : [{ id: 'P-oberflaeche', art: 'pflicht', schwer: false, ok: false, info: 'Browser: ' + e.message }])); });
