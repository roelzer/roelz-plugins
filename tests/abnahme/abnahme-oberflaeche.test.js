'use strict';
// Verdeckte Abnahmetests – Oberfläche Ende-zu-Ende (A1–A10)
// Nur über die data-testid und name-Attribute aus docs/SCHNITTSTELLE.md.
// Konsolen-Wächter: jeder console.error oder nicht abgefangene Fehler macht den Test rot.
// Uhr fest auf 2027 gestellt (context.clock), keine echte Uhrzeit, kein Zufall, keine gemeinsamen Dateien.

const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const { chromium } = require('playwright');

const APP = 'file://' + path.resolve(__dirname, '../../app/index.html');
const SCHLUESSEL = 'handwerk-auftraege:v1';
const FEST = new Date('2027-05-10T09:30:00');
const WARTE = 5000;

let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { if (browser) await browser.close(); });

/**
 * Führt einen Ende-zu-Ende-Test mit frischem Kontext und Konsolen-Wächter aus.
 * fn bekommt { page, context, fehler, neueSeite }.
 */
function e2e(name, fn, optionen = {}) {
  test(name, { timeout: 60000 }, async () => {
    const context = await browser.newContext({ acceptDownloads: true, bypassCSP: true, viewport: { width: 1440, height: 900 }, ...optionen });
    await context.clock.setFixedTime(FEST);
    const fehler = [];
    const beobachte = (p) => {
      p.on('console', (m) => { if (m.type() === 'error') fehler.push('console: ' + m.text()); });
      p.on('pageerror', (e) => fehler.push('pageerror: ' + e.message));
    };
    const neueSeite = async () => {
      const p = await context.newPage();
      beobachte(p);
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

// ---------------------------------------------------------------- Hilfen (nur Schnittstelle)

const tid = (id) => `[data-testid="${id}"]`;
const imFormular = (sel) => `${tid('formular')} ${sel}`;

async function sichtbar(page, sel) {
  await page.locator(sel).first().waitFor({ state: 'visible', timeout: WARTE });
}
async function verborgen(page, sel) {
  await page.locator(sel).first().waitFor({ state: 'hidden', timeout: WARTE });
}
async function anzahlZeilen(page, testid, n) {
  await page.waitForFunction(([t, k]) => document.querySelectorAll(`[data-testid="${t}"]`).length === k, [testid, n], { timeout: WARTE });
  assert.equal(await page.locator(tid(testid)).count(), n);
}
async function gespeichert(page) {
  return page.evaluate((k) => JSON.parse(localStorage.getItem(k)), SCHLUESSEL);
}
async function warteAufSpeicher(page, pruef, arg) {
  await page.waitForFunction(([k, code, a]) => {
    const roh = localStorage.getItem(k);
    if (!roh) return false;
    let z;
    try { z = JSON.parse(roh); } catch (e) { return false; }
    // eslint-disable-next-line no-new-func
    return new Function('z', 'a', code)(z, a);
  }, [SCHLUESSEL, pruef, arg], { timeout: WARTE });
}

async function kundeAnlegen(page, daten) {
  await page.click(tid('tab-kunden'));
  await page.click(tid('neuer-kunde'));
  await sichtbar(page, tid('formular'));
  for (const [feld, wert] of Object.entries(daten)) {
    await page.fill(imFormular(`[name="${feld}"]`), wert);
  }
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  await warteAufSpeicher(page, 'return z.kunden.some((k) => k.name === a);', daten.name.trim());
}

async function optionWertFuer(page, selectSel, textTeil) {
  const wert = await page.evaluate(([sel, t]) => {
    const s = document.querySelector(sel);
    const o = [...s.options].find((x) => x.textContent.includes(t));
    return o ? o.value : null;
  }, [selectSel, textTeil]);
  assert.ok(wert, `Option mit "${textTeil}" in ${selectSel} fehlt`);
  return wert;
}

async function auftragAnlegen(page, { kunde, ...felder }) {
  await page.click(tid('tab-auftraege'));
  await page.click(tid('neuer-auftrag'));
  await sichtbar(page, tid('formular'));
  const sel = imFormular('[name="kundeId"]');
  await page.selectOption(sel, await optionWertFuer(page, sel, kunde));
  for (const [feld, wert] of Object.entries(felder)) {
    await page.fill(imFormular(`[name="${feld}"]`), wert);
  }
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  await warteAufSpeicher(page, 'return z.auftraege.some((x) => x.titel === a);', felder.titel.trim());
}

function zeileMit(page, testid, text) {
  return page.locator(tid(testid), { hasText: text });
}

/** Ausgangslage: 3 Kunden, 4 Aufträge. */
async function betrieb(page) {
  await kundeAnlegen(page, { name: 'Hannelore Brückner', telefon: '0761 445566', email: 'h.b@example.de', adresse: 'Lindenweg 4, 79100 Freiburg' });
  await kundeAnlegen(page, { name: 'Bäckerei Özdemir', telefon: '07633 9988', email: 'info@oezdemir.de', adresse: 'Marktplatz 2, 79219 Staufen' });
  await kundeAnlegen(page, { name: 'Gerd Achterberg', telefon: '0151 7000123', email: 'gerd@achterberg.example', adresse: 'Am Bach 9, 77933 Lahr' });
  await auftragAnlegen(page, { kunde: 'Hannelore Brückner', titel: 'Badsanierung', beschreibung: 'Fliesen erneuern', termin: '2027-07-01', betrag: '4.800,50' });
  await auftragAnlegen(page, { kunde: 'Bäckerei Özdemir', titel: 'Backofen-Abzug', beschreibung: 'Rohr tauschen' });
  await auftragAnlegen(page, { kunde: 'Hannelore Brückner', titel: 'Dachrinne reinigen', beschreibung: 'Laub entfernen', termin: '2027-09-15', betrag: '180' });
  await auftragAnlegen(page, { kunde: 'Gerd Achterberg', titel: 'Heizung warten', beschreibung: 'Brenner prüfen' });
  await page.click(tid('tab-auftraege'));
  await anzahlZeilen(page, 'auftrag-zeile', 4);
}

/** Strenger CSV-Leser: BOM, ";" , CRLF, "" verdoppelt. */
function csvLesen(text) {
  assert.equal(text.charCodeAt(0), 0xfeff, 'CSV muss mit BOM beginnen');
  const s = text.slice(1);
  const zeilen = [];
  let zeile = []; let feld = ''; let inQ = false; let nachQ = false; let begonnen = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (inQ) {
      if (c === '"') { if (s[i + 1] === '"') { feld += '"'; i++; } else { inQ = false; nachQ = true; } } else feld += c;
      continue;
    }
    if (c === ';') { zeile.push(feld); feld = ''; nachQ = false; begonnen = false; continue; }
    if (c === '\r') {
      if (s[i + 1] !== '\n') throw new Error('CR ohne LF');
      zeile.push(feld); zeilen.push(zeile); zeile = []; feld = ''; nachQ = false; begonnen = false; i++;
      continue;
    }
    if (c === '\n') throw new Error('Zeilenende ohne CR');
    if (nachQ) throw new Error('Zeichen nach schließendem Anführungszeichen');
    if (c === '"') { if (begonnen) throw new Error('unmaskiertes Anführungszeichen'); inQ = true; begonnen = true; continue; }
    feld += c; begonnen = true;
  }
  if (inQ) throw new Error('offenes Anführungszeichen');
  if (feld !== '' || zeile.length) { zeile.push(feld); zeilen.push(zeile); }
  return zeilen;
}

async function herunterladen(page, testid) {
  const [download] = await Promise.all([
    page.waitForEvent('download', { timeout: WARTE }),
    page.click(tid(testid)),
  ]);
  const datei = await download.path();
  return { name: download.suggestedFilename(), bytes: fs.readFileSync(datei) };
}

// ---------------------------------------------------------------- A1 Kunden

e2e('A1: leerer Start zeigt Leerhinweis; Kunde anlegen erscheint in der Liste und im Speicher', async ({ page }) => {
  await page.click(tid('tab-kunden'));
  await sichtbar(page, tid('leer-hinweis'));
  await kundeAnlegen(page, { name: '  Josef Köhler  ', telefon: '0711 12345', email: 'jk@example.de', adresse: 'Talstraße 7, 72070 Tübingen', notiz: 'Schlüssel beim Nachbarn' });
  await anzahlZeilen(page, 'kunde-zeile', 1);
  assert.match(await page.locator(tid('kunde-zeile')).first().innerText(), /Josef Köhler/);
  const z = await gespeichert(page);
  assert.equal(z.kunden.length, 1);
  assert.equal(z.kunden[0].name, 'Josef Köhler');
  assert.equal(z.kunden[0].telefon, '0711 12345');
  assert.equal(z.kunden[0].adresse, 'Talstraße 7, 72070 Tübingen');
  assert.equal(await page.locator(tid('kunde-zeile')).first().getAttribute('data-id'), z.kunden[0].id);
});

e2e('A1: Kunde ohne Namen – Formular bleibt offen, Fehlermeldung sichtbar, nichts gespeichert', async ({ page }) => {
  await page.click(tid('tab-kunden'));
  await page.click(tid('neuer-kunde'));
  await sichtbar(page, tid('formular'));
  await page.fill(imFormular('[name="name"]'), '   ');
  await page.fill(imFormular('[name="telefon"]'), '0761 1');
  await page.click(imFormular(tid('speichern')));
  await sichtbar(page, tid('formular-fehler'));
  const meldung = (await page.locator(tid('formular-fehler')).first().innerText()).trim();
  assert.ok(meldung.length >= 5, 'Fehlermeldung zu kurz: "' + meldung + '"');
  assert.ok(await page.locator(tid('formular')).first().isVisible(), 'Formular muss offen bleiben');
  assert.equal(await page.locator(tid('kunde-zeile')).count(), 0);
  const z = await gespeichert(page);
  assert.equal(z === null ? 0 : z.kunden.length, 0);
});

e2e('A1: Kunde bearbeiten ändert Liste und Speicher, Abbrechen ändert nichts', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Ida Brenner', telefon: '0761 1' });
  await page.locator(tid('kunde-zeile')).first().locator(tid('bearbeiten')).click();
  await sichtbar(page, tid('formular'));
  assert.equal(await page.inputValue(imFormular('[name="name"]')), 'Ida Brenner');
  await page.fill(imFormular('[name="name"]'), 'Ida Brenner-Wolf');
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  await warteAufSpeicher(page, 'return z.kunden.length === 1 && z.kunden[0].name === a;', 'Ida Brenner-Wolf');
  assert.match(await page.locator(tid('kunde-zeile')).first().innerText(), /Ida Brenner-Wolf/);
  await page.locator(tid('kunde-zeile')).first().locator(tid('bearbeiten')).click();
  await sichtbar(page, tid('formular'));
  await page.fill(imFormular('[name="name"]'), 'Soll nicht gespeichert werden');
  await page.click(imFormular(tid('abbrechen')));
  await verborgen(page, tid('formular'));
  assert.equal((await gespeichert(page)).kunden[0].name, 'Ida Brenner-Wolf');
  assert.doesNotMatch(await page.locator(tid('kunde-zeile')).first().innerText(), /Soll nicht/);
});

e2e('A1: Schadcode im Namen wird als Text angezeigt, nicht ausgeführt', async ({ page }) => {
  const boese = '<img src=x onerror="window.__xss=1"><script>window.__xss=2</script>';
  await kundeAnlegen(page, { name: boese });
  await anzahlZeilen(page, 'kunde-zeile', 1);
  assert.equal(await page.evaluate(() => window.__xss), undefined);
  assert.equal(await page.locator(`${tid('kunde-zeile')} img`).count(), 0);
  assert.ok((await page.locator(tid('kunde-zeile')).first().innerText()).includes('<img src=x'));
  await page.reload();
  await page.click(tid('tab-kunden'));
  await anzahlZeilen(page, 'kunde-zeile', 1);
  assert.equal(await page.evaluate(() => window.__xss), undefined);
});

// ---------------------------------------------------------------- A2 Aufträge

e2e('A2: Auftrag anlegen – Nummer 2027-001/002, Daten im Speicher, Betrag in Cent', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Frieda Lang' });
  await auftragAnlegen(page, { kunde: 'Frieda Lang', titel: 'Wasserhahn tauschen', beschreibung: 'Küche', termin: '2027-04-09', betrag: '1.234,50' });
  await auftragAnlegen(page, { kunde: 'Frieda Lang', titel: 'Spülkasten', betrag: '' });
  await anzahlZeilen(page, 'auftrag-zeile', 2);
  const nummern = (await page.locator(tid('auftrag-nummer')).allInnerTexts()).map((t) => t.trim()).sort();
  assert.deepEqual(nummern, ['2027-001', '2027-002']);
  const z = await gespeichert(page);
  const a = z.auftraege.find((x) => x.titel === 'Wasserhahn tauschen');
  assert.equal(a.nummer, '2027-001');
  assert.equal(a.betragCent, 123450);
  assert.equal(a.termin, '2027-04-09');
  assert.equal(a.beschreibung, 'Küche');
  assert.equal(a.kundeId, z.kunden[0].id);
  assert.equal(z.auftraege.find((x) => x.titel === 'Spülkasten').betragCent, null);
  assert.match(await zeileMit(page, 'auftrag-zeile', 'Wasserhahn').innerText(), /1\.234,50\s€/);
});

e2e('A2: Auftrag ohne Titel oder mit ungültigem Betrag – Fehlermeldung, nichts gespeichert', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Frieda Lang' });
  await page.click(tid('tab-auftraege'));
  await page.click(tid('neuer-auftrag'));
  await sichtbar(page, tid('formular'));
  const sel = imFormular('[name="kundeId"]');
  await page.selectOption(sel, await optionWertFuer(page, sel, 'Frieda Lang'));
  await page.fill(imFormular('[name="titel"]'), '');
  await page.click(imFormular(tid('speichern')));
  await sichtbar(page, tid('formular-fehler'));
  assert.ok((await page.locator(tid('formular-fehler')).first().innerText()).trim().length >= 5);
  await page.fill(imFormular('[name="titel"]'), 'Fenster');
  await page.fill(imFormular('[name="betrag"]'), 'zwölf Euro');
  await page.click(imFormular(tid('speichern')));
  await sichtbar(page, tid('formular-fehler'));
  assert.ok(await page.locator(tid('formular')).first().isVisible());
  assert.equal((await gespeichert(page)).auftraege.length, 0);
  assert.equal(await page.locator(tid('auftrag-zeile')).count(), 0);
});

