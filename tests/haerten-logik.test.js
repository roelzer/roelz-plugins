'use strict';
// Härtungstests Logik (Fertigstellung) – schließen Lücken aus dem Abnahme-Bericht.
// Nur über die öffentliche Schnittstelle aus docs/SCHNITTSTELLE.md. Erwartete Werte von Hand
// aus Lastenheft/Schnittstelle hergeleitet. Feste Uhr (jetzt übergeben), fester Zufall (Seed 42).

const { test } = require('node:test');
const { strict: assert } = require('node:assert');
const { spawnSync } = require('node:child_process');
const L = require('../app/logik.js');

const JETZT = new Date('2027-05-10T09:30:00Z');
// Zeitgrenze je Test: eine Endlosschleife (z. B. Nummernvergabe nach 999) wird rot statt hängen zu bleiben.
const ZEIT = { timeout: 20000 };
const KUNDE_FELDER = ['adresse', 'angelegt', 'email', 'id', 'name', 'notiz', 'telefon'];
const AUFTRAG_FELDER = ['angelegt', 'beschreibung', 'betragCent', 'geaendert', 'id', 'kundeId', 'nummer', 'status', 'termin', 'titel'];

// Fester Zufall (mulberry32), damit jeder Lauf dieselben Fälle prüft.
function zufall(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Strenger CSV-Leser (BOM, ";", CRLF als Zeilenende, "" verdoppelt). */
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
      if (s[i + 1] !== '\n') throw new Error('CR ohne LF außerhalb von Anführungszeichen');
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

/** Sicherungstext mit frei wählbaren (auch ungetrimmten) Feldern – so kommen Tab/CR am Anfang an der Eingabe-Trimmung vorbei. */
function sicherung({ kunden, auftraege, naechsteNummer = { 2027: 2 }, extra = {} }) {
  return JSON.stringify({ version: 1, naechsteNummer, kunden, auftraege, ...extra });
}
function rohKunde(id, name, mehr = {}) {
  return { id, name, telefon: '', email: '', adresse: '', notiz: '', angelegt: '2027-05-01T08:00:00.000Z', ...mehr };
}
function rohAuftrag(id, nummer, kundeId, titel, mehr = {}) {
  return {
    id, nummer, kundeId, titel, beschreibung: '', status: 'offen', termin: '', betragCent: null,
    angelegt: '2027-05-01T08:00:00.000Z', geaendert: '2027-05-01T08:00:00.000Z', ...mehr,
  };
}

/** Ergebnis einer Wiederherstellung als Text: entweder „abgelehnt: <Meldung>“ oder die nächste vergebene Nummer. */
function naechsteNummerNachSicherung(text) {
  let z;
  try { z = L.sicherungPruefen(text).zustand; } catch (e) {
    assert.ok(e instanceof Error);
    return 'abgelehnt';
  }
  const kundeId = z.kunden[0].id;
  return L.auftragAnlegen(z, { kundeId, titel: 'Neu nach Sicherung' }, JETZT).auftrag.nummer;
}

// ---------------------------------------------------------------- A6 Formelschutz Tab / CR

test('A6: Tab und Wagenrücklauf am Feldanfang bekommen ein vorangestelltes Hochkomma (Auftrags-CSV)', ZEIT, () => {
  const text = sicherung({
    kunden: [rohKunde('k1', '\t=SUMME(A1:A9)')],
    auftraege: [rohAuftrag('a1', '2027-001', 'k1', '\r=1+1', { beschreibung: '\t@Befehl' })],
  });
  const z = L.sicherungPruefen(text).zustand;
  const csv = L.csvAuftraege(z, z.auftraege);
  // Von Hand: Tab-Feld ohne Sonderzeichen → nur Hochkomma; CR-Feld → Hochkomma UND Anführungszeichen (enthält CR).
  assert.ok(csv.includes(";'\t=SUMME(A1:A9);"), 'Kunde mit Tab: ' + JSON.stringify(csv));
  assert.ok(csv.includes(';"\'\r=1+1";'), 'Titel mit CR: ' + JSON.stringify(csv));
  assert.ok(csv.includes(";'\t@Befehl;"), 'Beschreibung mit Tab: ' + JSON.stringify(csv));
  const zeilen = csvLesen(csv);
  assert.deepEqual(zeilen[1].slice(0, 4), ['2027-001', "'\t=SUMME(A1:A9)", "'\r=1+1", "'\t@Befehl"]);
});

test('A6: Tab und Wagenrücklauf am Feldanfang bekommen ein Hochkomma (Kunden-CSV, alle Spalten)', ZEIT, () => {
  const text = sicherung({
    kunden: [rohKunde('k1', '\tName', { telefon: '\r0761', email: '\t-x@example.de', adresse: '\r\nWeg 1', notiz: '\t+notiz' })],
    auftraege: [],
  });
  const z = L.sicherungPruefen(text).zustand;
  const zeilen = csvLesen(L.csvKunden(z, z.kunden));
  assert.deepEqual(zeilen[1], ["'\tName", "'\r0761", "'\t-x@example.de", "'\r\nWeg 1", "'\t+notiz", '0']);
});

test('A6: Formel nach eingegebenem Tab wird über die normale Eingabe ebenfalls geschützt', ZEIT, () => {
  const { zustand } = L.kundeAnlegen(L.leererZustand(), { name: '\t=HYPERLINK("http://x";"klick")' }, JETZT);
  const csv = L.csvKunden(zustand, zustand.kunden);
  // Eingabe wird getrimmt → beginnt mit "=" → Hochkomma; enthält ; und " → in Anführungszeichen, " verdoppelt.
  assert.ok(csv.includes('\r\n"\'=HYPERLINK(""http://x"";""klick"")";'), JSON.stringify(csv));
});

test('A6: Eigenschaft – 400 Felder: genau bei = + - @ Tab CR am Anfang ein Hochkomma, sonst Inhalt unverändert', ZEIT, () => {
  const r = zufall(42);
  const gefaehrlich = ['=', '+', '-', '@', '\t', '\r'];
  const harmlos = ['a', 'Z', '1', ' ', '\n', '"', ';', "'", 'ä', '#', '%', '(', '€'];
  const innen = ['x', ' ', ';', '"', '\r\n', '\n', '=', '\t', 'ü', '1', ','];
  const faelle = [];
  for (let i = 0; i < 400; i++) {
    const istGefaehrlich = i % 2 === 0;
    const quelle = istGefaehrlich ? gefaehrlich : harmlos;
    let s = quelle[Math.floor(r() * quelle.length)];
    const laenge = Math.floor(r() * 8);
    for (let j = 0; j < laenge; j++) s += innen[Math.floor(r() * innen.length)];
    faelle.push(s);
  }
  // Grenzfälle ausdrücklich
  faelle.push('=', '\t', '\r', "'=", ' =', 'a=1', '-5', '@');
  const kunden = faelle.map((s, i) => rohKunde('k' + i, 'K' + String(i).padStart(4, '0'), { notiz: s }));
  const z = L.sicherungPruefen(sicherung({ kunden, auftraege: [] })).zustand;
  const zeilen = csvLesen(L.csvKunden(z, z.kunden));
  assert.equal(zeilen.length, faelle.length + 1);
  const nachName = new Map(zeilen.slice(1).map((zl) => [zl[0], zl[4]]));
  faelle.forEach((s, i) => {
    const erwartet = /^[=+\-@\t\r]/.test(s) ? "'" + s : s;
    assert.equal(nachName.get('K' + String(i).padStart(4, '0')), erwartet, 'Fall ' + i + ': ' + JSON.stringify(s));
  });
});

// ---------------------------------------------------------------- A2 Nummer nach 999

// Die Nummernvergabe läuft in einem eigenen Prozess mit Zeitgrenze: eine synchrone Endlosschleife
// (z. B. Nummer 1000 → „000“, danach sind alle dreistelligen Nummern belegt) blockiert sonst den Testlauf.
function nummernImEigenenProzess(anzahl) {
  const code = `
    const L = require(${JSON.stringify(require.resolve('../app/logik.js'))});
    const jetzt = new Date(${JSON.stringify(JETZT.toISOString())});
    let z = L.kundeAnlegen(L.leererZustand(), { name: 'Dauerkunde' }, jetzt).zustand;
    const kundeId = z.kunden[0].id;
    const nummern = [];
    for (let i = 1; i <= ${anzahl}; i++) {
      const r = L.auftragAnlegen(z, { kundeId, titel: 'A' + i }, jetzt);
      z = r.zustand;
      nummern.push(r.auftrag.nummer);
    }
    process.stdout.write(JSON.stringify(nummern));`;
  const erg = spawnSync(process.execPath, ['-e', code], { timeout: 15000, encoding: 'utf8' });
  assert.equal(erg.signal, null, 'Nummernvergabe hängt (nach 15 s abgebrochen) – vermutlich Endlosschleife');
  assert.equal(erg.status, 0, erg.stderr);
  return JSON.parse(erg.stdout);
}

test('A2: nach 2027-999 geht es eindeutig und fortlaufend weiter (1000, 1001), kein Überlauf auf 000', ZEIT, () => {
  const nummern = nummernImEigenenProzess(1001);
  assert.equal(nummern.length, 1001);
  assert.equal(nummern[0], '2027-001');
  assert.equal(nummern[98], '2027-099');
  assert.equal(nummern[998], '2027-999');
  assert.equal(new Set(nummern).size, 1001, 'Nummern doppelt vergeben');
  nummern.forEach((n, i) => {
    assert.match(n, /^2027-\d{3,}$/);
    assert.equal(Number(n.slice(5)), i + 1, 'Nummer ' + n + ' an Stelle ' + (i + 1));
  });
});

test('A2: nach 999 Aufträgen und Löschen des letzten wird 999 nicht wiederverwendet', ZEIT, () => {
  let z = L.kundeAnlegen(L.leererZustand(), { name: 'Dauerkunde' }, JETZT).zustand;
  const kundeId = z.kunden[0].id;
  let letzter;
  for (let i = 1; i <= 999; i++) {
    const r = L.auftragAnlegen(z, { kundeId, titel: 'A' + i }, JETZT);
    z = r.zustand; letzter = r.auftrag;
  }
  assert.equal(letzter.nummer, '2027-999');
  z = L.auftragLoeschen(z, letzter.id);
  const neu = L.auftragAnlegen(z, { kundeId, titel: 'Nach Löschen' }, JETZT).auftrag;
  assert.notEqual(neu.nummer, '2027-999');
  assert.equal(Number(neu.nummer.slice(5)), 1000);
});

test('A2: Sicherung mit unsinnigem Zähler (Text, negativ, Bruch, Objekt) führt nie zu einer kaputten Nummer', ZEIT, () => {
  for (const zaehler of ['abc', -5, 1.5, null, {}, [], '7x', true, 0, 'Infinity']) {
    const text = sicherung({
      kunden: [rohKunde('k1', 'Kunde')],
      auftraege: [rohAuftrag('a1', '2027-001', 'k1', 'Alt')],
      naechsteNummer: { 2027: zaehler },
    });
    const ergebnis = naechsteNummerNachSicherung(text);
    // Erlaubt: Datei wird abgelehnt ODER die nächste Nummer ist gültig und nicht schon vergeben.
    assert.match(ergebnis, /^(abgelehnt|2027-\d{3,})$/, 'Zähler ' + JSON.stringify(zaehler) + ' → ' + ergebnis);
    assert.notEqual(ergebnis, '2027-001', 'Zähler ' + JSON.stringify(zaehler) + ': Nummer doppelt');
  }
});

test('A2: Sicherung mit riesigem Zähler (1e21, 2^53) – zwei neue Aufträge bekommen gültige, verschiedene Nummern oder die Datei wird abgelehnt; nichts hängt', ZEIT, () => {
  for (const zaehler of [1e21, 9007199254740992]) {
    const text = JSON.stringify({ version: 1, naechsteNummer: { 2027: zaehler }, kunden: [rohKunde('k1', 'Kunde')], auftraege: [] });
    // Eigener Prozess mit Zeitgrenze: eine synchrone Endlosschleife würde sonst den ganzen Testlauf blockieren.
    const code = `
      const L = require(${JSON.stringify(require.resolve('../app/logik.js'))});
      const jetzt = new Date(${JSON.stringify(JETZT.toISOString())});
      let z = null;
      try { z = L.sicherungPruefen(${JSON.stringify(text)}).zustand; } catch (e) { z = null; }
      let ausgabe = ['abgelehnt'];
      if (z !== null) {
        const r1 = L.auftragAnlegen(z, { kundeId: 'k1', titel: 'eins' }, jetzt);
        const r2 = L.auftragAnlegen(r1.zustand, { kundeId: 'k1', titel: 'zwei' }, jetzt);
        ausgabe = [r1.auftrag.nummer, r2.auftrag.nummer];
      }
      process.stdout.write(JSON.stringify(ausgabe));`;
    const erg = spawnSync(process.execPath, ['-e', code], { timeout: 8000, encoding: 'utf8' });
    assert.equal(erg.signal, null, 'Zähler ' + zaehler + ': Anlegen hängt (Endlosschleife, nach 8 s abgebrochen)');
    assert.equal(erg.status, 0, erg.stderr);
    const nummern = JSON.parse(erg.stdout);
    const gueltig = nummern[0] === 'abgelehnt' ||
      (nummern.every((n) => /^2027-\d{3,}$/.test(n)) && nummern[0] !== nummern[1]);
    assert.equal(gueltig, true, 'Zähler ' + zaehler + ' → ' + JSON.stringify(nummern));
  }
});

test('A2: Sicherung ohne Zähler, aber mit vorhandener Nummer 2027-999 – neue Nummer ist nicht doppelt', ZEIT, () => {
  const text = sicherung({
    kunden: [rohKunde('k1', 'Kunde')],
    auftraege: [rohAuftrag('a1', '2027-999', 'k1', 'Alt'), rohAuftrag('a2', '2027-001', 'k1', 'Alt 2')],
    naechsteNummer: {},
  });
  const ergebnis = naechsteNummerNachSicherung(text);
  assert.match(ergebnis, /^2027-\d{3,}$/);
  assert.ok(!['2027-999', '2027-001'].includes(ergebnis), ergebnis);
});

// ---------------------------------------------------------------- A10 Fremdfelder und __proto__

test('A10: Wiederherstellen übernimmt nur Felder des Datenmodells – Fremdfelder werden verworfen', ZEIT, () => {
  const text = sicherung({
    kunden: [rohKunde('k1', 'Hanna Vogt', { rolle: 'admin', html: '<img src=x onerror=alert(1)>', telefon: 12345 })],
    auftraege: [rohAuftrag('a1', '2027-001', 'k1', 'Fenster', { geheim: 1, rabattProzent: 99, betragCent: 4200 })],
    extra: { nutzer: [{ name: 'root' }], skript: 'alert(1)' },
  });
  const z = L.sicherungPruefen(text).zustand;
  assert.deepEqual(Object.keys(z).sort(), ['auftraege', 'kunden', 'naechsteNummer', 'version']);
  assert.deepEqual(Object.keys(z.kunden[0]).sort(), KUNDE_FELDER);
  assert.deepEqual(Object.keys(z.auftraege[0]).sort(), AUFTRAG_FELDER);
  assert.equal(z.kunden[0].name, 'Hanna Vogt');
  assert.equal(z.auftraege[0].betragCent, 4200);
  // Telefon als Zahl ist kein Text des Datenmodells → darf nicht als Zahl durchrutschen
  assert.equal(typeof z.kunden[0].telefon, 'string');
});

test('A10: __proto__ in der Sicherung verändert keine fremden Objekte (keine Prototype-Pollution)', ZEIT, () => {
  const text = '{"version":1,"__proto__":{"verseucht":"ja"},' +
    '"naechsteNummer":{"__proto__":{"2027":41,"verseucht":"ja"}},' +
    '"kunden":[{"id":"k1","name":"Ilse","__proto__":{"verseucht":"ja","name":"Falsch"}}],' +
    '"auftraege":[{"id":"a1","nummer":"2027-001","kundeId":"k1","titel":"T","status":"offen","__proto__":{"status":"abgerechnet"}}]}';
  const z = L.sicherungPruefen(text).zustand;
  assert.equal(({}).verseucht, undefined, 'Object.prototype wurde verändert');
  assert.equal(Object.prototype.hasOwnProperty.call(Object.prototype, 'verseucht'), false);
  assert.equal('verseucht' in z, false);
  assert.equal('verseucht' in z.kunden[0], false);
  assert.equal('verseucht' in z.naechsteNummer, false);
  assert.equal(Object.getPrototypeOf(z.naechsteNummer), Object.prototype, 'Zähler hat untergeschobenen Prototyp');
  assert.equal(Object.getPrototypeOf(z.kunden[0]), Object.prototype);
  assert.equal(z.kunden[0].name, 'Ilse');
  assert.equal(z.auftraege[0].status, 'offen');
  // Nächste Nummer nach Wiederherstellen: 2027-002 (001 ist vergeben), nicht aus dem untergeschobenen Zähler 41
  assert.equal(L.auftragAnlegen(z, { kundeId: 'k1', titel: 'Neu' }, JETZT).auftrag.nummer, '2027-002');
});

test('A7: __proto__ im Browserspeicher – zustandLaden verändert keine fremden Objekte', ZEIT, () => {
  const text = '{"version":1,"__proto__":{"verseucht2":1},"naechsteNummer":{"__proto__":{"verseucht2":1}},"kunden":[],"auftraege":[]}';
  const erg = L.zustandLaden(text);
  assert.equal(({}).verseucht2, undefined);
  assert.equal('verseucht2' in erg.zustand.naechsteNummer, false);
  assert.deepEqual(erg.zustand.kunden, []);
});

test('A10: Auftrag mit Kunden-Verweis auf eingebaute Objektnamen (constructor, toString, __proto__ …) wird als unbekannter Kunde abgelehnt', ZEIT, () => {
  for (const kundeId of ['constructor', 'toString', '__proto__', 'hasOwnProperty', 'valueOf', 'isPrototypeOf']) {
    const text = sicherung({ kunden: [rohKunde('k1', 'Echt')], auftraege: [rohAuftrag('a1', '2027-001', kundeId, 'Verwaist')] });
    assert.throws(() => L.sicherungPruefen(text), /unbekannten Kunden/, 'kundeId ' + kundeId);
    const geladen = L.zustandLaden(text);
    assert.match(String(geladen.fehler), /unbekannten Kunden/, 'zustandLaden kundeId ' + kundeId);
  }
});

test('A10: Kunde mit der Kennung "__proto__" ist ein gewöhnlicher Kunde und wird vollständig wiederhergestellt', ZEIT, () => {
  const text = sicherung({ kunden: [rohKunde('__proto__', 'Sonderfall GmbH')], auftraege: [rohAuftrag('a1', '2027-001', '__proto__', 'Dach')] });
  const z = L.sicherungPruefen(text).zustand;
  assert.equal(z.kunden.length, 1);
  assert.equal(z.kunden[0].id, '__proto__');
  assert.deepEqual(L.auftraegeVonKunde(z, '__proto__').map((a) => a.titel), ['Dach']);
});

test('A10: doppelte Auftrags-Kennung in der Sicherung führt nicht dazu, dass Löschen eines Auftrags zwei entfernt', ZEIT, () => {
  const text = sicherung({
    kunden: [rohKunde('k1', 'Kunde')],
    auftraege: [rohAuftrag('gleich', '2027-001', 'k1', 'Erster'), rohAuftrag('gleich', '2027-002', 'k1', 'Zweiter')],
  });
  let z;
  let abgelehnt = false;
  try { z = L.sicherungPruefen(text).zustand; } catch (e) { abgelehnt = true; }
  // Erlaubt: abgelehnt ODER nach Wiederherstellen sind alle Kennungen eindeutig.
  const eindeutig = abgelehnt || new Set(z.auftraege.map((a) => a.id)).size === z.auftraege.length;
  assert.equal(eindeutig, true, 'doppelte Kennungen übernommen – Löschen trifft dann beide Aufträge');
});

test('A10: Eigenschaft – 200 zufällig über die Schnittstelle erzeugte Zustände überstehen Sichern und Wiederherstellen unverändert', ZEIT, () => {
  const r = zufall(42);
  const zeichen = ['a', 'Ö', 'ß', ' ', ';', '"', '\n', '\t', '=', '€', '<', '>', '&', "'", '\\', '1'];
  const wort = () => { let s = 'x'; const n = Math.floor(r() * 10); for (let i = 0; i < n; i++) s += zeichen[Math.floor(r() * zeichen.length)]; return s + 'y'; };
  for (let fall = 0; fall < 200; fall++) {
    let z = L.leererZustand();
    const nk = 1 + Math.floor(r() * 4);
    for (let i = 0; i < nk; i++) z = L.kundeAnlegen(z, { name: wort(), telefon: wort(), email: wort(), adresse: wort(), notiz: wort() }, JETZT).zustand;
    const na = Math.floor(r() * 6);
    for (let i = 0; i < na; i++) {
      const k = z.kunden[Math.floor(r() * z.kunden.length)];
      const betrag = r() < 0.3 ? '' : String(Math.floor(r() * 100000)) + ',' + String(Math.floor(r() * 100)).padStart(2, '0');
      const res = L.auftragAnlegen(z, { kundeId: k.id, titel: wort(), beschreibung: wort(), termin: r() < 0.5 ? '' : '2027-12-31', betrag }, JETZT);
      z = res.zustand;
      if (r() < 0.5) z = L.statusSetzen(z, res.auftrag.id, L.STATUS[Math.floor(r() * 4)], JETZT);
    }
    if (z.auftraege.length && r() < 0.3) z = L.auftragLoeschen(z, z.auftraege[0].id);
    const zurueck = L.sicherungPruefen(JSON.stringify(z)).zustand;
    assert.deepEqual(zurueck, z, 'Fall ' + fall);
    const geladen = L.zustandLaden(JSON.stringify(z));
    assert.equal(geladen.fehler, null);
    assert.deepEqual(geladen.zustand, z, 'Laden Fall ' + fall);
    // Nach Wiederherstellen dieselbe nächste Nummer wie ohne Umweg
    const kid = z.kunden[0].id;
    assert.equal(L.auftragAnlegen(zurueck, { kundeId: kid, titel: 't' }, JETZT).auftrag.nummer,
      L.auftragAnlegen(z, { kundeId: kid, titel: 't' }, JETZT).auftrag.nummer, 'Nummer Fall ' + fall);
  }
});
