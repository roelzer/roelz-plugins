'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const C = require('../app/core.js');

function memBackend(initial) {
  const m = new Map(Object.entries(initial || {}));
  return {
    m,
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
  };
}

/** Minimaler RFC-4180-Parser (Quotes, "" als Escape, Zeilenumbruch in Quotes). */
function parseCsv(text, sep) {
  const rows = [[]];
  let cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (q) {
      if (ch === '"' && text[i + 1] === '"') { cell += '"'; i++; }
      else if (ch === '"') q = false;
      else cell += ch;
    } else if (ch === '"') q = true;
    else if (ch === sep) { rows.at(-1).push(cell); cell = ''; }
    else if (ch === '\n' || ch === '\r') {
      if (ch === '\r' && text[i + 1] === '\n') i++;
      rows.at(-1).push(cell); cell = ''; rows.push([]);
    } else cell += ch;
  }
  rows.at(-1).push(cell);
  return rows;
}

function seeded() {
  let s = C.emptyState();
  let r = C.addCustomer(s, { name: 'Müller GmbH', phone: '0761 123', address: 'Hauptstraße 1\n79098 Freiburg' });
  s = r.state;
  const mueller = r.item;
  r = C.addCustomer(s, { name: 'Ölbaum, Jörg' });
  s = r.state;
  const oel = r.item;
  s = C.addOrder(s, { customerId: mueller.id, title: 'Heizung warten', status: 'offen', date: '2026-03-01', amount: '1.234,50' }).state;
  s = C.addOrder(s, { customerId: mueller.id, title: 'Bad fliesen', status: 'in_arbeit', date: '2026-04-01' }).state;
  s = C.addOrder(s, { customerId: oel.id, title: 'Dachrinne', description: 'Straße reinigen', status: 'abgerechnet', date: '2026-02-01', amount: '99' }).state;
  return { s, mueller, oel };
}

test('Kunde: Pflichtfeld und Bereinigung', () => {
  const s = C.emptyState();
  assert.deepEqual(C.addCustomer(s, { name: '   ' }).errors, ['Name ist ein Pflichtfeld.']);
  assert.equal(C.addCustomer(s, {}).errors.length, 1);
  const r = C.addCustomer(s, { name: '  A\u0000B\u0007  ', email: 'x' });
  assert.ok(r.errors.includes('E-Mail-Adresse ist ungültig.'));
  const ok = C.addCustomer(s, { name: '  A\u0000B  ' });
  assert.equal(ok.item.name, 'A B');
  assert.equal(ok.state.customers.length, 1);
  assert.equal(s.customers.length, 0, 'Ursprungszustand bleibt unverändert');
});

test('Kunde: sehr lange Eingaben werden gekürzt, Emoji nicht zerrissen', () => {
  const name = 'x'.repeat(199) + '😀😀';
  const r = C.addCustomer(C.emptyState(), { name });
  assert.equal(r.item.name, 'x'.repeat(199));
  const r2 = C.addCustomer(C.emptyState(), { name: 'a'.repeat(100000) });
  assert.equal(r2.item.name.length, C.LIMITS.name);
});

test('Unicode: NFD-Eingabe wird zu NFC, einsame Surrogate entfernt', () => {
  const r = C.addCustomer(C.emptyState(), { name: 'Müller\uD800' });
  assert.equal(r.item.name, 'Müller');
});

test('Auftrag: Validierung', () => {
  const { s, mueller } = seeded();
  const r = C.addOrder(s, { customerId: 'gibtsnicht', title: '', status: 'quatsch', date: '2026-02-30', amount: '-5' });
  assert.equal(r.errors.length, 5);
  assert.equal(r.state, s);
  const ok = C.addOrder(s, { customerId: mueller.id, title: 'X' });
  assert.deepEqual(ok.errors, []);
  assert.equal(ok.item.status, 'offen');
  assert.equal(ok.item.amountCents, null);
});

test('Betrag: deutsche und internationale Schreibweisen', () => {
  const cases = {
    '': null, '  ': null, '0': 0, '12': 1200, '12,5': 1250, '12,50': 1250, '1.234,56': 123456, '1234.56': 123456,
    '1.234': 123400, '1.234.567': 123456700, '1 234,00 €': 123400, '0,01': 1, '007': 700, ',5': undefined,
  };
  for (const [input, cents] of Object.entries(cases)) {
    if (cents === undefined) assert.throws(() => C.parseAmount(input), Error, input);
    else assert.equal(C.parseAmount(input), cents, input);
  }
  for (const bad of ['-1', 'abc', '1,2,3', '1,234', '12.345,6.7', '1e5', '12,345', '1.23.4', 'NaN', 'Infinity', '9'.repeat(20), '1.0000']) {
    if (bad === '1,234') continue; // 1,234 → drei Nachkommastellen
    assert.throws(() => C.parseAmount(bad), Error, bad);
  }
  assert.throws(() => C.parseAmount('1,234'));
  assert.equal(C.parseAmount('1000000000'), 100000000000);
  assert.throws(() => C.parseAmount('1000000000,01'));
});