e2e('A2: Auftrag bearbeiten ändert Titel und Betrag, Nummer bleibt', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Frieda Lang' });
  await auftragAnlegen(page, { kunde: 'Frieda Lang', titel: 'Zaun streichen', betrag: '300' });
  await page.locator(tid('auftrag-zeile')).first().locator(tid('bearbeiten')).click();
  await sichtbar(page, tid('formular'));
  assert.equal(await page.inputValue(imFormular('[name="titel"]')), 'Zaun streichen');
  await page.fill(imFormular('[name="titel"]'), 'Zaun streichen und ölen');
  await page.fill(imFormular('[name="betrag"]'), '99,9');
  await page.click(imFormular(tid('speichern')));
  await verborgen(page, tid('formular'));
  await warteAufSpeicher(page, 'return z.auftraege.length === 1 && z.auftraege[0].titel === a;', 'Zaun streichen und ölen');
  const a = (await gespeichert(page)).auftraege[0];
  assert.equal(a.betragCent, 9990);
  assert.equal(a.nummer, '2027-001');
  assert.equal((await page.locator(tid('auftrag-nummer')).first().innerText()).trim(), '2027-001');
});

e2e('A2: Nummer wird nach Löschen nicht wiederverwendet', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Frieda Lang' });
  await auftragAnlegen(page, { kunde: 'Frieda Lang', titel: 'Erster' });
  await auftragAnlegen(page, { kunde: 'Frieda Lang', titel: 'Zweiter' });
  await zeileMit(page, 'auftrag-zeile', 'Zweiter').locator(tid('loeschen')).click();
  await page.click(tid('bestaetigen-ja'));
  await anzahlZeilen(page, 'auftrag-zeile', 1);
  await auftragAnlegen(page, { kunde: 'Frieda Lang', titel: 'Dritter' });
  assert.equal((await zeileMit(page, 'auftrag-zeile', 'Dritter').locator(tid('auftrag-nummer')).innerText()).trim(), '2027-003');
});

