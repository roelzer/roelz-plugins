'use strict';
// Regressionstests für die Behebungen aus Review, Sicherheits- und Designprüfung (Nachprüfung N2).
const { test, after } = require('node:test');
const { strict: assert } = require('node:assert');
const path = require('node:path');
const fs = require('node:fs');
const { chromium } = require('playwright');
const L = require('../app/logik.js');

const URL_APP = 'file://' + path.join(__dirname, '..', 'app', 'index.html');
const JAN = new Date('2026-01-15T10:00:00Z');

function basis() {
  let { zustand, kunde } = L.kundeAnlegen(L.leererZustand(), { name: 'Huber', email: 'a@b.de' }, JAN);
  zustand = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 'Bad' }, JAN).zustand;
  return { zustand, kunde };
}

// ---------- Logik ----------
test('Import: doppelter Kunde wird abgelehnt', () => {
  const { zustand } = basis();
  const d = JSON.parse(JSON.stringify(zustand));
  d.kunden.push({ ...d.kunden[0] });
  assert.throws(() => L.sicherungPruefen(JSON.stringify(d)), /doppelt/);
});

test('Import: doppelte Auftragsnummer wird abgelehnt', () => {
  const { zustand } = basis();
  const d = JSON.parse(JSON.stringify(zustand));
  d.auftraege.push({ ...d.auftraege[0], id: 'andere-id' });
  assert.throws(() => L.sicherungPruefen(JSON.stringify(d)), /doppelt/);
});

test('Import: Kunden-Kennung als Liste wird abgelehnt', () => {
  const { zustand, kunde } = basis();
  const d = JSON.parse(JSON.stringify(zustand));
  d.auftraege[0].kundeId = [kunde.id];
  assert.throws(() => L.sicherungPruefen(JSON.stringify(d)), /unbekannten Kunden/);
});

test('Termin: ungültige Kalendertage werden abgelehnt, Schalttag angenommen', () => {
  const { zustand, kunde } = basis();
  for (const t of ['2026-02-31', '2025-02-29', '2026-13-01', '2026-04-31']) {
    assert.throws(() => L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't', termin: t }), /Datum/, t);
  }
  assert.equal(L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't', termin: '2024-02-29' }).auftrag.termin, '2024-02-29');
});

test('CSV: Komma wird maskiert, reiner Betrag nicht', () => {
  let { zustand, kunde } = basis();
  zustand = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 'harmlos,=cmd|x', betrag: '1234,5' }, JAN).zustand;
  const a = zustand.auftraege.find((x) => x.titel.startsWith('harmlos'));
  const zeile = L.csvAuftraege(zustand, [a]).split('\r\n')[1];
  assert.ok(zeile.includes(';"harmlos,=cmd|x";'), zeile);
  assert.ok(zeile.includes(';1234,50;'), zeile);
});

test('Sortierung: bei gleicher Anlegezeit 1000 vor 999 (neueste zuerst, numerisch)', () => {
  let { zustand, kunde } = basis();
  zustand = { ...zustand, auftraege: [], naechsteNummer: { 2026: 999 } };
  zustand = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 'a' }, JAN).zustand;
  zustand = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 'b' }, JAN).zustand;
  assert.deepEqual(L.auftraegeFiltern(zustand, {}).map((a) => a.nummer), ['2026-1000', '2026-999']);
});

test('Betrag: oberhalb der centgenauen Grenze abgelehnt', () => {
  const { zustand, kunde } = basis();
  assert.throws(() => L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't', betrag: '99999999999999999999' }), /zu hoch/);
  assert.throws(() => L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't', betrag: 1e300 }), /zu hoch/);
});

// ---------- Oberfläche ----------
let browser;
after(async () => { if (browser) await browser.close(); });

async function seite() {
  browser = browser || await chromium.launch();
  const ctx = await browser.newContext({ acceptDownloads: true });
  const page = await ctx.newPage();
  const fehler = [];
  page.on('pageerror', (e) => fehler.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') fehler.push(m.text()); });
  return { ctx, page, fehler };
}

async function kundeAnlegen(page, name, extra = {}) {
  await page.click('[data-testid=tab-kunden]');
  await page.click('[data-testid=neuer-kunde]');
  await page.fill('[name=name]', name);
  for (const [k, v] of Object.entries(extra)) await page.fill(`[name=${k}]`, v);
  await page.click('[data-testid=speichern]');
}

test('H2: beschädigte Daten bleiben auch nach einer Änderung herunterladbar', async () => {
  const { ctx, page, fehler } = await seite();
  await page.goto(URL_APP);
  await page.evaluate(() => localStorage.setItem('handwerk-auftraege:v1', '{kaputt'));
  await page.reload();
  await kundeAnlegen(page, 'Neu');
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#rohdaten-laden')]);
  assert.equal(fs.readFileSync(await dl.path(), 'utf8'), '{kaputt');
  assert.deepEqual(fehler, []);
  await ctx.close();
});

test('M2: Fehler beim bestätigten Löschen wird angezeigt statt verschluckt', async () => {
  const { ctx, page, fehler } = await seite();
  await page.goto(URL_APP);
  await kundeAnlegen(page, 'Huber');
  await page.click('[data-testid=tab-auftraege]');
  await page.click('[data-testid=neuer-auftrag]');
  await page.fill('[name=titel]', 'Bad');
  await page.click('[data-testid=speichern]');
  await page.click('[data-testid=auftrag-zeile] [data-testid=loeschen]');
  // Ein zweiter Tab löscht denselben Auftrag, bevor hier bestätigt wird.
  const zweite = await ctx.newPage();
  await zweite.goto(URL_APP);
  await zweite.click('[data-testid=auftrag-zeile] [data-testid=loeschen]');
  await zweite.click('[data-testid=bestaetigen-ja]');
  await page.waitForFunction(() => document.querySelectorAll('[data-testid=auftrag-zeile]').length === 0);
  await page.click('[data-testid=bestaetigen-ja]');
  await page.waitForSelector('.toast.fehler');
  assert.match(await page.textContent('.toast.fehler'), /nicht gefunden/);
  assert.deepEqual(fehler, []);
  await ctx.close();
});

test('S-006: ungültige E-Mail wird nicht als mailto-Link gezeigt, gültige kodiert', async () => {
  const { ctx, page, fehler } = await seite();
  await page.goto(URL_APP);
  await kundeAnlegen(page, 'Böse', { email: 'x@y.de?bcc=fremd@z.de' });
  await kundeAnlegen(page, 'Gut', { email: 'info@huber.de' });
  const links = await page.$$eval('.kunde-zeile a[href^="mailto:"]', (as) => as.map((a) => a.getAttribute('href')));
  assert.deepEqual(links, ['mailto:info@huber.de']);
  assert.ok((await page.textContent('#liste')).includes('x@y.de?bcc=fremd@z.de'));
  assert.deepEqual(fehler, []);
  await ctx.close();
});