test('Betrag formatieren', () => {
  assert.equal(C.formatAmount(123456), '1.234,56');
  assert.equal(C.formatAmount(5), '0,05');
  assert.equal(C.formatAmount(null), '');
  assert.equal(C.formatAmount(100000000000), '1.000.000.000,00');
});

test('Datum', () => {
  assert.ok(C.isValidDate('2024-02-29'));
  assert.ok(!C.isValidDate('2023-02-29'));
  assert.ok(!C.isValidDate('2023-13-01'));
  assert.ok(!C.isValidDate('01.02.2023'));
  assert.equal(C.formatDate('2026-03-01'), '01.03.2026');
  assert.equal(C.formatDate(''), '');
  assert.equal(C.todayIso(new Date(2026, 0, 5)), '2026-01-05');
});

test('Status ändern und Aufträge löschen', () => {
  const { s } = seeded();
  const id = s.orders[0].id;
  const r = C.setOrderStatus(s, id, 'fertig');
  assert.equal(r.item.status, 'fertig');
  assert.equal(C.setOrderStatus(s, id, 'kaputt').errors.length, 1);
  assert.equal(C.setOrderStatus(s, 'nope', 'fertig').errors.length, 1);
  assert.equal(C.deleteOrder(s, id).state.orders.length, 2);
});

test('Kunde mit Aufträgen kann nicht gelöscht werden, ohne schon', () => {
  const { s, mueller } = seeded();
  assert.match(C.deleteCustomer(s, mueller.id).errors[0], /2 Auftrag/);
  const r = C.addCustomer(s, { name: 'Leer' });
  assert.equal(C.deleteCustomer(r.state, r.item.id).state.customers.length, 2);
});

test('Kunde und Auftrag bearbeiten', () => {
  const { s, mueller } = seeded();
  const r = C.updateCustomer(s, mueller.id, { name: 'Müller & Söhne' });
  assert.equal(r.state.customers.find((c) => c.id === mueller.id).name, 'Müller & Söhne');
  assert.equal(C.updateCustomer(s, mueller.id, { name: '' }).errors.length, 1);
  const o = s.orders[0];
  const r2 = C.updateOrder(s, o.id, { ...o, amount: '10', title: 'Neu' });
  assert.equal(r2.item.title, 'Neu');
  assert.equal(r2.item.amountCents, 1000);
  assert.equal(r2.item.createdAt, o.createdAt);
});

test('Suche: Groß/klein, Umlaute, ß, mehrere Begriffe, Kunde und Adresse', () => {
  const { s } = seeded();
  const titles = (q) => C.filterOrders(s, { query: q }).map((o) => o.title);
  assert.deepEqual(titles('MÜLLER'), ['Bad fliesen', 'Heizung warten']);
  assert.deepEqual(titles('muller heiz'), ['Heizung warten']);
  assert.deepEqual(titles('strasse'), ['Bad fliesen', 'Heizung warten', 'Dachrinne']);
  assert.deepEqual(titles('freiburg'), ['Bad fliesen', 'Heizung warten']);
  assert.deepEqual(titles('abgerechnet'), ['Dachrinne']);
  assert.deepEqual(titles('gibtsnicht'), []);
  assert.equal(titles('   ').length, 3);
  assert.equal(titles('.*(').length, 0, 'Regex-Sonderzeichen sind harmlos');
});

test('Filter: Status und Kunde, sortiert nach Datum absteigend', () => {
  const { s, mueller, oel } = seeded();
  assert.deepEqual(C.filterOrders(s, {}).map((o) => o.date), ['2026-04-01', '2026-03-01', '2026-02-01']);
  assert.deepEqual(C.filterOrders(s, { status: 'offen' }).map((o) => o.title), ['Heizung warten']);
  assert.equal(C.filterOrders(s, { status: 'alle' }).length, 3);
  assert.equal(C.filterOrders(s, { customerId: mueller.id }).length, 2);
  assert.equal(C.filterOrders(s, { customerId: oel.id, status: 'offen' }).length, 0);
  assert.deepEqual(C.countByStatus(s), { offen: 1, in_arbeit: 1, fertig: 0, abgerechnet: 1 });
  assert.deepEqual(C.filterCustomers(s, '').map((c) => c.name), ['Müller GmbH', 'Ölbaum, Jörg']);
  assert.deepEqual(C.filterCustomers(s, 'jorg').map((c) => c.name), ['Ölbaum, Jörg']);
});