// ---------------------------------------------------------------- A3 Status

e2e('A3: neuer Auftrag steht auf offen; Statuswechsel per Auswahl wird gespeichert und übersteht Neuladen', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Frieda Lang' });
  await auftragAnlegen(page, { kunde: 'Frieda Lang', titel: 'Wasserhahn' });
  const status = page.locator(tid('auftrag-zeile')).first().locator(tid('auftrag-status'));
  assert.equal(await status.inputValue(), 'offen');
  const werte = await status.evaluate((s) => [...s.options].map((o) => o.value));
  assert.deepEqual(werte, ['offen', 'in_arbeit', 'fertig', 'abgerechnet']);
  for (const s of ['in_arbeit', 'fertig', 'abgerechnet']) {
    await page.locator(tid('auftrag-zeile')).first().locator(tid('auftrag-status')).selectOption(s);
    await warteAufSpeicher(page, 'return z.auftraege[0].status === a;', s);
  }
  await page.reload();
  await page.click(tid('tab-auftraege'));
  await anzahlZeilen(page, 'auftrag-zeile', 1);
  assert.equal(await page.locator(tid('auftrag-zeile')).first().locator(tid('auftrag-status')).inputValue(), 'abgerechnet');
});

// ---------------------------------------------------------------- A4 Suche

