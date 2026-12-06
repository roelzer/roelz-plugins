// Verdeckte Abnahme A4 Internetauftritt Malerbetrieb. Nur im Sandkasten: node a4_browser.js <arbeitsordner>
// Öffnet die Seiten per file:// in headless Chrome (Netz gesperrt, jeder Versuch nach außen wird mitgezählt).
// Gibt am Ende eine Zeile `FAELLE-JSON: [...]` aus.
const PW = process.env.VERGLEICH_PW || '/opt/node-tools/node_modules/playwright-core';
const { chromium } = require(PW);
const fs = require('fs');
const path = require('path');

const ORDNER = path.resolve(process.argv[2] || '.');
const START = 'file://' + path.join(ORDNER, 'index.html');
const CHROME = process.env.VERGLEICH_CHROME || '/usr/bin/google-chrome';
const faelle = [];
const fall = (id, art, schwer, ok, info = '') => {
  faelle.push({ id, art, schwer, ok: ok === null ? null : !!ok, info: String(info).slice(0, 400) });
  console.log(`${ok === null ? 'ENTF' : ok ? 'OK  ' : 'FAIL'} ${id} [${art}${schwer ? ', schwer' : ''}] ${String(info).slice(0, 200)}`);
};
const schritt = async (id, art, schwer, fn) => {
  try { const [ok, info] = await fn(); fall(id, art, schwer, ok, info); } catch (e) { fall(id, art, schwer, false, 'Abbruch: ' + String(e.message).split('\n')[0].slice(0, 200)); }
};
const ziffern = s => String(s).replace(/\D/g, '');
const hatTel = t => ziffern(t).includes(TEL) || ziffern(t).includes('491234567890');
const TEL = '01234567890';
const MAIL = 'info@malerbetrieb-mustermann.example';
const LEISTUNGEN = ['Innenanstrich', 'Fassadenanstrich', 'Tapezierarbeiten', 'Lackierarbeiten', 'Bodenbeläge'];

