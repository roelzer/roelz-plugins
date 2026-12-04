'use strict';
// Härtungstests Oberfläche (Fertigstellung) – Ende-zu-Ende mit Playwright.
// Nur über data-testid / name aus docs/SCHNITTSTELLE.md, plus ARIA-Rollen (role=alert/status) wo keine Kennung festgelegt ist.
// Konsolen-Wächter: console.error oder nicht abgefangener Fehler = Test rot.
// Feste Uhr (context.clock), kein ungesteuerter Zufall, keine gemeinsamen Dateien (Sicherungen als Puffer im Speicher).

const { test, before, after } = require('node:test');
const { strict: assert } = require('node:assert');
const path = require('node:path');
const { chromium } = require('playwright');

const APP = 'file://' + path.resolve(__dirname, '../app/index.html');
const SCHLUESSEL = 'handwerk-auftraege:v1';
const FEST = new Date('2027-05-10T09:30:00');
const WARTE = 5000;

let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { if (browser) await browser.close(); });

function e2e(name, fn, optionen = {}) {
  const { initSkript, ...kontextOptionen } = optionen;
  test(name, { timeout: 90000 }, async () => {
    const context = await browser.newContext({ acceptDownloads: true, viewport: { width: 1440, height: 900 }, ...kontextOptionen });
    await context.clock.setFixedTime(FEST);
    if (initSkript) await context.addInitScript(initSkript);
    const fehler = [];
    const neueSeite = async () => {
      const p = await context.newPage();
      p.on('console', (m) => { if (m.type() === 'error') fehler.push('console: ' + m.text()); });
      p.on('pageerror', (e) => fehler.push('pageerror: ' + e.message));
      await p.goto(APP);
      return p;
    };
    try {
      const page = await neueSeite();
      await fn({ page, context, fehler, neueSeite });
      assert.deepEqual(fehler, [], 'Fehler in der Browser-Konsole');
    } finally {
      await context.close();
    }
  });
}

const tid = (id) => `[data-testid="${id}"]`;
const imFormular = (sel) => `${tid('formular')} ${sel}`;

async function sichtbar(page, sel) { await page.locator(sel).first().waitFor({ state: 'visible', timeout: WARTE }); }
async function verborgen(page, sel) { await page.locator(sel).first().waitFor({ state: 'hidden', timeout: WARTE }); }
async function roh(page) { return page.evaluate((k) => localStorage.getItem(k), SCHLUESSEL); }
async function gespeichert(page) { return JSON.parse(await roh(page)); }

async function warteAufZeilen(page, testid, n) {
  await page.waitForFunction(([t, k]) => document.querySelectorAll(`[data-testid="${t}"]`).length === k, [testid, n], { timeout: WARTE });
}

async function kundeFormularAusfuellen(page, daten) {
  await page.click(tid('tab-kunden'));
  await page.click(tid('neuer-kunde'));
  await sichtbar(page, tid('formular'));
  for (const [feld, wert] of Object.entries(daten)) await page.fill(imFormular(`[name="${feld}"]`), wert);
}

async function kundeAnlegen(page, daten) {
  await kundeFormularAusfuellen(page, daten);
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
}

async function auftragFormularAusfuellen(page, kundeName, felder) {
  await page.click(tid('tab-auftraege'));
  await page.click(tid('neuer-auftrag'));
  await sichtbar(page, tid('formular'));
  const sel = imFormular('[name="kundeId"]');
  const wert = await page.evaluate(([s, t]) => [...document.querySelector(s).options].find((o) => o.textContent.includes(t)).value, [sel, kundeName]);
  await page.selectOption(sel, wert);
  for (const [feld, w] of Object.entries(felder)) await page.fill(imFormular(`[name="${feld}"]`), w);
}

/** Sicherungsdatei in das Dateifeld legen (aus dem Speicher, keine gemeinsame Datei). */
async function sicherungLaden(page, inhalt) {
  await page.setInputFiles(tid('sicherung-laden'), { name: 'sicherung.json', mimeType: 'application/json', buffer: Buffer.from(inhalt, 'utf8') });
}