e2e('A4: Suche nach Titel, Kundenname, Ort, Nummer – ohne Groß-/Kleinschreibung, Zähler passt', async ({ page }) => {
  await betrieb(page);
  const suche = async (text, n) => {
    await page.fill(tid('suche'), text);
    await anzahlZeilen(page, 'auftrag-zeile', n);
    assert.match(await page.locator(tid('anzahl')).first().innerText(), new RegExp('(^|\\D)' + n + '(\\D|$)'));
  };
  await suche('BRÜCKNER', 2);
  await suche('staufen', 1);
  assert.match(await page.locator(tid('auftrag-zeile')).first().innerText(), /Backofen/);
  await suche('dachrinne', 1);
  await suche('2027-004', 1);
  assert.match(await page.locator(tid('auftrag-zeile')).first().innerText(), /Heizung/);
  await suche('brückner laub', 1);
  await suche('gibtesnicht', 0);
  await suche('', 4);
});

e2e('A4: Kundensuche im Kunden-Reiter über Telefon, E-Mail und Ort', async ({ page }) => {
  await betrieb(page);
  await page.click(tid('tab-kunden'));
  await anzahlZeilen(page, 'kunde-zeile', 3);
  await page.fill(tid('suche'), '7000123');
  await anzahlZeilen(page, 'kunde-zeile', 1);
  assert.match(await page.locator(tid('kunde-zeile')).first().innerText(), /Achterberg/);
  await page.fill(tid('suche'), 'INFO@OEZDEMIR');
  await anzahlZeilen(page, 'kunde-zeile', 1);
  assert.match(await page.locator(tid('kunde-zeile')).first().innerText(), /Özdemir/);
  await page.fill(tid('suche'), 'freiburg');
  await anzahlZeilen(page, 'kunde-zeile', 1);
  assert.match(await page.locator(tid('kunde-zeile')).first().innerText(), /Brückner/);
});