test('CSV: BOM, Semikolon, CRLF, Quoting, Umlaute', () => {
  const { s } = seeded();
  const csv = C.ordersToCsv(s, C.filterOrders(s, {}));
  assert.ok(csv.startsWith('\uFEFF"Auftrag";"Kunde";'));
  const lines = csv.slice(1).split('\r\n');
  assert.equal(lines.at(-1), '');
  assert.match(csv, /"Heizung warten";"Müller GmbH";"0761 123";"";"Hauptstraße 1\n79098 Freiburg";"Offen";"01\.03\.2026";"1\.234,50";/);
  assert.match(csv, /"Dachrinne";"Ölbaum, Jörg";/);
  assert.match(C.ordersToCsv(s, s.orders, { separator: ',' }), /"Dachrinne","Ölbaum, Jörg",/);
});

test('CSV: Formel-Injection wird entschärft', () => {
  assert.equal(C.csvField('=HYPERLINK("http://x")'), '"\'=HYPERLINK(""http://x"")"');
  assert.equal(C.csvField('+49 761'), '"\'+49 761"');
  assert.equal(C.csvField('-1+1'), '"\'-1+1"');
  assert.equal(C.csvField('@SUM(A1)'), '"\'@SUM(A1)"');
  assert.equal(C.csvField('\t=1'), '"\'\t=1"');
  assert.equal(C.csvField('＝1'), '"\'＝1"');
  assert.equal(C.csvField('a"b'), '"a""b"');
  assert.equal(C.csvField('a;b'), '"a;b"');
  assert.equal(C.csvField(null), '""');
  assert.equal(C.csvField('Normal'), '"Normal"');
  assert.equal(C.csvField('5-3'), '"5-3"', 'Minus mitten im Text bleibt');
});

// Befund Sicherheits-Review: Bei Import mit Komma/Tab als Trenner entstand aus "Rabatt,=1+1" eine Formelzelle,
// ebenso aus Formeln nach eingebettetem Zeilenumbruch.
test('CSV: kein Formelanfang bei fremdem Trenner oder nach Zeilenumbruch', () => {
  let s = C.emptyState();
  for (const note of ['Rabatt,=1+1', 'Rabatt\t=1+1', 'Zeile1\n=1+1', 'Zeile1\n@SUM(1;1)', 'Zeile1\n-1+2', 'a\r\n+1']) {
    s = C.addCustomer(s, { name: 'K', note }).state;
  }
  const csv = C.customersToCsv(s.customers);
  // Mit Semikolon, Komma oder Tab als Trenner gelesen (RFC 4180 wie Excel/LibreOffice) beginnt keine Zelle mit = + - @.
  for (const sep of [';', ',', '\t']) {
    for (const row of parseCsv(csv.slice(1), sep)) {
      for (const cell of row) assert.doesNotMatch(cell, /^[=+\-@]/, JSON.stringify({ sep, cell }));
    }
  }
  // … und jede Zeile innerhalb eines Felds ist entschärft.
  assert.match(csv, /"Zeile1\n'=1\+1"/);
  assert.match(csv, /"a\n'\+1"/);
});

// Befund Sicherheits-Review: manipulierte Zeitstempel im Speicher gelangten ungeprüft in die CSV.
test('Laden: nur echte ISO-Zeitstempel werden übernommen', () => {
  const raw = {
    customers: [{ id: 'a', name: 'A', createdAt: '\n=1+1' }],
    orders: [
      { id: 'o1', customerId: 'a', title: 'T', createdAt: '\n=1+1', updatedAt: '2026-01-02T03:04:05.678Z' },
      { id: 'o2', customerId: 'a', title: 'U', createdAt: '2026-02-30T00:00:00Z', updatedAt: ' -1+5' },
    ],
  };
  const st = C.normalizeState(raw);
  assert.equal(st.customers[0].createdAt, '');
  assert.equal(st.orders[0].createdAt, '');
  assert.equal(st.orders[0].updatedAt, '2026-01-02T03:04:05.678Z');
  assert.equal(st.orders[1].createdAt, '');
  assert.equal(st.orders[1].updatedAt, '');
  assert.doesNotMatch(C.ordersToCsv(st, st.orders), /=1\+1|-1\+5/);
});

