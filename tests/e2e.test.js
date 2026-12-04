'use strict';
/* Browser-Test der echten Oberfläche (Chromium über Playwright, Seite direkt per file://). */
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');

let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  chromium = null;
}
const URL_ = pathToFileURL(path.join(__dirname, '..', 'app', 'index.html')).href;

test('Ende-zu-Ende im Browser', { skip: chromium ? false : 'playwright nicht installiert' }, async (t) => {
  const browser = await chromium.launch();
  const context = await browser.newContext({ acceptDownloads: true });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('dialog', (d) => d.accept());
  try {
    await page.goto(URL_);

    await t.test('Leerzustand verweist auf Kunden', async () => {
      assert.match(await page.textContent('#order-empty'), /zuerst/);
    });

    await t.test('Kunde mit XSS-Namen anlegen – wird als Text angezeigt', async () => {
      await page.click('#tab-customers');
      await page.click('#customer-new');
      await page.click('#customer-form button[type=submit]');
      assert.match(await page.textContent('#customer-form .errors'), /Pflichtfeld/);
      await page.fill('#customer-form [name=name]', '<img src=x onerror="window.__xss=1">Müller');
      await page.fill('#customer-form [name=address]', 'Straße 1\nFreiburg');
      await page.click('#customer-form button[type=submit]');
      assert.equal(await page.evaluate(() => window.__xss), undefined);
      assert.equal(await page.locator('#customer-table img').count(), 0);
      assert.match(await page.textContent('#customer-table tbody'), /<img src=x/);
    });

    await t.test('Auftrag anlegen, Status ändern, suchen, filtern', async () => {
      await page.click('#customer-table [data-action=new-order-for]');
      await page.fill('#order-form [name=title]', '=HYPERLINK("http://böse")');
      await page.fill('#order-form [name=amount]', '1.234,5');
      await page.click('#order-form button[type=submit]');
      assert.equal(await page.isVisible('#view-orders'), false, 'bleibt auf Kunden-Ansicht');
      await page.click('#tab-orders');
      assert.equal(await page.locator('#order-table tbody tr').count(), 1);
      assert.match(await page.textContent('#order-table tbody'), /1\.234,50/);

      await page.click('#order-new');
      await page.fill('#order-form [name=title]', 'Heizung');
      await page.fill('#order-form [name=amount]', 'abc');
      await page.click('#order-form button[type=submit]');
      assert.match(await page.textContent('#order-form .errors'), /Betrag/);
      await page.fill('#order-form [name=amount]', '');
      // Kunde muss gewählt sein
      const opts = await page.locator('#order-form [name=customerId] option').count();
      assert.equal(opts, 2);
      await page.selectOption('#order-form [name=customerId]', { index: 1 });
      await page.click('#order-form button[type=submit]');
      assert.equal(await page.locator('#order-table tbody tr').count(), 2);

      await page.selectOption('#order-table tbody tr:has-text("Heizung") select', 'in_arbeit');
      await page.selectOption('#order-status-filter', 'in_arbeit');
      assert.equal(await page.locator('#order-table tbody tr').count(), 1);
      await page.selectOption('#order-status-filter', 'alle');
      await page.fill('#order-search', 'MULLER heiz');
      assert.equal(await page.locator('#order-table tbody tr').count(), 1);
      await page.fill('#order-search', 'nichtvorhanden');
      assert.equal(await page.isVisible('#order-empty'), true);
      await page.fill('#order-search', '');
    });

    await t.test('Daten bleiben nach Neuladen erhalten', async () => {
      await page.reload();
      assert.equal(await page.locator('#order-table tbody tr').count(), 2);
      assert.equal(await page.inputValue('#order-table tbody tr:has-text("Heizung") select'), 'in_arbeit');
    });

    await t.test('CSV-Export: BOM, Formel entschärft', async () => {
      const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#order-export')]);
      assert.match(dl.suggestedFilename(), /^auftraege_\d{4}-\d{2}-\d{2}\.csv$/);
      const text = fs.readFileSync(await dl.path(), 'utf8');
      assert.ok(text.startsWith('\uFEFF"Auftrag";'));
      assert.match(text, /"'=HYPERLINK\(""http:\/\/böse""\)"/);
      assert.match(text, /"Straße 1\nFreiburg"/);
    });

    await t.test('Kunde mit Aufträgen lässt sich nicht löschen', async () => {
      await page.click('#tab-customers');
      await page.click('#customer-table [data-action=delete-customer]');
      assert.match(await page.textContent('#notice'), /kann nicht gelöscht/);
      assert.equal(await page.locator('#customer-table tbody tr').count(), 1);
    });

    await t.test('Kaputter Speicher: App startet mit Warnung statt weißer Seite', async () => {
      await page.evaluate(() => localStorage.setItem('handwerk-auftraege-v1', '{kaputt'));
      await page.reload();
      assert.match(await page.textContent('#notice'), /beschädigt/);
      assert.equal(await page.isVisible('#order-empty'), true);
    });

    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});