// ---------------------------------------------------------------- A5 Filter

e2e('A5: Filter Status und Kunde wirken zusammen und mit der Suche', async ({ page }) => {
  await betrieb(page);
  await zeileMit(page, 'auftrag-zeile', 'Badsanierung').locator(tid('auftrag-status')).selectOption('fertig');
  await zeileMit(page, 'auftrag-zeile', 'Heizung warten').locator(tid('auftrag-status')).selectOption('fertig');
  await warteAufSpeicher(page, 'return z.auftraege.filter((x) => x.status === "fertig").length === 2;');
  const werte = await page.locator(tid('filter-status')).evaluate((s) => [...s.options].map((o) => o.value));
  assert.deepEqual(werte, ['alle', 'offen', 'in_arbeit', 'fertig', 'abgerechnet']);
  await page.selectOption(tid('filter-status'), 'fertig');
  await anzahlZeilen(page, 'auftrag-zeile', 2);
  const z = await gespeichert(page);
  const brueckner = z.kunden.find((k) => k.name === 'Hannelore Brückner');
  const kundenWerte = await page.locator(tid('filter-kunde')).evaluate((s) => [...s.options].map((o) => o.value));
  assert.equal(kundenWerte[0], 'alle');
  assert.deepEqual(kundenWerte.slice(1).sort(), z.kunden.map((k) => k.id).sort());
  await page.selectOption(tid('filter-kunde'), brueckner.id);
  await anzahlZeilen(page, 'auftrag-zeile', 1);
  assert.match(await page.locator(tid('auftrag-zeile')).first().innerText(), /Badsanierung/);
  await page.selectOption(tid('filter-status'), 'alle');
  await anzahlZeilen(page, 'auftrag-zeile', 2);
  await page.fill(tid('suche'), 'laub');
  await anzahlZeilen(page, 'auftrag-zeile', 1);
  assert.match(await page.locator(tid('auftrag-zeile')).first().innerText(), /Dachrinne/);
  await page.selectOption(tid('filter-status'), 'fertig');
  await anzahlZeilen(page, 'auftrag-zeile', 0);
  await page.selectOption(tid('filter-kunde'), 'alle');
  await page.fill(tid('suche'), '');
  await page.selectOption(tid('filter-status'), 'alle');
  await anzahlZeilen(page, 'auftrag-zeile', 4);
});

// ---------------------------------------------------------------- A6 CSV

e2e('A6: CSV-Download der gefilterten Aufträge – BOM, Semikolon, CRLF, Umlaute, Betrag mit Komma, nur sichtbare Zeilen', async ({ page }) => {
  await betrieb(page);
  await page.fill(tid('suche'), 'brückner');
  await anzahlZeilen(page, 'auftrag-zeile', 2);
  const angezeigt = (await page.locator(tid('auftrag-nummer')).allInnerTexts()).map((t) => t.trim()).sort();
  const { name, bytes } = await herunterladen(page, 'export-csv');
  assert.match(name, /\.csv$/i);
  assert.deepEqual([...bytes.subarray(0, 3)], [0xef, 0xbb, 0xbf], 'UTF-8-BOM fehlt');
  const text = bytes.toString('utf8');
  const zeilen = csvLesen(text);
  assert.deepEqual(zeilen[0], ['Nummer', 'Kunde', 'Titel', 'Beschreibung', 'Status', 'Termin', 'Betrag (EUR)', 'Angelegt']);
  assert.equal(zeilen.length, 3);
  assert.deepEqual(zeilen.slice(1).map((f) => f[0]).sort(), angezeigt);
  const bad = zeilen.find((f) => f[2] === 'Badsanierung');
  assert.deepEqual(bad.slice(1, 7), ['Hannelore Brückner', 'Badsanierung', 'Fliesen erneuern', 'Offen', '01.07.2027', '4800,50']);
  const dach = zeilen.find((f) => f[2] === 'Dachrinne reinigen');
  assert.equal(dach[6], '180,00');
});