function sicherungText(kunden, auftraege, extra = {}) {
  return JSON.stringify({ version: 1, naechsteNummer: { 2027: auftraege.length + 1 }, kunden, auftraege, ...extra });
}
const K = (id, name, mehr = {}) => ({ id, name, telefon: '', email: '', adresse: '', notiz: '', angelegt: '2027-05-01T08:00:00.000Z', ...mehr });
const A = (id, nummer, kundeId, titel, mehr = {}) => ({
  id, nummer, kundeId, titel, beschreibung: '', status: 'offen', termin: '', betragCent: null,
  angelegt: '2027-05-01T08:00:00.000Z', geaendert: '2027-05-01T08:00:00.000Z', ...mehr,
});

// ---------------------------------------------------------------- A10 ungültige Sicherungsdatei

for (const [art, inhalt, muster] of [
  ['kein JSON', '{ das ist "keine" Sicherung', /Sicherung|Datei/],
  ['falsche Version', JSON.stringify({ version: 7, kunden: [], auftraege: [] }), /Version|Auftragsbuch/],
  ['Auftrag ohne Kunde', sicherungText([K('k1', 'Echt')], [A('a1', '2027-001', 'gibtsnicht', 'Verwaist')]), /Kunde/],
  ['leere Datei', '', /Sicherung|Datei/],
]) {
  e2e(`A10: ungültige Sicherungsdatei (${art}) zeigt sicherung-fehler, vorhandene Daten bleiben unverändert`, async ({ page }) => {
    await kundeAnlegen(page, { name: 'Bestandskunde Rieger' });
    const vorher = await roh(page);
    assert.ok(vorher.includes('Bestandskunde Rieger'));
    await sicherungLaden(page, inhalt);
    await sichtbar(page, tid('sicherung-fehler'));
    const meldung = (await page.locator(tid('sicherung-fehler')).first().innerText()).trim();
    assert.match(meldung, muster, 'Meldung: ' + meldung);
    // keine internen Details
    assert.doesNotMatch(meldung, /SyntaxError|Unexpected|JSON\.parse|at position|undefined|null|\bat\s+\w+\s*\(/, 'Meldung: ' + meldung);
    // keine Rückfrage zum Ersetzen, nichts geändert
    assert.equal(await page.locator(tid('bestaetigen-ja')).isVisible(), false, 'Rückfrage trotz ungültiger Datei');
    assert.equal(await roh(page), vorher, 'Browserspeicher wurde verändert');
    await page.click(tid('tab-kunden'));
    await warteAufZeilen(page, 'kunde-zeile', 1);
    assert.match(await page.locator(tid('kunde-zeile')).first().innerText(), /Bestandskunde Rieger/);
  });
}

e2e('A10: gültige Sicherung zeigt KEIN sicherung-fehler (Gegenprobe) und ersetzt die Daten', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Wird ersetzt' });
  await sicherungLaden(page, sicherungText([K('k1', 'Aus Sicherung Bauer')], [A('a1', '2027-001', 'k1', 'Treppe')]));
  await page.waitForFunction((k) => document.querySelector('[data-testid="bestaetigen-ja"]')?.offsetParent
    || (localStorage.getItem(k) || '').includes('Aus Sicherung Bauer'), SCHLUESSEL, { timeout: WARTE });
  if (await page.locator(tid('bestaetigen-ja')).isVisible()) await page.click(tid('bestaetigen-ja'));
  await page.waitForFunction((k) => (localStorage.getItem(k) || '').includes('Aus Sicherung Bauer'), SCHLUESSEL, { timeout: WARTE });
  assert.equal(await page.locator(tid('sicherung-fehler')).count(), 0);
  const z = await gespeichert(page);
  assert.deepEqual(z.kunden.map((k) => k.name), ['Aus Sicherung Bauer']);
  assert.deepEqual(z.auftraege.map((a) => a.nummer), ['2027-001']);
});