test('CSV Kunden', () => {
  const { s } = seeded();
  const csv = C.customersToCsv(C.filterCustomers(s, ''));
  assert.equal(csv.split('\r\n')[0], '\uFEFF"Name";"Telefon";"E-Mail";"Adresse";"Notiz"');
  // Kopf + Müller + Ölbaum + leeres Ende; der Zeilenumbruch in der Adresse ist \n (gequotet), kein Datensatztrenner
  assert.equal(csv.split('\r\n').length, 4);
});

test('Dateiname enthält keine Pfadzeichen', () => {
  assert.equal(C.exportFileName('../../etc/x', new Date(2026, 0, 2)), '______etc_x_2026-01-02.csv');
  assert.equal(C.exportFileName('', new Date(2026, 0, 2)), 'export_2026-01-02.csv');
});

test('Speichern und Laden (Rundreise)', () => {
  const be = memBackend();
  const st = C.createStorage(be);
  const { s } = seeded();
  assert.ok(st.save(s).ok);
  const { state, warning } = st.load();
  assert.equal(warning, null);
  assert.deepEqual(state, s);
});

test('Laden: leer, kaputtes JSON wird gesichert, falsche Typen verworfen', () => {
  assert.deepEqual(C.createStorage(memBackend()).load().state, C.emptyState());
  const be = memBackend({ [C.STORAGE_KEY]: '{kaputt' });
  const r = C.createStorage(be).load();
  assert.deepEqual(r.state, C.emptyState());
  assert.match(r.warning, /beschädigt/);
  const backupKey = [...be.m.keys()].find((k) => k.includes('defekt'));
  assert.equal(be.m.get(backupKey), '{kaputt');

  for (const raw of ['null', '42', '"x"', '[]', '{"customers":"nein","orders":{}}']) {
    assert.deepEqual(C.createStorage(memBackend({ [C.STORAGE_KEY]: raw })).load().state, C.emptyState(), raw);
  }
  const mixed = {
    customers: [{ id: 'a', name: 'A' }, { id: 'a', name: 'Dup' }, { id: 5, name: 'X' }, null, { id: 'b', name: '' }],
    orders: [
      { id: 'o1', customerId: 'a', title: 'T', status: 'weird', amountCents: -5, date: 'gestern' },
      { id: 'o2', customerId: 'fehlt', title: 'T' },
      { id: 'o3', customerId: 'a', title: '' },
    ],
  };
  const st = C.createStorage(memBackend({ [C.STORAGE_KEY]: JSON.stringify(mixed) })).load().state;
  assert.equal(st.customers.length, 1);
  assert.equal(st.orders.length, 1);
  assert.equal(st.orders[0].status, 'offen');
  assert.equal(st.orders[0].amountCents, null);
  assert.equal(st.orders[0].date, '');
});

test('Speicher wirft (voll / gesperrt) → saubere Fehlermeldung statt Absturz', () => {
  const be = { getItem() { throw new Error('SecurityError'); }, setItem() { throw new Error('QuotaExceededError'); } };
  const st = C.createStorage(be);
  assert.match(st.load().warning, /nicht verfügbar/);
  const r = st.save(C.emptyState());
  assert.equal(r.ok, false);
  assert.match(r.error, /Speichern fehlgeschlagen/);
});

// ---------- Befunde aus dem Code-Review ----------

// Befund 1: Zwei Tabs – veralteter Dialog darf neuere Änderungen nicht überschreiben.
test('Bearbeiten mit veraltetem Stand → Konflikt statt Überschreiben', () => {
  const { s, mueller } = seeded();
  const o = s.orders[0];
  const elsewhere = C.setOrderStatus(s, o.id, 'abgerechnet', new Date(2030, 0, 1)).state;
  const r = C.updateOrder(elsewhere, o.id, { ...o, description: 'neu' }, undefined, o);
  assert.equal(r.conflict, true);
  assert.equal(r.state, elsewhere);
  const ok = C.updateOrder(s, o.id, { ...o, description: 'neu' }, undefined, o);
  assert.deepEqual(ok.errors, []);
  const c2 = C.updateCustomer(s, mueller.id, { name: 'X' }, mueller).state;
  assert.equal(C.updateCustomer(c2, mueller.id, { name: 'Y' }, mueller).conflict, true);
  assert.match(C.updateOrder(C.deleteOrder(s, o.id).state, o.id, o, undefined, o).errors[0], /nicht gefunden/);
});