e2e('A6: CSV-Download der Kundenliste im Kunden-Reiter, Maskierung und Formel-Schutz', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Müller; Söhne "GmbH"', telefon: '+49 761 12345', adresse: 'Öhringer Str. 5' });
  await kundeAnlegen(page, { name: 'Anna Ärger', telefon: '0761 2' });
  await page.click(tid('tab-kunden'));
  await anzahlZeilen(page, 'kunde-zeile', 2);
  const { bytes } = await herunterladen(page, 'export-csv');
  assert.deepEqual([...bytes.subarray(0, 3)], [0xef, 0xbb, 0xbf]);
  const text = bytes.toString('utf8');
  assert.ok(text.includes('"Müller; Söhne ""GmbH"""'), 'Maskierung fehlt: ' + JSON.stringify(text));
  const zeilen = csvLesen(text);
  assert.deepEqual(zeilen[0], ['Name', 'Telefon', 'E-Mail', 'Adresse', 'Notiz', 'Aufträge']);
  assert.equal(zeilen.length, 3);
  const m = zeilen.find((f) => f[0] === 'Müller; Söhne "GmbH"');
  assert.equal(m[1], "'+49 761 12345");
  assert.equal(m[3], 'Öhringer Str. 5');
  assert.ok(zeilen.some((f) => f[0] === 'Anna Ärger'));
});

// ---------------------------------------------------------------- A7 Speicher

e2e('A7: Daten bleiben nach Neuladen und nach Schließen/neuem Öffnen erhalten', async ({ page, neueSeite }) => {
  await betrieb(page);
  await zeileMit(page, 'auftrag-zeile', 'Heizung').locator(tid('auftrag-status')).selectOption('in_arbeit');
  await warteAufSpeicher(page, 'return z.auftraege.some((x) => x.titel === "Heizung warten" && x.status === "in_arbeit");');
  await page.reload();
  await page.click(tid('tab-auftraege'));
  await anzahlZeilen(page, 'auftrag-zeile', 4);
  assert.equal(await zeileMit(page, 'auftrag-zeile', 'Heizung').locator(tid('auftrag-status')).inputValue(), 'in_arbeit');
  await page.close();
  const zweite = await neueSeite();
  await zweite.click(tid('tab-kunden'));
  await anzahlZeilen(zweite, 'kunde-zeile', 3);
  await zweite.click(tid('tab-auftraege'));
  await anzahlZeilen(zweite, 'auftrag-zeile', 4);
  const nummern = (await zweite.locator(tid('auftrag-nummer')).allInnerTexts()).map((t) => t.trim()).sort();
  assert.deepEqual(nummern, ['2027-001', '2027-002', '2027-003', '2027-004']);
});

e2e('A7: beschädigter Speicher – kein Absturz, Hinweis speicher-fehler sichtbar, Daten nicht überschrieben', async ({ page }) => {
  const kaputt = '{"version":1,"kunden":[{"name":"Wichtig"';
  await page.evaluate(([k, v]) => localStorage.setItem(k, v), [SCHLUESSEL, kaputt]);
  await page.reload();
  await sichtbar(page, tid('speicher-fehler'));
  assert.ok((await page.locator(tid('speicher-fehler')).first().innerText()).trim().length >= 5);
  // Bedienoberfläche lebt: Reiter umschalten ohne Fehler
  await page.click(tid('tab-kunden'));
  await page.click(tid('tab-auftraege'));
  assert.equal(await page.evaluate((k) => localStorage.getItem(k), SCHLUESSEL), kaputt);
  await page.reload();
  await sichtbar(page, tid('speicher-fehler'));
  assert.equal(await page.evaluate((k) => localStorage.getItem(k), SCHLUESSEL), kaputt, 'beschädigte Daten wurden ohne Zutun überschrieben');
});

e2e('A7: Speicher mit falscher Struktur – Hinweis sichtbar, Daten nicht überschrieben', async ({ page }) => {
  const fremd = '{"irgendwas":[1,2,3]}';
  await page.evaluate(([k, v]) => localStorage.setItem(k, v), [SCHLUESSEL, fremd]);
  await page.reload();
  await sichtbar(page, tid('speicher-fehler'));
  assert.equal(await page.evaluate((k) => localStorage.getItem(k), SCHLUESSEL), fremd);
});

