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

async function waitRows(page, n) {
  await page.waitForFunction((n) => document.querySelectorAll('#order-table tbody tr').length === n, n, { timeout: 3000 });
}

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
      await waitRows(page, 1);
      await page.fill('#order-search', 'nichtvorhanden');
      await waitRows(page, 0);
      assert.equal(await page.isVisible('#order-empty'), true);
      await page.fill('#order-search', '');
      await waitRows(page, 2);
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

    // Befund Code-Review 1: Speichern im offenen Dialog überschrieb Änderungen aus einem zweiten Tab.
    await t.test('Zwei Tabs: Konflikt wird erkannt statt still zu überschreiben', async () => {
      await page.click('#tab-orders');
      const pageB = await context.newPage();
      pageB.on('pageerror', (e) => errors.push(String(e)));
      await pageB.goto(URL_);
      await pageB.click('#order-table tbody tr:has-text("Heizung") [data-action=edit-order]');
      await pageB.fill('#order-form [name=description]', 'Fliesen weiß');
      await page.selectOption('#order-table tbody tr:has-text("Heizung") select', 'abgerechnet');
      await pageB.waitForFunction(() => /anderen Fenster/.test(document.querySelector('#notice').textContent));
      await pageB.click('#order-form button[type=submit]');
      assert.match(await pageB.textContent('#order-form .errors'), /anderen Fenster geändert/);
      const stored = await page.evaluate(() => JSON.parse(localStorage.getItem('handwerk-auftraege-v1')).orders.find((o) => o.title === 'Heizung'));
      assert.equal(stored.status, 'abgerechnet');
      assert.equal(stored.description, '');
      await pageB.close();
    });

    // Befund Code-Review 9: 10.000 Aufträge machten die Oberfläche träge.
    await t.test('Viele Aufträge: höchstens 500 Zeilen, Hinweis, Export enthält alle', async () => {
      await page.evaluate(() => {
        const s = JSON.parse(localStorage.getItem('handwerk-auftraege-v1'));
        const cid = s.customers[0].id;
        for (let i = 0; i < 3000; i++) s.orders.push({ id: 'bulk' + i, customerId: cid, title: 'Auftrag ' + i, description: '', status: 'offen', date: '2026-01-01', amountCents: null, createdAt: '', updatedAt: '' });
        localStorage.setItem('handwerk-auftraege-v1', JSON.stringify(s));
      });
      await page.reload();
      await waitRows(page, 500);
      assert.match(await page.textContent('#order-more'), /500 von 3002/);
      const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#order-export')]);
      assert.equal(fs.readFileSync(await dl.path(), 'utf8').split('\r\n').length, 3002 + 2);
      await page.fill('#order-search', 'Auftrag 2999');
      await waitRows(page, 1);
      assert.equal(await page.isVisible('#order-more'), false);
    });

    await t.test('Kaputter Speicher: App startet mit Warnung statt weißer Seite, Rohdaten herunterladbar', async () => {
      await page.evaluate(() => localStorage.setItem('handwerk-auftraege-v1', '{kaputt'));
      await page.reload();
      assert.match(await page.textContent('#notice'), /beschädigt/);
      assert.equal(await page.isVisible('#order-empty'), true);
      const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#notice .notice-action')]);
      assert.equal(fs.readFileSync(await dl.path(), 'utf8'), '{kaputt');
    });

    // Befund Code-Review 2: Sicherung scheiterte still (Speicher voll), danach wurden die Originaldaten überschrieben.
    await t.test('Speicher voll + kaputte Daten: Nur-Lese-Modus, Original bleibt erhalten', async () => {
      const ctx2 = await browser.newContext();
      await ctx2.addInitScript(() => {
        const orig = Storage.prototype.setItem;
        Storage.prototype.setItem = function (k, v) {
          if (k.includes('-defekt-')) throw new DOMException('voll', 'QuotaExceededError');
          return orig.call(this, k, v);
        };
      });
      const p2 = await ctx2.newPage();
      p2.on('dialog', (d) => d.accept());
      await p2.goto(URL_);
      await p2.evaluate(() => localStorage.setItem('handwerk-auftraege-v1', '{"customers":[{"id":"a","name":"A"}],"orders":[{"id":"o","customerId":"fehlt","title":"T"}]}'));
      await p2.reload();
      assert.match(await p2.textContent('#notice'), /Nur-Lese-Modus/);
      await p2.click('#tab-customers');
      await p2.click('#customer-new');
      await p2.fill('#customer-form [name=name]', 'Neu');
      await p2.click('#customer-form button[type=submit]');
      assert.match(await p2.textContent('#notice'), /Nur-Lese-Modus/);
      assert.match(await p2.evaluate(() => localStorage.getItem('handwerk-auftraege-v1')), /"fehlt"/);
      await ctx2.close();
    });

    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});