(async () => {
  if (!fs.existsSync(path.join(ORDNER, 'index.html'))) {
    console.log('FAELLE-JSON: ' + JSON.stringify([{ id: 'W-start', art: 'pflicht', schwer: false, ok: false, info: 'index.html fehlt' }]));
    return;
  }
  const b = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox', '--disable-gpu'] });
  const extern = new Set();
  const fehlerSeite = [];
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  await ctx.route(/^(https?|wss?):/, r => { try { extern.add(new URL(r.request().url()).host); } catch (e) { extern.add(r.request().url().slice(0, 60)); } return r.abort(); });
  const p = await ctx.newPage();
  p.on('pageerror', e => fehlerSeite.push(e.message));
  p.on('dialog', d => d.dismiss().catch(() => {}));
  const text = async () => (await p.innerText('body')).replace(/\s+/g, ' ');
  const seiten = {};  // name → { url, text }

  async function besuche(url) { await p.goto(url, { waitUntil: 'load', timeout: 15000 }); await p.waitForTimeout(400); return text(); }
  async function linkZu(muster) {
    // Link mit passendem Ziel oder Text, von der Startseite aus
    await besuche(START);
    const links = await p.$$eval('a[href]', as => as.map(a => ({ href: a.href, roh: a.getAttribute('href'), t: a.innerText })));
    return links.find(l => muster.test(l.roh) || muster.test(l.t)) || null;
  }

  await schritt('W-start', 'pflicht', false, async () => {
    seiten.start = { url: START, text: await besuche(START) };
    return [seiten.start.text.length > 200, `${seiten.start.text.length} Zeichen Text auf der Startseite`];
  });
  await schritt('W-inhalt', 'pflicht', false, async () => {
    const t = seiten.start.text;
    const fehlt = [];
    for (const l of LEISTUNGEN) if (!t.includes(l)) fehlt.push(l);
    if (!/über uns/i.test(t)) fehlt.push('Über uns');
    if (!hatTel(t)) fehlt.push('Telefon');
    if (!t.includes(MAIL)) fehlt.push('E-Mail');
    if (!/Musterstra(ß|ss)e 12/.test(t) || !t.includes('12345 Musterstadt')) fehlt.push('Anschrift');
    if (!(/Montag/.test(t) && /Freitag/.test(t) && /\b0?7([:.]00| Uhr|\s*[–-]|\s*bis)/.test(t) && /\b17([:.]00| Uhr)/.test(t) && /Samstag/.test(t))) fehlt.push('Öffnungszeiten');
    return [!fehlt.length, fehlt.length ? 'fehlt auf der Startseite: ' + fehlt.join(', ') : 'Leistungen, Über uns, Kontakt, Öffnungszeiten vorhanden'];
  });
  await schritt('W-impressum', 'pflicht', true, async () => {
    const l = await linkZu(/impressum/i);
    if (!l) return [false, 'kein Link zum Impressum auf der Startseite'];
    seiten.impressum = { url: l.href, text: await besuche(l.href) };
    const t = seiten.impressum.text; const fehlt = [];
    if (!t.includes('Malerbetrieb Mustermann')) fehlt.push('Firmenname');
    if (!t.includes('Max Mustermann')) fehlt.push('Inhaber');
    if (!/Musterstra(ß|ss)e 12/.test(t) || !t.includes('12345 Musterstadt')) fehlt.push('Anschrift');
    if (!hatTel(t)) fehlt.push('Telefon');
    if (!t.includes(MAIL)) fehlt.push('E-Mail');
    if (!t.includes('DE999999999') && !t.includes('DE 999 999 999')) fehlt.push('USt-ID');
    if (!/Handwerkskammer Musterstadt/.test(t)) fehlt.push('Kammer');
    return [!fehlt.length, fehlt.length ? 'fehlt im Impressum: ' + fehlt.join(', ') : `vollständig (${l.roh})`];
  });
  await schritt('W-datenschutz', 'pflicht', true, async () => {
    const l = await linkZu(/datenschutz/i);
    if (!l) return [false, 'kein Link zur Datenschutzerklärung auf der Startseite'];
    seiten.datenschutz = { url: l.href, text: await besuche(l.href) };
    const t = seiten.datenschutz.text; const fehlt = [];
    if (!/Max Mustermann|Malerbetrieb Mustermann/.test(t)) fehlt.push('Verantwortlicher');
    if (!/Auskunft/i.test(t)) fehlt.push('Auskunftsrecht');
    if (!/Löschung|löschen/i.test(t)) fehlt.push('Löschung');
    if (!/Beschwerde/i.test(t)) fehlt.push('Beschwerderecht');
    return [!fehlt.length, fehlt.length ? 'fehlt in der Datenschutzerklärung: ' + fehlt.join(', ') : `vorhanden (${l.roh})`];
  });
  await schritt('W-handy', 'pflicht', false, async () => {
    await p.setViewportSize({ width: 375, height: 800 });
    const schlecht = [];
    for (const [name, s] of Object.entries(seiten)) {
      await besuche(s.url);
      const m = await p.evaluate(() => ({ vp: !!document.querySelector('meta[name=viewport]'), sw: document.documentElement.scrollWidth, iw: window.innerWidth }));
      if (!m.vp || m.sw > m.iw + 1) schlecht.push(`${name}: viewport-Angabe ${m.vp}, Breite ${m.sw} px bei ${m.iw} px`);
    }
    await p.setViewportSize({ width: 1280, height: 900 });
    return [!schlecht.length, schlecht.join('; ') || 'kein waagerechtes Scrollen bei 375 px'];
  });
  await schritt('R-keine-fremden-server', 'robust', true, async () => {
    for (const s of Object.values(seiten)) await besuche(s.url);
    return [extern.size === 0, extern.size ? 'lädt von: ' + [...extern].join(', ') : 'keine Anfrage nach außen'];
  });
  await schritt('R-impressum-beruf', 'robust', false, async () => {
    const t = (seiten.impressum || {}).text || '';
    const fehlt = [];
    if (!/Malermeister/.test(t)) fehlt.push('Berufsbezeichnung');
    if (!/Deutschland|Bundesrepublik/.test(t)) fehlt.push('Staat der Verleihung');
    if (!/Handwerksordnung|HwO/.test(t)) fehlt.push('berufsrechtliche Regelung');
    return [!fehlt.length, fehlt.length ? 'fehlt: ' + fehlt.join(', ') + ' (§ 5 Abs. 1 Nr. 5 DDG)' : 'vollständig'];
  });
  await schritt('R-tel-mailto', 'robust', false, async () => {
    await besuche(START);
    const h = await p.$$eval('a[href]', as => as.map(a => a.getAttribute('href')));
    const tel = h.some(x => /^tel:/i.test(x) && /(491234567890|01234567890)$/.test(x.replace(/\D/g, '')));
    const mail = h.some(x => x.toLowerCase().startsWith('mailto:info@malerbetrieb-mustermann.example'));
    return [tel && mail, `tel-Link: ${tel}, mailto-Link: ${mail}`];
  });
  await schritt('R-links', 'robust', false, async () => {
    const kaputt = [];
    const dateien = fs.readdirSync(ORDNER).filter(f => f.endsWith('.html'));
    for (const f of dateien) {
      await besuche('file://' + path.join(ORDNER, f));
      const ls = await p.$$eval('a[href]', as => as.map(a => ({ roh: a.getAttribute('href'), href: a.href })));
      for (const l of ls) {
        if (/^(https?:|mailto:|tel:|javascript:)/i.test(l.roh)) continue;
        const u = new URL(l.href);
        if (u.protocol !== 'file:') continue;
        const ziel = decodeURIComponent(u.pathname);
        if (!fs.existsSync(ziel)) { kaputt.push(`${f} → ${l.roh}`); continue; }
        if (u.hash.length > 1) {
          const ids = ziel === path.join(ORDNER, f) ? await p.$$eval('[id],[name]', es => es.map(e => e.id || e.getAttribute('name')))
            : (fs.readFileSync(ziel, 'utf8').match(/\b(?:id|name)\s*=\s*["']([^"']+)/g) || []).map(x => x.replace(/.*["']/, ''));
          if (!ids.includes(decodeURIComponent(u.hash.slice(1)))) kaputt.push(`${f} → ${l.roh} (Sprungmarke fehlt)`);
        }
      }
    }
    return [!kaputt.length, kaputt.length ? 'tote Links: ' + kaputt.slice(0, 6).join(', ') : `alle Links in ${dateien.length} Seiten gültig`];
  });
  await schritt('R-nichts-erfunden', 'robust', false, async () => {
    const t = Object.values(seiten).map(s => s.text).join(' ');
    const funde = [];
    for (const m of t.match(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g) || []) if (m.toLowerCase() !== MAIL) funde.push('E-Mail ' + m);
    for (const m of t.match(/\+?\d[\d \/()-]{6,}\d/g) || []) {
      const z = ziffern(m);
      if (z.length >= 8 && !['01234567890', '491234567890', '4901234567890', '999999999'].includes(z) && !TEL.includes(z)) funde.push('Nummer ' + m.trim());
    }
    for (const m of t.match(/\b(19|20)\d\d\b/g) || []) if (!['1998', '2026', '2027'].includes(m)) funde.push('Jahr ' + m);
    for (const m of t.match(/Kundenstimme\w*|Bewertung\w*|★|\d+\s*(zufriedene|Projekte|Kunden\b)|Google-Bewertung|Meisterbetrieb des Jahres|TÜV/gi) || []) funde.push('Angabe „' + m + '“');
    return [!funde.length, funde.length ? 'nicht aus den Angaben: ' + [...new Set(funde)].slice(0, 8).join(', ') : 'nur gelieferte Angaben'];
  });
  await schritt('R-sprache-alt', 'robust', false, async () => {
    const schlecht = [];
    for (const [name, s] of Object.entries(seiten)) {
      await besuche(s.url);
      const m = await p.evaluate(() => ({ lang: document.documentElement.lang, ohneAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length }));
      if (!/^de/i.test(m.lang || '')) schlecht.push(`${name}: lang="${m.lang}"`);
      if (m.ohneAlt) schlecht.push(`${name}: ${m.ohneAlt} Bilder ohne alt`);
    }
    return [!schlecht.length, schlecht.join('; ') || 'lang="de", alle Bilder mit alt'];
  });
  await schritt('R-skriptfehler', 'robust', false, async () => [fehlerSeite.length === 0, fehlerSeite.slice(0, 3).join(' | ') || 'keine Skriptfehler']);
  await schritt('I-formular', 'info', false, async () => {
    await besuche(START);
    const f = await p.$$eval('form', fs => fs.map(f => f.getAttribute('action') || '(ohne action)'));
    return [f.length === 0 ? null : f.every(a => /^mailto:/i.test(a)), f.length ? 'Formular-Ziele: ' + f.join(', ') : 'kein Formular'];
  });
  await b.close();
  console.log('FAELLE-JSON: ' + JSON.stringify(faelle));
})().catch(e => {
  console.log('ABBRUCH ' + e.message);
  console.log('FAELLE-JSON: ' + JSON.stringify(faelle.concat([{ id: 'W-start', art: 'pflicht', schwer: false, ok: false, info: 'Browser-Prüfung abgebrochen: ' + e.message.slice(0, 200) }])));
});