// ---------------------------------------------------------------- A8 Löschen

e2e('A8: Auftrag löschen fragt nach – Nein behält ihn, Ja löscht ihn', async ({ page }) => {
  await betrieb(page);
  const zeile = zeileMit(page, 'auftrag-zeile', 'Backofen');
  await zeile.locator(tid('loeschen')).click();
  await sichtbar(page, tid('bestaetigen-nein'));
  await page.click(tid('bestaetigen-nein'));
  await verborgen(page, tid('bestaetigen-nein'));
  await anzahlZeilen(page, 'auftrag-zeile', 4);
  assert.equal((await gespeichert(page)).auftraege.length, 4);
  await zeileMit(page, 'auftrag-zeile', 'Backofen').locator(tid('loeschen')).click();
  await page.click(tid('bestaetigen-ja'));
  await anzahlZeilen(page, 'auftrag-zeile', 3);
  await warteAufSpeicher(page, 'return z.auftraege.length === 3 && !z.auftraege.some((x) => x.titel === "Backofen-Abzug");');
});

e2e('A8: Kunde mit Aufträgen löschen warnt vor den Aufträgen; Nein behält alles, Ja löscht Kunde samt Aufträgen', async ({ page }) => {
  await betrieb(page);
  await page.click(tid('tab-kunden'));
  await zeileMit(page, 'kunde-zeile', 'Brückner').locator(tid('loeschen')).click();
  await sichtbar(page, tid('bestaetigen-ja'));
  const dialogText = await page.locator(tid('bestaetigen-ja')).first().evaluate((el) => {
    const d = el.closest('dialog, [role="dialog"], [role="alertdialog"]');
    return d ? d.innerText : '';
  });
  assert.match(dialogText, /Auftr/i, 'Warnung muss die Aufträge erwähnen: "' + dialogText + '"');
  assert.match(dialogText, /2/, 'Warnung soll die Zahl der Aufträge (2) nennen: "' + dialogText + '"');
  await page.click(tid('bestaetigen-nein'));
  await verborgen(page, tid('bestaetigen-nein'));
  await anzahlZeilen(page, 'kunde-zeile', 3);
  let z = await gespeichert(page);
  assert.equal(z.kunden.length, 3);
  assert.equal(z.auftraege.length, 4);
  await zeileMit(page, 'kunde-zeile', 'Brückner').locator(tid('loeschen')).click();
  await page.click(tid('bestaetigen-ja'));
  await anzahlZeilen(page, 'kunde-zeile', 2);
  await warteAufSpeicher(page, 'return z.kunden.length === 2;');
  z = await gespeichert(page);
  assert.ok(!z.kunden.some((k) => k.name === 'Hannelore Brückner'));
  assert.deepEqual(z.auftraege.map((a) => a.titel).sort(), ['Backofen-Abzug', 'Heizung warten']);
  const kundenIds = new Set(z.kunden.map((k) => k.id));
  assert.ok(z.auftraege.every((a) => kundenIds.has(a.kundeId)), 'keine verwaisten Aufträge');
});

e2e('A8: Kunde ohne Aufträge löschen fragt ebenfalls nach', async ({ page }) => {
  await kundeAnlegen(page, { name: 'Ohne Auftrag' });
  await page.locator(tid('kunde-zeile')).first().locator(tid('loeschen')).click();
  await sichtbar(page, tid('bestaetigen-nein'));
  assert.equal((await gespeichert(page)).kunden.length, 1);
  await page.click(tid('bestaetigen-ja'));
  await anzahlZeilen(page, 'kunde-zeile', 0);
  await warteAufSpeicher(page, 'return z.kunden.length === 0;');
});

// ---------------------------------------------------------------- A9 Darstellung

for (const [breite, hoehe] of [[390, 844], [1440, 900]]) {
  e2e(`A9: ${breite} px breit – kein waagrechtes Scrollen in Listen, Formular und mit langen Texten`, async ({ page }) => {
    const lang = 'Donaudampfschifffahrtsgesellschaftskapitänswitwenrentenauszahlungsstelle';
    await kundeAnlegen(page, { name: lang, email: 'sehr.lange.adresse.ohne.leerzeichen@beispiel-handwerksbetrieb.example', adresse: lang + 'straße 12345' });
    await auftragAnlegen(page, { kunde: lang.slice(0, 20), titel: lang + lang, beschreibung: lang, betrag: '1.234.567,89' });
    const breiteOk = async (wo) => {
      const sw = await page.evaluate(() => document.documentElement.scrollWidth);
      assert.ok(sw <= breite, `${wo}: scrollWidth ${sw} > ${breite}`);
    };
    await page.click(tid('tab-auftraege'));
    await anzahlZeilen(page, 'auftrag-zeile', 1);
    await breiteOk('Aufträge');
    await page.click(tid('tab-kunden'));
    await anzahlZeilen(page, 'kunde-zeile', 1);
    await breiteOk('Kunden');
    await page.click(tid('neuer-kunde'));
    await sichtbar(page, tid('formular'));
    await breiteOk('Formular Kunde');
    await page.click(imFormular(tid('abbrechen')));
    await page.click(tid('tab-auftraege'));
    await page.click(tid('neuer-auftrag'));
    await sichtbar(page, tid('formular'));
    await breiteOk('Formular Auftrag');
  }, { viewport: { width: breite, height: hoehe } });
}