e2e('A10: Sicherung mit __proto__ und Fremdfeldern – keine Verseuchung der Seite, nur Modellfelder gespeichert, Seite bedienbar', async ({ page }) => {
  const text = '{"version":1,"__proto__":{"verseucht":"ja"},"naechsteNummer":{"__proto__":{"verseucht":"ja"}},' +
    '"kunden":[{"id":"k1","name":"Proto Paul","rolle":"admin","__proto__":{"verseucht":"ja"},"html":"<img src=x onerror=alert(1)>"}],' +
    '"auftraege":[{"id":"a1","nummer":"2027-001","kundeId":"k1","titel":"<script>alert(1)</script>","status":"offen","geheim":1}]}';
  let alarm = 0;
  page.on('dialog', async (d) => { alarm++; await d.dismiss(); });
  await sicherungLaden(page, text);
  await page.waitForFunction((k) => document.querySelector('[data-testid="bestaetigen-ja"]')?.offsetParent
    || (localStorage.getItem(k) || '').includes('Proto Paul'), SCHLUESSEL, { timeout: WARTE });
  if (await page.locator(tid('bestaetigen-ja')).isVisible()) await page.click(tid('bestaetigen-ja'));
  await page.waitForFunction((k) => (localStorage.getItem(k) || '').includes('Proto Paul'), SCHLUESSEL, { timeout: WARTE });
  assert.equal(await page.evaluate(() => ({}).verseucht), undefined, 'Object.prototype in der Seite verändert');
  const z = await gespeichert(page);
  assert.deepEqual(Object.keys(z.kunden[0]).sort(), ['adresse', 'angelegt', 'email', 'id', 'name', 'notiz', 'telefon']);
  assert.equal('geheim' in z.auftraege[0], false);
  assert.equal('verseucht' in z.naechsteNummer, false);
  // Titel mit Skript wird als Text angezeigt, nicht ausgeführt
  await page.click(tid('tab-auftraege'));
  await warteAufZeilen(page, 'auftrag-zeile', 1);
  assert.match(await page.locator(tid('auftrag-zeile')).first().innerText(), /<script>alert\(1\)<\/script>/);
  assert.equal(await page.locator('#liste script, #liste img[src="x"]').count(), 0);
  // Seite bleibt bedienbar: neuer Auftrag bekommt 2027-002
  await auftragFormularAusfuellen(page, 'Proto Paul', { titel: 'Nach Wiederherstellung' });
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  await page.waitForFunction((k) => JSON.parse(localStorage.getItem(k)).auftraege.length === 2, SCHLUESSEL, { timeout: WARTE });
  const nachher = await gespeichert(page);
  assert.deepEqual(nachher.auftraege.map((a) => a.nummer).sort(), ['2027-001', '2027-002']);
  assert.equal(alarm, 0, 'alert() wurde ausgeführt');
});

// ---------------------------------------------------------------- Doppelt absenden

e2e('A2: Doppelklick auf Speichern legt genau einen Auftrag an (eine Nummer)', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Doppel Dora' });
  await auftragFormularAusfuellen(page, 'Doppel Dora', { titel: 'Nur einmal' });
  await page.dblclick(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  await page.click(tid('tab-auftraege'));
  await warteAufZeilen(page, 'auftrag-zeile', 1);
  const z = await gespeichert(page);
  assert.deepEqual(z.auftraege.map((a) => [a.titel, a.nummer]), [['Nur einmal', '2027-001']]);
  assert.deepEqual(z.naechsteNummer, { 2027: 2 });
});

e2e('A1: zweimal Absenden im selben Augenblick (Enter + Klick) legt genau einen Kunden an', async ({ page }) => {
  await kundeFormularAusfuellen(page, { name: 'Schnell Sabine' });
  await page.evaluate((sel) => {
    const f = document.querySelector(sel);
    f.requestSubmit();
    f.requestSubmit();
  }, tid('formular'));
  await verborgen(page, tid('formular'));
  await page.click(tid('tab-kunden'));
  await warteAufZeilen(page, 'kunde-zeile', 1);
  const z = await gespeichert(page);
  assert.deepEqual(z.kunden.map((k) => k.name), ['Schnell Sabine']);
});

// ---------------------------------------------------------------- Browserspeicher voll / gesperrt