// Befund 2: Sicherung schlägt fehl → nichts überschreiben, Meldung ehrlich.
test('Sicherung nicht möglich → Nur-Lese-Modus, Original bleibt', () => {
  const be = memBackend({ [C.STORAGE_KEY]: '{kaputt' });
  const set = be.setItem;
  be.setItem = (k, v) => {
    if (k.includes('defekt')) throw new Error('QuotaExceededError');
    return set(k, v);
  };
  const st = C.createStorage(be);
  const r = st.load();
  assert.equal(r.readOnly, true);
  assert.match(r.warning, /Nur-Lese-Modus/);
  assert.doesNotMatch(r.warning, /gesichert/);
  assert.equal(r.rawBackup, '{kaputt');
  assert.equal(st.save(C.emptyState()).ok, false);
  assert.equal(be.m.get(C.STORAGE_KEY), '{kaputt');
  // Erfolgreiche Sicherung → normal weiter
  const be2 = memBackend({ [C.STORAGE_KEY]: '{kaputt' });
  const st2 = C.createStorage(be2);
  assert.equal(st2.load().readOnly, false);
  assert.ok(st2.save(C.emptyState()).ok);
});

// Befund 7: gültiges JSON mit fremdem Aufbau / neuer Version / verworfenen Einträgen → Warnung + Sicherung.
test('Unverständliche gültige Daten werden gesichert und gemeldet', () => {
  for (const raw of [{ version: 2, customers: [], orders: [] }, { customers: {}, orders: [] }, [], 42,
    { customers: [{ id: 'a', name: 'A' }], orders: [{ id: 'o', customerId: 'fehlt', title: 'T' }] },
    { customers: [{ id: 'a', name: 'A' }], orders: [{ id: 'o', customerId: 'a', title: 'T', amountCents: 12.5 }] }]) {
    const be = memBackend({ [C.STORAGE_KEY]: JSON.stringify(raw) });
    const r = C.createStorage(be).load();
    assert.ok(r.warning, JSON.stringify(raw));
    assert.ok([...be.m.keys()].some((k) => k.includes('defekt')), JSON.stringify(raw));
  }
  const { s } = seeded();
  assert.deepEqual(C.inspectState(JSON.parse(JSON.stringify(s))).problems, [], 'eigene Daten sind problemlos');
});

// Befund 6: Angelegt/Geändert im lokalen Datum und Format TT.MM.JJJJ.
test('CSV: Zeitstempel als lokales Datum TT.MM.JJJJ', () => {
  const local = new Date(2026, 11, 4, 0, 30); // 04.12.2026 00:30 Ortszeit
  assert.equal(C.formatTimestampDate(local.toISOString()), '04.12.2026');
  assert.equal(C.formatTimestampDate('kaputt'), '');
  let st = C.addCustomer(C.emptyState(), { name: 'K' }).state;
  st = C.addOrder(st, { customerId: st.customers[0].id, title: 'T' }, local).state;
  assert.match(C.ordersToCsv(st, st.orders), /"04\.12\.2026";"04\.12\.2026"\r\n$/);
});

// Befund 8: Fremdzeichen im Betrag nicht stillschweigend entfernen.
test('Betrag: € / EUR nur am Rand, Leerzeichen nur als Tausendertrenner', () => {
  for (const bad of ['1€2', '1eur5', '1 5', '12 34,00', '€ 1 €2']) assert.throws(() => C.parseAmount(bad), Error, bad);
  assert.equal(C.parseAmount('€ 12,50'), 1250);
  assert.equal(C.parseAmount('12,50 EUR'), 1250);
  assert.equal(C.parseAmount('1 234 567,89'), 123456789);
  assert.equal(C.parseAmount('1 234,00'), 123400);
});

// Befund 10: Kürzen an Zeichengrenzen und danach trimmen.
test('Kürzen zerreißt keine Emoji-Sequenzen oder Akzente', () => {
  const family = '\u{1F468}‍\u{1F469}‍\u{1F467}';
  const r = C.cleanText('x'.repeat(195) + family, 200);
  assert.equal(r, 'x'.repeat(195));
  assert.equal(C.cleanText('x'.repeat(199) + 'é', 200), 'x'.repeat(199) + 'é', 'NFC macht daraus ein Zeichen');
  assert.equal(C.cleanText('x'.repeat(199) + 'q́', 200), 'x'.repeat(199));
  assert.equal(C.cleanText('aa ' + 'b'.repeat(10), 3), 'aa');
});