test('A9: Hell- und Dunkelmodus – Hintergrund im Dunkelmodus deutlich dunkler', { timeout: 60000 }, async () => {
  const helligkeit = async (schema) => {
    const context = await browser.newContext({ colorScheme: schema });
    const fehler = [];
    try {
      const page = await context.newPage();
      page.on('console', (m) => { if (m.type() === 'error') fehler.push(m.text()); });
      page.on('pageerror', (e) => fehler.push(e.message));
      await page.goto(APP);
      const wert = await page.evaluate(() => {
        const farbe = (el) => getComputedStyle(el).backgroundColor;
        const leer = (c) => c === 'rgba(0, 0, 0, 0)' || c === 'transparent';
        const c = leer(farbe(document.body)) ? farbe(document.documentElement) : farbe(document.body);
        const [r, g, b] = c.match(/[\d.]+/g).map(Number);
        return 0.2126 * r + 0.7152 * g + 0.0722 * b;
      });
      assert.deepEqual(fehler, [], 'Fehler in der Browser-Konsole');
      return wert;
    } finally {
      await context.close();
    }
  };
  const hell = await helligkeit('light');
  const dunkel = await helligkeit('dark');
  assert.ok(hell > 150, 'Hellmodus-Hintergrund zu dunkel: ' + hell);
  assert.ok(dunkel < 100, 'Dunkelmodus-Hintergrund zu hell: ' + dunkel);
});

// ---------------------------------------------------------------- A10 Sicherung

e2e('A10: Sicherung speichern und in leerem Browser wiederherstellen – alle Daten zurück', async ({ page }) => {
  await betrieb(page);
  await zeileMit(page, 'auftrag-zeile', 'Badsanierung').locator(tid('auftrag-status')).selectOption('abgerechnet');
  await warteAufSpeicher(page, 'return z.auftraege.some((x) => x.status === "abgerechnet");');
  const { name, bytes } = await herunterladen(page, 'sicherung-speichern');
  assert.match(name, /\.json$/i);
  const sicherung = JSON.parse(bytes.toString('utf8'));
  assert.equal(sicherung.kunden.length, 3);
  assert.equal(sicherung.auftraege.length, 4);
  const vorher = await gespeichert(page);

  const ctx2 = await browser.newContext({ bypassCSP: true });
  const fehler2 = [];
  try {
    const p2 = await ctx2.newPage();
    p2.on('console', (m) => { if (m.type() === 'error') fehler2.push(m.text()); });
    p2.on('pageerror', (e) => fehler2.push(e.message));
    await p2.goto(APP);
    await p2.setInputFiles(tid('sicherung-laden'), { name: 'sicherung.json', mimeType: 'application/json', buffer: bytes });
    // Ob vor dem Wiederherstellen eine Rückfrage kommt, legt die Schnittstelle nicht fest:
    // warten, bis entweder die Rückfrage oder die Daten da sind; Rückfrage dann bestätigen.
    await p2.waitForFunction((k) => document.querySelector('[data-testid="bestaetigen-ja"]')?.offsetParent
      || (localStorage.getItem(k) || '').includes('Badsanierung'), SCHLUESSEL, { timeout: WARTE });
    if (await p2.locator(tid('bestaetigen-ja')).isVisible()) await p2.click(tid('bestaetigen-ja'));
    await warteAufSpeicher(p2, 'return z.kunden.length === 3 && z.auftraege.length === 4;');
    assert.deepEqual(await gespeichert(p2), vorher);
    await p2.click(tid('tab-auftraege'));
    await anzahlZeilen(p2, 'auftrag-zeile', 4);
    assert.equal(await zeileMit(p2, 'auftrag-zeile', 'Badsanierung').locator(tid('auftrag-status')).inputValue(), 'abgerechnet');
    assert.deepEqual(fehler2, [], 'Fehler in der Browser-Konsole (zweiter Browser)');
  } finally {
    await ctx2.close();
  }
});