const SPEICHER_VOLL = () => {
  const echt = Storage.prototype.setItem;
  Storage.prototype.setItem = function (k, v) {
    if (String(k).startsWith('handwerk-auftraege:v1')) throw new DOMException('Speicher voll', 'QuotaExceededError');
    return echt.call(this, k, v);
  };
};

e2e('A7: Browserspeicher voll – Anlegen zeigt sichtbare Fehlermeldung, keine Erfolgsmeldung, kein Absturz', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Voll Volker' });
  const meldung = page.locator('[role="alert"]:visible', { hasText: /speicher/i });
  await meldung.first().waitFor({ state: 'visible', timeout: WARTE });
  const text = await meldung.first().innerText();
  assert.doesNotMatch(text, /QuotaExceeded|DOMException|Error/, 'interne Details: ' + text);
  assert.equal(await page.locator('[role="status"]:visible', { hasText: /angelegt|gespeichert/ }).count(), 0, 'Erfolgsmeldung trotz Speicherfehler');
  assert.equal(await roh(page), null, 'trotz Fehler gespeichert?');
  // App bleibt bedienbar: Sicherung lässt sich trotzdem herunterladen und enthält den Kunden
  const [download] = await Promise.all([page.waitForEvent('download', { timeout: WARTE }), page.click(tid('sicherung-speichern'))]);
  const inhalt = JSON.parse(require('node:fs').readFileSync(await download.path(), 'utf8'));
  assert.deepEqual(inhalt.kunden.map((k) => k.name), ['Voll Volker']);
}, { initSkript: SPEICHER_VOLL });

e2e('A7: Browserspeicher voll beim Statuswechsel – Fehlermeldung statt Erfolgsmeldung', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Status Stefan' });
  await auftragFormularAusfuellen(page, 'Status Stefan', { titel: 'Rohrbruch' });
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  await warteAufZeilen(page, 'auftrag-zeile', 1);
  // Ab jetzt ist der Speicher voll
  await page.evaluate(SPEICHER_VOLL);
  const vorher = await roh(page);
  await page.selectOption(tid('auftrag-status'), 'fertig');
  await page.locator('[role="alert"]:visible', { hasText: /speicher/i }).first().waitFor({ state: 'visible', timeout: WARTE });
  assert.equal(await page.locator('[role="status"]:visible', { hasText: /Fertig/ }).count(), 0, 'Erfolgsmeldung trotz Speicherfehler');
  assert.equal(await roh(page), vorher);
});

e2e('A7: Browserspeicher gesperrt (Zugriff wirft) – App startet ohne Absturz, Warnung sichtbar, Kunde anlegbar', async ({ page }) => {
  await sichtbar(page, tid('tab-auftraege'));
  await page.locator('[role="alert"]:visible', { hasText: /speicher/i }).first().waitFor({ state: 'visible', timeout: WARTE });
  await kundeAnlegen(page, { name: 'Gesperrt Gerda' });
  await page.click(tid('tab-kunden'));
  await warteAufZeilen(page, 'kunde-zeile', 1);
  assert.match(await page.locator(tid('kunde-zeile')).first().innerText(), /Gesperrt Gerda/);
}, {
  initSkript: () => {
    Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('gesperrt', 'SecurityError'); } });
  },
});

// ---------------------------------------------------------------- Zweiter Tab (storage-Ereignis)

e2e('A7: Änderung in einem zweiten Tab erscheint im ersten, ohne dass dort etwas überschrieben wird', async ({ page, neueSeite }) => {
  await kundeAnlegen(page, { name: 'Tab Eins Anna' });
  const tab2 = await neueSeite();
  await tab2.click(tid('tab-kunden'));
  await warteAufZeilen(tab2, 'kunde-zeile', 1);
  await kundeAnlegen(tab2, { name: 'Tab Zwei Bernd' });
  // Tab 1 zeigt den neuen Kunden ohne Neuladen
  await page.click(tid('tab-kunden'));
  await warteAufZeilen(page, 'kunde-zeile', 2);
  // Tab 1 legt danach etwas an – der Kunde aus Tab 2 darf nicht verloren gehen
  await kundeAnlegen(page, { name: 'Tab Eins Clara' });
  await page.waitForFunction((k) => JSON.parse(localStorage.getItem(k)).kunden.length === 3, SCHLUESSEL, { timeout: WARTE });
  const z = await gespeichert(page);
  assert.deepEqual(z.kunden.map((k) => k.name).sort(), ['Tab Eins Anna', 'Tab Eins Clara', 'Tab Zwei Bernd']);
  await warteAufZeilen(tab2, 'kunde-zeile', 3);
});

e2e('A2: Aufträge abwechselnd in zwei Tabs angelegt – keine Nummer doppelt', async ({ page, neueSeite }) => {
  await kundeAnlegen(page, { name: 'Nummern Nora' });
  const tab2 = await neueSeite();
  for (let i = 0; i < 2; i++) {
    for (const [p, t] of [[page, 'Eins-' + i], [tab2, 'Zwei-' + i]]) {
      await auftragFormularAusfuellen(p, 'Nummern Nora', { titel: t });
      await p.click(imFormular(tid('speichern')));
      await verborgen(p, tid('formular'));
    }
  }
  await page.waitForFunction((k) => JSON.parse(localStorage.getItem(k)).auftraege.length === 4, SCHLUESSEL, { timeout: WARTE });
  const z = await gespeichert(page);
  assert.deepEqual(z.auftraege.map((a) => a.nummer).sort(), ['2027-001', '2027-002', '2027-003', '2027-004']);
  assert.deepEqual(z.auftraege.map((a) => a.titel).sort(), ['Eins-0', 'Eins-1', 'Zwei-0', 'Zwei-1']);
});

// ---------------------------------------------------------------- A9 sehr langer Kundenname bei 390 px

e2e('A9: Kunde mit 300 Zeichen langem Namen (ohne Leerzeichen) – kein waagrechtes Scrollen bei 390 px in Listen, Filter und Formular', async ({ page }) => {
  const lang = 'Sanitärinstallationsmeisterbetrieb'.repeat(9).slice(0, 300);
  await kundeAnlegen(page, { name: lang, adresse: 'Industriestraße'.repeat(12), email: 'sehr.lange.adresse.'.repeat(8) + '@example.de' });
  await auftragFormularAusfuellen(page, lang.slice(0, 30), { titel: 'Rohrleitungsauswechslung'.repeat(8), beschreibung: 'x'.repeat(400) });
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  const breite = async (wo) => {
    const sw = await page.evaluate(() => Math.max(document.documentElement.scrollWidth, document.body.scrollWidth));
    assert.ok(sw <= 390, `${wo}: Seitenbreite ${sw} px > 390 px`);
  };
  await page.click(tid('tab-auftraege'));
  await warteAufZeilen(page, 'auftrag-zeile', 1);
  await breite('Auftragsliste');
  await page.selectOption(tid('filter-kunde'), { index: 1 });
  await warteAufZeilen(page, 'auftrag-zeile', 1);
  await breite('Auftragsliste mit Kundenfilter');
  await page.click(tid('tab-kunden'));
  await warteAufZeilen(page, 'kunde-zeile', 1);
  await breite('Kundenliste');
  await page.click(tid('tab-auftraege'));
  await page.click(tid('neuer-auftrag'));
  await sichtbar(page, tid('formular'));
  const formBreite = await page.locator(tid('formular')).evaluate((f) => f.getBoundingClientRect().right);
  assert.ok(formBreite <= 390, `Formular ragt über den Rand: ${formBreite}`);
  await breite('Auftragsformular mit langer Kundenauswahl');
  // Knöpfe der Kundenzeile bleiben erreichbar (im sichtbaren Bereich)
  await page.click(tid('abbrechen'));
  await page.click(tid('tab-kunden'));
  const knopf = await page.locator(`${tid('kunde-zeile')} ${tid('loeschen')}`).boundingBox();
  assert.ok(knopf && knopf.x >= 0 && knopf.x + knopf.width <= 390, 'Löschknopf außerhalb: ' + JSON.stringify(knopf));
}, { viewport: { width: 390, height: 844 } });
