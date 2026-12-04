'use strict';
// Verdeckte Abnahmetests – Logikmodul HWLogik (A1–A8, A10)
// Grundlage: docs/lastenheft.md und docs/SCHNITTSTELLE.md. Nur öffentliche Schnittstelle.
// Alle erwarteten Werte sind von Hand aus den Anforderungen hergeleitet.
// Keine echte Uhrzeit (jetzt wird immer übergeben), Zufall nur mit fester Quelle (Seed 42).

const { test } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');

const L = require(path.join(__dirname, '../../app/logik.js'));

// ---------------------------------------------------------------- Hilfen

/** Feste Zeitpunkte mitten im Jahr – unabhängig von der Zeitzone im richtigen Jahr. */
function zeit(jahr, minute = 0) {
  return new Date(Date.UTC(jahr, 5, 15, 12, 0, 0) + minute * 60000);
}
const T1 = zeit(2027, 0);
const T2 = zeit(2027, 10);
const T3 = zeit(2027, 20);

/** Feste Zufallsquelle (mulberry32), entspricht random.Random(42). */
function zufall(seed) {
  let a = seed >>> 0;
  const r = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  r.int = (min, max) => min + Math.floor(r() * (max - min + 1));
  r.wahl = (liste) => liste[Math.floor(r() * liste.length)];
  return r;
}

function tiefFrieren(o) {
  if (o && typeof o === 'object' && !Object.isFrozen(o)) {
    Object.freeze(o);
    for (const k of Object.keys(o)) tiefFrieren(o[k]);
  }
  return o;
}

/** Prüft: echte Error-Instanz mit lesbarer (nicht leerer, nicht technischer) Meldung. */
function istMeldung(e) {
  assert.ok(e instanceof Error, 'erwartet: Error-Instanz, war: ' + String(e));
  assert.equal(typeof e.message, 'string');
  assert.ok(e.message.trim().length >= 5, 'Meldung zu kurz: "' + e.message + '"');
  assert.doesNotMatch(e.message, /undefined|null|TypeError|Cannot read|is not a function/);
  return true;
}

function nbspNormal(s) {
  return s.replace(/[  ]/g, ' ');
}

/** Unabhängige deutsche Schreibweise für Cent-Beträge: 123450 -> "1.234,50". */
function deutsch(cent, { punkte = true } = {}) {
  const euro = Math.floor(cent / 100);
  const ct = cent % 100;
  let e = String(euro);
  if (punkte) {
    let mit = '';
    while (e.length > 3) {
      mit = '.' + e.slice(-3) + mit;
      e = e.slice(0, -3);
    }
    e = e + mit;
  }
  return e + ',' + String(ct).padStart(2, '0');
}

/**
 * Strenger CSV-Leser (Excel-deutsch): Trenner ";", Zeilenende nur CRLF, Felder in "" mit verdoppelten ".
 * Wirft bei LF ohne CR außerhalb von Anführungszeichen oder bei falscher Maskierung.
 */
function csvLesen(text) {
  assert.equal(text.charCodeAt(0), 0xfeff, 'CSV muss mit BOM beginnen');
  const s = text.slice(1);
  const zeilen = [];
  let zeile = [];
  let feld = '';
  let inQ = false;
  let nachQ = false;
  let feldBegonnen = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (inQ) {
      if (c === '"') {
        if (s[i + 1] === '"') { feld += '"'; i++; } else { inQ = false; nachQ = true; }
      } else {
        feld += c;
      }
      continue;
    }
    if (c === ';') { zeile.push(feld); feld = ''; nachQ = false; feldBegonnen = false; continue; }
    if (c === '\r') {
      if (s[i + 1] !== '\n') throw new Error('CR ohne LF an Position ' + i);
      zeile.push(feld); zeilen.push(zeile);
      zeile = []; feld = ''; nachQ = false; feldBegonnen = false; i++;
      continue;
    }
    if (c === '\n') throw new Error('Zeilenende ohne CR an Position ' + i);
    if (nachQ) throw new Error('Zeichen nach schließendem Anführungszeichen an Position ' + i);
    if (c === '"') {
      if (feldBegonnen) throw new Error('Unmaskiertes Anführungszeichen an Position ' + i);
      inQ = true; feldBegonnen = true;
      continue;
    }
    feld += c; feldBegonnen = true;
  }
  if (inQ) throw new Error('Offenes Anführungszeichen');
  if (feld !== '' || zeile.length > 0) { zeile.push(feld); zeilen.push(zeile); }
  return zeilen;
}

const KOPF_AUFTRAEGE = ['Nummer', 'Kunde', 'Titel', 'Beschreibung', 'Status', 'Termin', 'Betrag (EUR)', 'Angelegt'];
const KOPF_KUNDEN = ['Name', 'Telefon', 'E-Mail', 'Adresse', 'Notiz', 'Aufträge'];

function kunde(z, daten, jetzt = T1) {
  return L.kundeAnlegen(z, daten, jetzt);
}
function auftrag(z, daten, jetzt = T1) {
  return L.auftragAnlegen(z, daten, jetzt);
}
function ids(liste) {
  return liste.map((x) => x.id);
}

/** Ausgangslage mit 3 Kunden, 5 Aufträgen (verschiedene angelegt-Zeiten). */
function testbetrieb() {
  let z = L.leererZustand();
  let r;
  r = kunde(z, { name: 'Hannelore Brückner', telefon: '0761 445566', email: 'h.brueckner@example.de', adresse: 'Lindenweg 4, 79100 Freiburg', notiz: 'Hund im Hof' }); z = r.zustand; const brueckner = r.kunde;
  r = kunde(z, { name: 'Bäckerei Özdemir', telefon: '07633 9988', email: 'info@oezdemir-backt.de', adresse: 'Marktplatz 2, 79219 Staufen', notiz: '' }); z = r.zustand; const oezdemir = r.kunde;
  r = kunde(z, { name: 'Gerd Achterberg', telefon: '0151 7000123', email: 'gerd@achterberg.example', adresse: 'Am Bach 9, 77933 Lahr', notiz: '' }); z = r.zustand; const achter = r.kunde;
  r = auftrag(z, { kundeId: brueckner.id, titel: 'Badsanierung', beschreibung: 'Fliesen erneuern, Dusche ebenerdig', termin: '2027-07-01', betrag: '4.800,00' }, zeit(2027, 1)); z = r.zustand; const a1 = r.auftrag;
  r = auftrag(z, { kundeId: oezdemir.id, titel: 'Backofen-Abzug', beschreibung: 'Edelstahlrohr (alt) tauschen', termin: '', betrag: '' }, zeit(2027, 2)); z = r.zustand; const a2 = r.auftrag;
  r = auftrag(z, { kundeId: brueckner.id, titel: 'Dachrinne reinigen', beschreibung: 'Laub entfernen', termin: '2027-09-15', betrag: 180 }, zeit(2027, 3)); z = r.zustand; const a3 = r.auftrag;
  r = auftrag(z, { kundeId: achter.id, titel: 'Heizung warten', beschreibung: 'Brenner prüfen, Filter tauschen', termin: '2027-10-02', betrag: '235,5' }, zeit(2027, 4)); z = r.zustand; const a4 = r.auftrag;
  r = auftrag(z, { kundeId: oezdemir.id, titel: 'Lüftung Verkaufsraum', beschreibung: 'Angebot erstellen', termin: '', betrag: '' }, zeit(2027, 5)); z = r.zustand; const a5 = r.auftrag;
  return { z, brueckner, oezdemir, achter, a1, a2, a3, a4, a5 };
}

// ---------------------------------------------------------------- A1 Kunden

test('A1: Kunde mit allen Feldern anlegen – Werte gespeichert, Texte getrimmt, angelegt = jetzt', () => {
  const z0 = L.leererZustand();
  const { zustand, kunde: k } = L.kundeAnlegen(z0, {
    name: '  Josef Köhler-Straßer  ', telefon: ' 0711 123 45 ', email: ' jk@example.de ', adresse: ' Talstraße 7, 72070 Tübingen ', notiz: ' Schlüssel beim Nachbarn ',
  }, T1);
  assert.equal(typeof k.id, 'string');
  assert.ok(k.id.length > 0, 'id darf nicht leer sein');
  assert.equal(k.name, 'Josef Köhler-Straßer');
  assert.equal(k.telefon, '0711 123 45');
  assert.equal(k.email, 'jk@example.de');
  assert.equal(k.adresse, 'Talstraße 7, 72070 Tübingen');
  assert.equal(k.notiz, 'Schlüssel beim Nachbarn');
  assert.equal(new Date(k.angelegt).getTime(), T1.getTime());
  assert.equal(zustand.kunden.length, 1);
  assert.deepEqual(zustand.kunden[0], k);
  assert.deepEqual(zustand.auftraege, []);
});

test('A1: nur Name angegeben – übrige Felder sind leere Texte', () => {
  const { kunde: k } = L.kundeAnlegen(L.leererZustand(), { name: 'Ida' }, T1);
  assert.equal(k.name, 'Ida');
  assert.equal(k.telefon, '');
  assert.equal(k.email, '');
  assert.equal(k.adresse, '');
  assert.equal(k.notiz, '');
});

test('A1: ohne Namen (leer, Leerzeichen, fehlend) wird nicht gespeichert, Fehler mit verständlicher Meldung', () => {
  const z0 = tiefFrieren(L.leererZustand());
  for (const daten of [{ name: '' }, { name: '   ' }, { name: '\t\n ' }, { telefon: '0761 1' }, {}]) {
    assert.throws(() => L.kundeAnlegen(z0, daten, T1), istMeldung, 'Daten: ' + JSON.stringify(daten));
  }
  assert.deepEqual(z0.kunden, []);
});

test('A1: zwei Kunden mit gleichem Namen bekommen verschiedene IDs', () => {
  let r = L.kundeAnlegen(L.leererZustand(), { name: 'Meier' }, T1);
  const a = r.kunde;
  r = L.kundeAnlegen(r.zustand, { name: 'Meier' }, T2);
  assert.notEqual(r.kunde.id, a.id);
  assert.equal(r.zustand.kunden.length, 2);
});

test('A1: kundeAendern ändert Felder, id und angelegt bleiben, andere Kunden unverändert', () => {
  const { z, brueckner, oezdemir } = testbetrieb();
  const neu = L.kundeAendern(z, brueckner.id, {
    name: ' Hannelore Brückner-Wolf ', telefon: '0761 000', email: 'hbw@example.de', adresse: 'Neuer Weg 1, 79100 Freiburg', notiz: '',
  });
  const k = neu.kunden.find((x) => x.id === brueckner.id);
  assert.equal(k.name, 'Hannelore Brückner-Wolf');
  assert.equal(k.telefon, '0761 000');
  assert.equal(k.email, 'hbw@example.de');
  assert.equal(k.adresse, 'Neuer Weg 1, 79100 Freiburg');
  assert.equal(k.notiz, '');
  assert.equal(k.angelegt, brueckner.angelegt);
  assert.equal(neu.kunden.length, 3);
  assert.deepEqual(neu.kunden.find((x) => x.id === oezdemir.id), oezdemir);
  assert.deepEqual(neu.auftraege, z.auftraege);
});

test('A1: kundeAendern mit leerem Namen oder unbekannter id wirft', () => {
  const { z, brueckner } = testbetrieb();
  tiefFrieren(z);
  assert.throws(() => L.kundeAendern(z, brueckner.id, { name: '  ', telefon: '', email: '', adresse: '', notiz: '' }), istMeldung);
  assert.throws(() => L.kundeAendern(z, 'gibt-es-nicht', { name: 'X', telefon: '', email: '', adresse: '', notiz: '' }), istMeldung);
  assert.equal(z.kunden.find((x) => x.id === brueckner.id).name, 'Hannelore Brückner');
});

test('A1: Kunde ohne Aufträge löschen entfernt genau diesen Kunden', () => {
  let z = L.leererZustand();
  let r = kunde(z, { name: 'Anna' }); z = r.zustand; const anna = r.kunde;
  r = kunde(z, { name: 'Bert' }); z = r.zustand; const bert = r.kunde;
  const neu = L.kundeLoeschen(z, anna.id, {});
  assert.deepEqual(ids(neu.kunden), [bert.id]);
  const neu2 = L.kundeLoeschen(z, anna.id);
  assert.deepEqual(ids(neu2.kunden), [bert.id]);
});

// ---------------------------------------------------------------- A2 Aufträge

test('A2: Auftrag mit allen Feldern anlegen – Felder, Betrag in Cent, Zeitstempel = jetzt', () => {
  let r = kunde(L.leererZustand(), { name: 'Frieda Lang' });
  const k = r.kunde;
  r = L.auftragAnlegen(r.zustand, { kundeId: k.id, titel: '  Wasserhahn tauschen ', beschreibung: 'Küche, tropft', termin: '2027-04-09', betrag: '1.234,50' }, T2);
  const a = r.auftrag;
  assert.equal(typeof a.id, 'string');
  assert.ok(a.id.length > 0);
  assert.equal(a.kundeId, k.id);
  assert.equal(a.titel, 'Wasserhahn tauschen');
  assert.equal(a.beschreibung, 'Küche, tropft');
  assert.equal(a.termin, '2027-04-09');
  assert.equal(a.betragCent, 123450);
  assert.equal(a.status, 'offen');
  assert.equal(a.nummer, '2027-001');
  assert.equal(new Date(a.angelegt).getTime(), T2.getTime());
  assert.equal(new Date(a.geaendert).getTime(), T2.getTime());
  assert.deepEqual(r.zustand.auftraege, [a]);
});

test('A2: Nummern JJJJ-NNN fortlaufend ab 001, dreistellig mit Nullen', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  let z = r.zustand;
  const nummern = [];
  for (let i = 0; i < 12; i++) {
    r = auftrag(z, { kundeId: kid, titel: 'A' + i }, zeit(2028, i));
    z = r.zustand;
    nummern.push(r.auftrag.nummer);
  }
  assert.deepEqual(nummern, ['2028-001', '2028-002', '2028-003', '2028-004', '2028-005', '2028-006',
    '2028-007', '2028-008', '2028-009', '2028-010', '2028-011', '2028-012']);
});

test('A2: Nummern zählen je Jahr getrennt (Jahr aus jetzt)', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  let z = r.zustand;
  const folge = [];
  for (const jahr of [2026, 2027, 2026, 2031, 2027, 2026]) {
    r = auftrag(z, { kundeId: kid, titel: 'x' }, zeit(jahr));
    z = r.zustand;
    folge.push(r.auftrag.nummer);
  }
  assert.deepEqual(folge, ['2026-001', '2027-001', '2026-002', '2031-001', '2027-002', '2026-003']);
});

test('A2: Nummer wird nach Löschen nie wiederverwendet (letzter gelöscht, alle gelöscht)', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  let z = r.zustand;
  const angelegt = [];
  for (let i = 0; i < 3; i++) { r = auftrag(z, { kundeId: kid, titel: 't' + i }, zeit(2027, i)); z = r.zustand; angelegt.push(r.auftrag); }
  z = L.auftragLoeschen(z, angelegt[2].id); // 2027-003 weg
  r = auftrag(z, { kundeId: kid, titel: 'neu' }, zeit(2027, 5)); z = r.zustand;
  assert.equal(r.auftrag.nummer, '2027-004');
  for (const a of z.auftraege.slice()) z = L.auftragLoeschen(z, a.id);
  assert.equal(z.auftraege.length, 0);
  r = auftrag(z, { kundeId: kid, titel: 'nach allem' }, zeit(2027, 6));
  assert.equal(r.auftrag.nummer, '2027-005');
});

test('A2: Nummer nach Löschen eines Kunden samt Aufträgen nicht wiederverwendet', () => {
  let z = L.leererZustand();
  let r = kunde(z, { name: 'Weg' }); z = r.zustand; const weg = r.kunde;
  r = kunde(z, { name: 'Bleibt' }); z = r.zustand; const bleibt = r.kunde;
  r = auftrag(z, { kundeId: weg.id, titel: 'a' }, zeit(2027, 1)); z = r.zustand;
  r = auftrag(z, { kundeId: weg.id, titel: 'b' }, zeit(2027, 2)); z = r.zustand;
  z = L.kundeLoeschen(z, weg.id, { mitAuftraegen: true });
  r = auftrag(z, { kundeId: bleibt.id, titel: 'c' }, zeit(2027, 3));
  assert.equal(r.auftrag.nummer, '2027-003');
});

test('A2: Nummernzähler übersteht Speichern und Laden (JSON-Rundweg) – keine Wiederverwendung', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  let z = r.zustand;
  r = auftrag(z, { kundeId: kid, titel: 'a' }, zeit(2027, 1)); z = r.zustand;
  r = auftrag(z, { kundeId: kid, titel: 'b' }, zeit(2027, 2)); z = r.zustand;
  z = L.auftragLoeschen(z, r.auftrag.id);
  const geladen = L.zustandLaden(JSON.stringify(z));
  assert.equal(geladen.fehler, null);
  r = auftrag(geladen.zustand, { kundeId: kid, titel: 'c' }, zeit(2027, 3));
  assert.equal(r.auftrag.nummer, '2027-003');
});

test('A2: Pflichtfelder Kunde und Titel – fehlend, unbekannt oder leer wirft; Nummer wird nicht verbraucht', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  const z = tiefFrieren(r.zustand);
  const falsch = [
    { titel: 'ohne Kunde' },
    { kundeId: '', titel: 'leerer Kunde' },
    { kundeId: 'unbekannt-123', titel: 'fremder Kunde' },
    { kundeId: kid },
    { kundeId: kid, titel: '' },
    { kundeId: kid, titel: '    ' },
  ];
  for (const daten of falsch) {
    assert.throws(() => L.auftragAnlegen(z, daten, T1), istMeldung, JSON.stringify(daten));
  }
  assert.deepEqual(z.auftraege, []);
  const ok = L.auftragAnlegen(z, { kundeId: kid, titel: 'gültig' }, T1);
  assert.equal(ok.auftrag.nummer, '2027-001');
});

test('A2: Betrag deutsch geschrieben wird korrekt in Cent umgerechnet', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  const z = r.zustand;
  const faelle = [
    ['1.234,50', 123450],
    ['99,9', 9990],
    ['120', 12000],
    ['0,05', 5],
    ['0', 0],
    ['7,00', 700],
    ['2345,67', 234567],
    ['1.000.000,01', 100000001],
    [' 48,10 ', 4810],
  ];
  for (const [text, cent] of faelle) {
    assert.equal(L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: text }, T1).auftrag.betragCent, cent, 'Betrag "' + text + '"');
  }
});

test('A2: Betrag als Zahl (Euro) wird korrekt gerundet in Cent umgerechnet', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  const z = r.zustand;
  for (const [zahl, cent] of [[19.99, 1999], [0.1, 10], [0.29, 29], [1234.5, 123450], [120, 12000], [0, 0], [4.35, 435]]) {
    assert.equal(L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: zahl }, T1).auftrag.betragCent, cent, 'Zahl ' + zahl);
  }
});

test('A2: Betrag leer oder fehlend ergibt null', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  const z = r.zustand;
  assert.equal(L.auftragAnlegen(z, { kundeId: kid, titel: 't' }, T1).auftrag.betragCent, null);
  assert.equal(L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: '' }, T1).auftrag.betragCent, null);
  assert.equal(L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: '   ' }, T1).auftrag.betragCent, null);
  assert.equal(L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: null }, T1).auftrag.betragCent, null);
  assert.equal(L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: undefined }, T1).auftrag.betragCent, null);
});

test('A2: Betrag ungültig oder negativ wirft Fehler', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  const z = tiefFrieren(r.zustand);
  for (const b of ['abc', '12abc', '-5', '-0,01', '1,2,3', 'NaN', -5, -0.01, NaN, Infinity]) {
    assert.throws(() => L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: b }, T1), istMeldung, 'Betrag ' + String(b));
  }
  assert.deepEqual(z.auftraege, []);
});

test('A2: betragText formatiert deutsch mit Euro-Zeichen, null ergibt leeren Text', () => {
  assert.equal(nbspNormal(L.betragText(123450)), '1.234,50 €');
  assert.equal(nbspNormal(L.betragText(0)), '0,00 €');
  assert.equal(nbspNormal(L.betragText(5)), '0,05 €');
  assert.equal(nbspNormal(L.betragText(9990)), '99,90 €');
  assert.equal(nbspNormal(L.betragText(100000001)), '1.000.000,01 €');
  assert.equal(L.betragText(null), '');
});

test('A2: Auftrag ändern – Felder neu, Nummer/Status/angelegt bleiben, geaendert = jetzt', () => {
  const { z, a4, achter } = testbetrieb();
  const z1 = L.statusSetzen(z, a4.id, 'in_arbeit', T2);
  const z2 = L.auftragAendern(z1, a4.id, { kundeId: achter.id, titel: 'Heizung warten + Thermostat', beschreibung: 'Thermostat tauschen', termin: '2027-11-30', betrag: '99,9' }, T3);
  const a = z2.auftraege.find((x) => x.id === a4.id);
  assert.equal(a.titel, 'Heizung warten + Thermostat');
  assert.equal(a.beschreibung, 'Thermostat tauschen');
  assert.equal(a.termin, '2027-11-30');
  assert.equal(a.betragCent, 9990);
  assert.equal(a.nummer, a4.nummer);
  assert.equal(a.status, 'in_arbeit');
  assert.equal(a.angelegt, a4.angelegt);
  assert.equal(new Date(a.geaendert).getTime(), T3.getTime());
  assert.equal(z2.auftraege.length, 5);
  const z3 = L.auftragAendern(z2, a4.id, { kundeId: achter.id, titel: 'Heizung', beschreibung: '', termin: '', betrag: '' }, T3);
  const b = z3.auftraege.find((x) => x.id === a4.id);
  assert.equal(b.betragCent, null);
  assert.equal(b.termin, '');
});

test('A2: Auftrag ändern mit leerem Titel oder ungültigem Betrag wirft', () => {
  const { z, a1, brueckner } = testbetrieb();
  tiefFrieren(z);
  assert.throws(() => L.auftragAendern(z, a1.id, { kundeId: brueckner.id, titel: '  ', beschreibung: '', termin: '', betrag: '' }, T2), istMeldung);
  assert.throws(() => L.auftragAendern(z, a1.id, { kundeId: brueckner.id, titel: 'ok', beschreibung: '', termin: '', betrag: 'zwölf' }, T2), istMeldung);
  assert.equal(z.auftraege.find((x) => x.id === a1.id).titel, 'Badsanierung');
});

test('A2: Auftrag löschen entfernt genau diesen Auftrag', () => {
  const { z, a2, a1, a3, a4, a5 } = testbetrieb();
  const neu = L.auftragLoeschen(z, a2.id);
  assert.deepEqual(ids(neu.auftraege).sort(), [a1.id, a3.id, a4.id, a5.id].sort());
  assert.equal(neu.kunden.length, 3);
});

test('A2: Eigenschaft – 400 zufällige Anlege-/Lösch-/Lade-Schritte, Nummern wie einfaches Zählermodell, nie doppelt', () => {
  const r = zufall(42);
  let rr = kunde(L.leererZustand(), { name: 'Modellkunde' });
  const kid = rr.kunde.id;
  let z = rr.zustand;
  const zaehler = {};
  const vergeben = new Set();
  for (let schritt = 0; schritt < 400; schritt++) {
    const wurf = r();
    if (wurf < 0.6 || z.auftraege.length === 0) {
      const jahr = r.wahl([2025, 2026, 2027, 2028, 2099]);
      rr = L.auftragAnlegen(z, { kundeId: kid, titel: 'S' + schritt }, zeit(jahr, schritt));
      z = rr.zustand;
      zaehler[jahr] = (zaehler[jahr] || 0) + 1;
      const erwartet = jahr + '-' + String(zaehler[jahr]).padStart(3, '0');
      assert.equal(rr.auftrag.nummer, erwartet, 'Schritt ' + schritt);
      assert.ok(!vergeben.has(rr.auftrag.nummer), 'doppelt vergeben: ' + rr.auftrag.nummer);
      vergeben.add(rr.auftrag.nummer);
    } else if (wurf < 0.9) {
      const weg = r.wahl(z.auftraege);
      z = L.auftragLoeschen(z, weg.id);
      assert.ok(!z.auftraege.some((a) => a.id === weg.id));
    } else {
      const g = L.zustandLaden(JSON.stringify(z));
      assert.equal(g.fehler, null);
      z = g.zustand;
    }
  }
});

test('A2: Eigenschaft – Betrag-Rundweg über 600 Cent-Werte (Text mit/ohne Punkte, Zahl, betragText)', () => {
  const r = zufall(42);
  let rr = kunde(L.leererZustand(), { name: 'K' });
  const kid = rr.kunde.id;
  const z = rr.zustand;
  const werte = [0, 1, 9, 10, 99, 100, 101, 999, 1000, 99999, 100000, 123456, 99999999, 100000000, 123456789];
  for (let i = 0; i < 600; i++) {
    const stellen = r.int(1, 10);
    werte.push(Math.floor(r() * Math.pow(10, stellen)));
  }
  const anlegen = (b) => L.auftragAnlegen(z, { kundeId: kid, titel: 't', betrag: b }, T1).auftrag.betragCent;
  for (const c of werte) {
    assert.equal(anlegen(deutsch(c)), c, 'Text ' + deutsch(c));
    assert.equal(anlegen(deutsch(c, { punkte: false })), c, 'Text ' + deutsch(c, { punkte: false }));
    assert.equal(anlegen(c / 100), c, 'Zahl ' + c / 100);
    if (c % 100 === 0) assert.equal(anlegen(String(c / 100)), c, 'ganze Euro ' + c / 100);
    const anzeige = nbspNormal(L.betragText(c));
    assert.equal(anzeige, deutsch(c) + ' €');
    assert.equal(anlegen(anzeige.slice(0, -2)), c, 'Rundweg ' + anzeige);
  }
});

// ---------------------------------------------------------------- A3 Status

test('A3: STATUS und STATUS_TEXT genau wie festgelegt', () => {
  assert.deepEqual(L.STATUS, ['offen', 'in_arbeit', 'fertig', 'abgerechnet']);
  assert.deepEqual(L.STATUS_TEXT, { offen: 'Offen', in_arbeit: 'In Arbeit', fertig: 'Fertig', abgerechnet: 'Abgerechnet' });
});

test('A3: neu angelegter Auftrag ist offen, auch wenn ein anderer Status mitgegeben wird', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  r = L.auftragAnlegen(r.zustand, { kundeId: r.kunde.id, titel: 'neu' }, T1);
  assert.equal(r.auftrag.status, 'offen');
  const r2 = L.auftragAnlegen(r.zustand, { kundeId: r.auftrag.kundeId, titel: 'neu2', status: 'abgerechnet' }, T1);
  assert.equal(r2.auftrag.status, 'offen');
});

test('A3: statusSetzen in jeden Status (auch zurück), nur dieser Auftrag ändert sich, geaendert = jetzt', () => {
  const { z, a3 } = testbetrieb();
  let akt = z;
  for (const [s, t] of [['in_arbeit', T1], ['fertig', T2], ['abgerechnet', T3], ['offen', zeit(2027, 30)], ['fertig', zeit(2027, 40)]]) {
    const neu = L.statusSetzen(akt, a3.id, s, t);
    const a = neu.auftraege.find((x) => x.id === a3.id);
    assert.equal(a.status, s);
    assert.equal(new Date(a.geaendert).getTime(), t.getTime());
    assert.equal(a.nummer, a3.nummer);
    assert.equal(a.titel, a3.titel);
    for (const andere of neu.auftraege.filter((x) => x.id !== a3.id)) {
      assert.deepEqual(andere, akt.auftraege.find((x) => x.id === andere.id));
    }
    akt = neu;
  }
});

test('A3: unbekannter Status wirft, Zustand bleibt unverändert', () => {
  const { z, a1 } = testbetrieb();
  tiefFrieren(z);
  for (const s of ['erledigt', 'Offen', 'In Arbeit', 'in arbeit', '', undefined, null, 1]) {
    assert.throws(() => L.statusSetzen(z, a1.id, s, T2), istMeldung, 'Status ' + String(s));
  }
  assert.equal(z.auftraege.find((x) => x.id === a1.id).status, 'offen');
});

test('A3: Auftrag ändern ohne Status lässt den Status unverändert', () => {
  const { z, a5, oezdemir } = testbetrieb();
  const z1 = L.statusSetzen(z, a5.id, 'fertig', T2);
  const z2 = L.auftragAendern(z1, a5.id, { kundeId: oezdemir.id, titel: 'Lüftung', beschreibung: 'x', termin: '', betrag: '' }, T3);
  assert.equal(z2.auftraege.find((x) => x.id === a5.id).status, 'fertig');
});

// ---------------------------------------------------------------- A4 Suche

test('A4: Suche über Nummer, Titel, Beschreibung, Kundenname und Kundenort', () => {
  const { z, a1, a2, a3, a4, a5 } = testbetrieb();
  const such = (s) => ids(L.auftraegeFiltern(z, { suche: s })).sort();
  assert.deepEqual(such(a4.nummer), [a4.id]); // Nummer, z. B. 2027-004
  assert.deepEqual(such('rinne'), [a3.id]); // Titel-Teil
  assert.deepEqual(such('ebenerdig'), [a1.id]); // Beschreibung
  assert.deepEqual(such('Brückner'), [a1.id, a3.id].sort()); // Kundenname
  assert.deepEqual(such('Staufen'), [a2.id, a5.id].sort()); // Kundenort aus Adresse
  assert.deepEqual(such('77933'), [a4.id]); // PLZ aus Adresse
  assert.deepEqual(such('Wasserbett'), []);
});

test('A4: Suche ohne Groß-/Kleinschreibung, auch bei Umlauten', () => {
  const { z, a1, a2, a3, a5 } = testbetrieb();
  const such = (s) => ids(L.auftraegeFiltern(z, { suche: s })).sort();
  assert.deepEqual(such('BADSANIERUNG'), [a1.id]);
  assert.deepEqual(such('bRüCkNeR'), [a1.id, a3.id].sort());
  assert.deepEqual(such('ÖZDEMIR'), [a2.id, a5.id].sort());
  assert.deepEqual(such('lüftung'), [a5.id]);
});

test('A4: mehrere Wörter müssen alle vorkommen (auch verteilt auf Felder)', () => {
  const { z, a1, a3 } = testbetrieb();
  const such = (s) => ids(L.auftraegeFiltern(z, { suche: s })).sort();
  assert.deepEqual(such('brückner laub'), [a3.id]); // Kundenname + Beschreibung
  assert.deepEqual(such('freiburg fliesen'), [a1.id]); // Ort + Beschreibung
  assert.deepEqual(such('  Brückner    Dachrinne  '), [a3.id]); // überzählige Leerzeichen
  assert.deepEqual(such('brückner heizung'), []); // nicht ODER
});

test('A4: leere Suche oder nur Leerzeichen liefert alle Aufträge', () => {
  const { z } = testbetrieb();
  assert.equal(L.auftraegeFiltern(z, { suche: '' }).length, 5);
  assert.equal(L.auftraegeFiltern(z, { suche: '   ' }).length, 5);
  assert.equal(L.auftraegeFiltern(z, {}).length, 5);
});

test('A4: Sonderzeichen in der Suche werden wörtlich gesucht (keine Muster-Auswertung)', () => {
  const { z, a2 } = testbetrieb();
  assert.deepEqual(ids(L.auftraegeFiltern(z, { suche: '(alt' })), [a2.id]);
  assert.deepEqual(ids(L.auftraegeFiltern(z, { suche: '.*' })), []);
  assert.deepEqual(ids(L.auftraegeFiltern(z, { suche: '[' })), []);
  assert.deepEqual(ids(L.auftraegeFiltern(z, { suche: "' OR 1=1 --" })), []);
});

test('A4: Ergebnis ist nach angelegt sortiert, neueste zuerst', () => {
  const { z, a1, a2, a3, a4, a5 } = testbetrieb();
  assert.deepEqual(ids(L.auftraegeFiltern(z, {})), [a5.id, a4.id, a3.id, a2.id, a1.id]);
  // Reihenfolge im Zustand darf keine Rolle spielen
  const gemischt = { ...z, auftraege: [z.auftraege[2], z.auftraege[0], z.auftraege[4], z.auftraege[1], z.auftraege[3]] };
  assert.deepEqual(ids(L.auftraegeFiltern(gemischt, {})), [a5.id, a4.id, a3.id, a2.id, a1.id]);
});

test('A4: Kunden suchen über Name, Ort, Telefon und E-Mail, ohne Groß-/Kleinschreibung', () => {
  const { z, brueckner, oezdemir, achter } = testbetrieb();
  const such = (s) => ids(L.kundenFiltern(z, s)).sort();
  assert.deepEqual(such('achterberg'), [achter.id]); // Name (und E-Mail)
  assert.deepEqual(such('BÄCKEREI'), [oezdemir.id]);
  assert.deepEqual(such('Lahr'), [achter.id]); // Ort
  assert.deepEqual(such('445566'), [brueckner.id]); // Telefon
  assert.deepEqual(such('oezdemir-backt'), [oezdemir.id]); // E-Mail
  assert.deepEqual(such('h.brueckner@'), [brueckner.id]);
  assert.deepEqual(such('Zürich'), []);
});

test('A4: Kundenliste alphabetisch nach Name (deutsch, Umlaute richtig einsortiert)', () => {
  let z = L.leererZustand();
  for (const n of ['Zander', 'Özil', 'Bauer', 'Ärger', 'abel', 'Ast']) z = kunde(z, { name: n }).zustand;
  assert.deepEqual(L.kundenFiltern(z, '').map((k) => k.name), ['abel', 'Ärger', 'Ast', 'Bauer', 'Özil', 'Zander']);
});

test('A4: Eigenschaft – 300 zufällige Suchen gegen einfaches Modell (alle Wörter, beliebige Schreibweise)', () => {
  const r = zufall(42);
  const worte = ['bad', 'dach', 'rohr', 'fliese', 'müller', 'köln', 'ofen', 'heizung', 'lahr', 'öl', 'tür'];
  const satz = (n) => Array.from({ length: n }, () => r.wahl(worte)).join(' ');
  const schreib = (w) => [...w].map((c) => (r() < 0.5 ? c.toUpperCase() : c)).join('');
  for (let runde = 0; runde < 30; runde++) {
    let z = L.leererZustand();
    const kunden = [];
    for (let k = 0; k < 3; k++) {
      const rr = kunde(z, { name: 'K' + k + ' ' + satz(1), adresse: 'Weg ' + k + ', ' + satz(1), telefon: '0' + k, email: k + '@x.de' });
      z = rr.zustand; kunden.push(rr.kunde);
    }
    for (let a = 0; a < 8; a++) {
      z = auftrag(z, { kundeId: r.wahl(kunden).id, titel: satz(r.int(1, 2)), beschreibung: satz(r.int(0, 3)) }, zeit(2027, a)).zustand;
    }
    for (let q = 0; q < 10; q++) {
      const woerter = Array.from({ length: r.int(1, 3) }, () => r.wahl(worte));
      const suche = woerter.map(schreib).join(' ');
      const modell = z.auftraege
        .filter((a) => {
          const k = z.kunden.find((x) => x.id === a.kundeId);
          const felder = [a.nummer, a.titel, a.beschreibung, k.name, k.adresse].map((f) => f.toLowerCase());
          return woerter.every((w) => felder.some((f) => f.includes(w)));
        })
        .sort((x, y) => (x.angelegt < y.angelegt ? 1 : -1));
      assert.deepEqual(ids(L.auftraegeFiltern(z, { suche })), ids(modell), 'Suche "' + suche + '"');
    }
  }
});

// ---------------------------------------------------------------- A5 Filter

test('A5: Filter nach Status; leer und "alle" zeigen alles', () => {
  const { z, a1, a2, a3, a4 } = testbetrieb();
  let s = L.statusSetzen(z, a1.id, 'fertig', T2);
  s = L.statusSetzen(s, a3.id, 'fertig', T2);
  s = L.statusSetzen(s, a2.id, 'abgerechnet', T2);
  const f = (status) => ids(L.auftraegeFiltern(s, { status })).sort();
  assert.deepEqual(f('fertig'), [a1.id, a3.id].sort());
  assert.deepEqual(f('abgerechnet'), [a2.id]);
  assert.deepEqual(f('in_arbeit'), []);
  assert.equal(f('offen').length, 2);
  assert.ok(f('offen').includes(a4.id));
  assert.equal(f('alle').length, 5);
  assert.equal(f('').length, 5);
});

test('A5: Filter nach Kunde', () => {
  const { z, oezdemir, achter, a2, a5, a4 } = testbetrieb();
  assert.deepEqual(ids(L.auftraegeFiltern(z, { kundeId: oezdemir.id })), [a5.id, a2.id]);
  assert.deepEqual(ids(L.auftraegeFiltern(z, { kundeId: achter.id })), [a4.id]);
});

test('A5: Status-Filter, Kunden-Filter und Suche wirken zusammen', () => {
  const { z, brueckner, a1, a3 } = testbetrieb();
  const s = L.statusSetzen(L.statusSetzen(z, a1.id, 'in_arbeit', T2), a3.id, 'in_arbeit', T2);
  assert.deepEqual(ids(L.auftraegeFiltern(s, { status: 'in_arbeit', kundeId: brueckner.id })), [a3.id, a1.id]);
  assert.deepEqual(ids(L.auftraegeFiltern(s, { status: 'in_arbeit', kundeId: brueckner.id, suche: 'laub' })), [a3.id]);
  assert.deepEqual(ids(L.auftraegeFiltern(s, { status: 'offen', kundeId: brueckner.id })), []);
  assert.deepEqual(ids(L.auftraegeFiltern(s, { status: 'alle', kundeId: brueckner.id, suche: 'FLIESEN' })), [a1.id]);
});

test('A5: Eigenschaft – 400 zufällige Filterkombinationen gegen einfaches Modell', () => {
  const r = zufall(42);
  for (let runde = 0; runde < 20; runde++) {
    let z = L.leererZustand();
    const kunden = [];
    for (let k = 0; k < 4; k++) { const rr = kunde(z, { name: 'Kunde ' + k }); z = rr.zustand; kunden.push(rr.kunde); }
    for (let a = 0; a < 12; a++) {
      const rr = auftrag(z, { kundeId: r.wahl(kunden).id, titel: 'Auftrag ' + a }, zeit(2027, a));
      z = L.statusSetzen(rr.zustand, rr.auftrag.id, r.wahl(L.STATUS), zeit(2027, 100 + a));
    }
    for (let q = 0; q < 20; q++) {
      const status = r.wahl(['', 'alle', ...L.STATUS]);
      const kundeId = r.wahl([undefined, ...ids(kunden)]);
      const kriterien = { status };
      if (kundeId !== undefined) kriterien.kundeId = kundeId;
      const modell = z.auftraege
        .filter((a) => status === '' || status === 'alle' || a.status === status)
        .filter((a) => kundeId === undefined || a.kundeId === kundeId)
        .sort((x, y) => (x.angelegt < y.angelegt ? 1 : -1));
      assert.deepEqual(ids(L.auftraegeFiltern(z, kriterien)), ids(modell), JSON.stringify(kriterien));
    }
  }
});

// ---------------------------------------------------------------- A6 CSV

test('A6: CSV Aufträge – BOM, Kopfzeile, Semikolon, CRLF, Status-Text, Termin TT.MM.JJJJ, Betrag mit Komma', () => {
  const { z, a1, a2, a3, a4 } = testbetrieb();
  const s = L.statusSetzen(z, a3.id, 'in_arbeit', T2);
  const liste = L.auftraegeFiltern(s, { kundeId: undefined }).filter((a) => [a1.id, a2.id, a3.id, a4.id].includes(a.id));
  const text = L.csvAuftraege(s, liste);
  assert.equal(typeof text, 'string');
  assert.ok(text.startsWith('﻿Nummer;Kunde;Titel;Beschreibung;Status;Termin;Betrag (EUR);Angelegt\r\n'), 'Anfang: ' + JSON.stringify(text.slice(0, 90)));
  const zeilen = csvLesen(text);
  assert.deepEqual(zeilen[0], KOPF_AUFTRAEGE);
  assert.equal(zeilen.length, 5);
  for (const z1 of zeilen) assert.equal(z1.length, 8, 'Spaltenzahl: ' + JSON.stringify(z1));
  const nachNummer = Object.fromEntries(zeilen.slice(1).map((f) => [f[0], f]));
  assert.deepEqual(nachNummer[a1.nummer].slice(0, 7), [a1.nummer, 'Hannelore Brückner', 'Badsanierung', 'Fliesen erneuern, Dusche ebenerdig', 'Offen', '01.07.2027', '4800,00']);
  assert.deepEqual(nachNummer[a2.nummer].slice(0, 7), [a2.nummer, 'Bäckerei Özdemir', 'Backofen-Abzug', 'Edelstahlrohr (alt) tauschen', 'Offen', '', '']);
  assert.deepEqual(nachNummer[a3.nummer].slice(0, 7), [a3.nummer, 'Hannelore Brückner', 'Dachrinne reinigen', 'Laub entfernen', 'In Arbeit', '15.09.2027', '180,00']);
  assert.deepEqual(nachNummer[a4.nummer].slice(0, 7), [a4.nummer, 'Gerd Achterberg', 'Heizung warten', 'Brenner prüfen, Filter tauschen', 'Offen', '02.10.2027', '235,50']);
  for (const f of zeilen.slice(1)) assert.notEqual(f[7], '', 'Angelegt darf nicht leer sein');
});

test('A6: CSV Betrag ohne Tausenderpunkt und ohne Euro-Zeichen', () => {
  let r = kunde(L.leererZustand(), { name: 'K' });
  const kid = r.kunde.id;
  let z = r.zustand;
  const betraege = ['1.234.567,89', '0,05', '1000', '12,3'];
  const erwartet = ['1234567,89', '0,05', '1000,00', '12,30'];
  const liste = [];
  for (const b of betraege) { r = auftrag(z, { kundeId: kid, titel: 'b' + b, betrag: b }); z = r.zustand; liste.push(r.auftrag); }
  const zeilen = csvLesen(L.csvAuftraege(z, liste));
  assert.deepEqual(zeilen.slice(1).map((f) => f[6]), erwartet);
});

test('A6: CSV maskiert Semikolon, Anführungszeichen und Zeilenumbruch nach Excel-Regel', () => {
  let r = kunde(L.leererZustand(), { name: 'Müller; Söhne GmbH' });
  const kid = r.kunde.id;
  r = auftrag(r.zustand, { kundeId: kid, titel: 'Fenster "Typ B" setzen', beschreibung: 'Zeile eins\nZeile zwei; mit Semikolon' });
  const text = L.csvAuftraege(r.zustand, [r.auftrag]);
  assert.ok(text.includes(';"Müller; Söhne GmbH";'), 'Kunde mit Semikolon muss in Anführungszeichen stehen');
  assert.ok(text.includes(';"Fenster ""Typ B"" setzen";'), 'Anführungszeichen müssen verdoppelt werden');
  const zeilen = csvLesen(text);
  assert.equal(zeilen.length, 2);
  assert.equal(zeilen[1][1], 'Müller; Söhne GmbH');
  assert.equal(zeilen[1][2], 'Fenster "Typ B" setzen');
  assert.equal(zeilen[1][3].replace(/\r\n/g, '\n'), 'Zeile eins\nZeile zwei; mit Semikolon');
});

test('A6: CSV Formel-Schutz – Felder mit = + - @ am Anfang bekommen ein vorangestelltes Hochkomma', () => {
  let r = kunde(L.leererZustand(), { name: '@Firma', telefon: '+49 761 12345', email: '=HYPERLINK("http://x")', adresse: '-Hof 3', notiz: 'harmlos = ok' });
  const k = r.kunde;
  r = auftrag(r.zustand, { kundeId: k.id, titel: '=SUMME(A1:A9)', beschreibung: '+1+1', betrag: '' });
  r = auftrag(r.zustand, { kundeId: k.id, titel: '-2 Türen', beschreibung: '@echo' });
  const z = r.zustand;
  const az = csvLesen(L.csvAuftraege(z, L.auftraegeFiltern(z, {})));
  const zeile1 = az.find((f) => f[2] === "'=SUMME(A1:A9)");
  assert.ok(zeile1, 'Titel muss als \'=SUMME(A1:A9) erscheinen: ' + JSON.stringify(az));
  assert.equal(zeile1[1], "'@Firma");
  assert.equal(zeile1[3], "'+1+1");
  const zeile2 = az.find((f) => f[2] === "'-2 Türen");
  assert.ok(zeile2, 'Titel muss als \'-2 Türen erscheinen: ' + JSON.stringify(az));
  assert.equal(zeile2[3], "'@echo");
  const kz = csvLesen(L.csvKunden(z, z.kunden));
  assert.deepEqual(kz[1].slice(0, 5), ["'@Firma", "'+49 761 12345", "'=HYPERLINK(\"http://x\")", "'-Hof 3", 'harmlos = ok']);
});

test('A6: CSV enthält genau die übergebenen Aufträge in übergebener Reihenfolge; leere Liste nur Kopfzeile', () => {
  const { z, a4, a1 } = testbetrieb();
  const zeilen = csvLesen(L.csvAuftraege(z, [a4, a1]));
  assert.deepEqual(zeilen.slice(1).map((f) => f[0]), [a4.nummer, a1.nummer]);
  const leer = L.csvAuftraege(z, []);
  const lz = csvLesen(leer);
  assert.deepEqual(lz, [KOPF_AUFTRAEGE]);
});

test('A6: CSV Umlaute und Sonderzeichen bleiben unverändert erhalten', () => {
  let r = kunde(L.leererZustand(), { name: 'Jürgen Weißmüller', adresse: 'Öhringer Straße 5, 74613 Öhringen' });
  r = auftrag(r.zustand, { kundeId: r.kunde.id, titel: 'Gäste-WC Größe ändern', beschreibung: 'Übergabe Ä Ö Ü ä ö ü ß €' });
  const zeilen = csvLesen(L.csvAuftraege(r.zustand, [r.auftrag]));
  assert.equal(zeilen[1][1], 'Jürgen Weißmüller');
  assert.equal(zeilen[1][2], 'Gäste-WC Größe ändern');
  assert.equal(zeilen[1][3], 'Übergabe Ä Ö Ü ä ö ü ß €');
});

test('A6: CSV Kunden – Kopfzeile, Felder und Anzahl der Aufträge je Kunde', () => {
  const { z, brueckner, oezdemir, achter } = testbetrieb();
  let r = kunde(z, { name: 'Neukunde Ohne', telefon: '', email: '', adresse: '', notiz: 'Zeile 1\nZeile 2' });
  const s = r.zustand;
  const text = L.csvKunden(s, [brueckner, oezdemir, achter, r.kunde]);
  assert.ok(text.startsWith('﻿Name;Telefon;E-Mail;Adresse;Notiz;Aufträge\r\n'), JSON.stringify(text.slice(0, 60)));
  const zeilen = csvLesen(text);
  assert.deepEqual(zeilen[0], KOPF_KUNDEN);
  assert.equal(zeilen.length, 5);
  assert.deepEqual(zeilen[1], ['Hannelore Brückner', '0761 445566', 'h.brueckner@example.de', 'Lindenweg 4, 79100 Freiburg', 'Hund im Hof', '2']);
  assert.deepEqual(zeilen[2], ['Bäckerei Özdemir', '07633 9988', 'info@oezdemir-backt.de', 'Marktplatz 2, 79219 Staufen', '', '2']);
  assert.deepEqual(zeilen[3], ['Gerd Achterberg', '0151 7000123', 'gerd@achterberg.example', 'Am Bach 9, 77933 Lahr', '', '1']);
  assert.equal(zeilen[4][0], 'Neukunde Ohne');
  assert.equal(zeilen[4][4].replace(/\r\n/g, '\n'), 'Zeile 1\nZeile 2');
  assert.equal(zeilen[4][5], '0');
});

test('A6: Eigenschaft – CSV-Rundweg über 300 zufällige Texte mit ; " Zeilenumbruch, Formelzeichen und Umlauten', () => {
  const r = zufall(42);
  const zeichen = [...'abcxyzÄÖÜäöüß€ ;;""\n\n==++--@@,.\'1209'];
  const text = () => {
    let s = '';
    const n = r.int(1, 18);
    for (let i = 0; i < n; i++) s += r.wahl(zeichen);
    s = s.trim();
    return s === '' ? 'x' : s;
  };
  const geschuetzt = (s) => ('=+-@'.includes(s[0]) ? "'" + s : s);
  for (let runde = 0; runde < 30; runde++) {
    let z = L.leererZustand();
    const rk = kunde(z, { name: text(), telefon: text(), email: text(), adresse: text(), notiz: text() });
    z = rk.zustand;
    const liste = [];
    for (let i = 0; i < 10; i++) {
      const rr = auftrag(z, { kundeId: rk.kunde.id, titel: text(), beschreibung: text() }, zeit(2027, i));
      z = rr.zustand; liste.push(rr.auftrag);
    }
    const zeilen = csvLesen(L.csvAuftraege(z, liste));
    assert.equal(zeilen.length, 11);
    liste.forEach((a, i) => {
      const f = zeilen[i + 1].map((x) => x.replace(/\r\n/g, '\n'));
      assert.equal(f.length, 8);
      assert.equal(f[0], a.nummer);
      assert.equal(f[1], geschuetzt(rk.kunde.name));
      assert.equal(f[2], geschuetzt(a.titel));
      assert.equal(f[3], geschuetzt(a.beschreibung));
    });
    const kz = csvLesen(L.csvKunden(z, z.kunden));
    const k = rk.kunde;
    assert.deepEqual(kz[1].map((x) => x.replace(/\r\n/g, '\n')),
      [geschuetzt(k.name), geschuetzt(k.telefon), geschuetzt(k.email), geschuetzt(k.adresse), geschuetzt(k.notiz), '10']);
  }
});

// ---------------------------------------------------------------- A7 Laden

test('A7: leererZustand hat die festgelegte Form', () => {
  assert.deepEqual(L.leererZustand(), { version: 1, naechsteNummer: {}, kunden: [], auftraege: [] });
  const a = L.leererZustand();
  const b = L.leererZustand();
  a.kunden.push('x');
  assert.deepEqual(b.kunden, [], 'leererZustand muss jedes Mal ein neues Objekt liefern');
});

test('A7: zustandLaden ohne gespeicherte Daten (null, leer) liefert leeren Zustand ohne Fehler', () => {
  for (const t of [null, '']) {
    const r = L.zustandLaden(t);
    assert.equal(r.fehler, null, 'Eingabe ' + JSON.stringify(t));
    assert.deepEqual(r.zustand.kunden, []);
    assert.deepEqual(r.zustand.auftraege, []);
    assert.equal(r.zustand.version, 1);
  }
});

test('A7: zustandLaden mit kaputtem JSON wirft nicht, liefert leeren Zustand und eine Meldung', () => {
  for (const t of ['{kaputt', '{"version":1,"kunden":[', 'undefined', '\u0000\u0001', '<html>']) {
    let r;
    assert.doesNotThrow(() => { r = L.zustandLaden(t); }, 'Eingabe ' + JSON.stringify(t));
    assert.equal(typeof r.fehler, 'string', 'fehler muss Text sein bei ' + JSON.stringify(t));
    assert.ok(r.fehler.trim().length >= 5);
    assert.deepEqual(r.zustand.kunden, []);
    assert.deepEqual(r.zustand.auftraege, []);
  }
});

test('A7: zustandLaden mit falscher Struktur wirft nicht, liefert leeren Zustand und eine Meldung', () => {
  for (const t of ['[]', '42', '"text"', '{}', '{"version":1}', '{"version":1,"naechsteNummer":{},"kunden":"x","auftraege":[]}', '{"version":1,"naechsteNummer":{},"kunden":[],"auftraege":{}}']) {
    let r;
    assert.doesNotThrow(() => { r = L.zustandLaden(t); }, 'Eingabe ' + t);
    assert.equal(typeof r.fehler, 'string', 'fehler muss Text sein bei ' + t);
    assert.ok(r.fehler.trim().length >= 5);
    assert.deepEqual(r.zustand.kunden, []);
    assert.deepEqual(r.zustand.auftraege, []);
  }
});

test('A7: gespeicherter Zustand wird beim Laden unverändert wiederhergestellt', () => {
  const { z, a2 } = testbetrieb();
  const s = L.statusSetzen(z, a2.id, 'abgerechnet', T3);
  const r = L.zustandLaden(JSON.stringify(s));
  assert.equal(r.fehler, null);
  assert.deepEqual(r.zustand, JSON.parse(JSON.stringify(s)));
});

// ---------------------------------------------------------------- A8 Löschschutz

test('A8: Kunde mit Aufträgen löschen ohne Bestätigung wirft, nichts wird gelöscht', () => {
  const { z, brueckner } = testbetrieb();
  tiefFrieren(z);
  assert.throws(() => L.kundeLoeschen(z, brueckner.id), istMeldung);
  assert.throws(() => L.kundeLoeschen(z, brueckner.id, {}), istMeldung);
  assert.throws(() => L.kundeLoeschen(z, brueckner.id, { mitAuftraegen: false }), istMeldung);
  assert.throws(() => L.kundeLoeschen(z, brueckner.id, { mitAuftraegen: 'ja' }), istMeldung);
  assert.equal(z.kunden.length, 3);
  assert.equal(z.auftraege.length, 5);
});

test('A8: Kunde mit Aufträgen und mitAuftraegen=true – Kunde und nur seine Aufträge sind weg', () => {
  const { z, brueckner, a2, a4, a5 } = testbetrieb();
  const neu = L.kundeLoeschen(z, brueckner.id, { mitAuftraegen: true });
  assert.ok(!neu.kunden.some((k) => k.id === brueckner.id));
  assert.equal(neu.kunden.length, 2);
  assert.deepEqual(ids(neu.auftraege).sort(), [a2.id, a4.id, a5.id].sort());
});

test('A8: auftraegeVonKunde liefert genau die Aufträge dieses Kunden', () => {
  const { z, brueckner, oezdemir, a1, a3, a2, a5 } = testbetrieb();
  assert.deepEqual(ids(L.auftraegeVonKunde(z, brueckner.id)).sort(), [a1.id, a3.id].sort());
  assert.deepEqual(ids(L.auftraegeVonKunde(z, oezdemir.id)).sort(), [a2.id, a5.id].sort());
  assert.deepEqual(L.auftraegeVonKunde(z, 'unbekannt'), []);
  const ohne = kunde(z, { name: 'Neu' });
  assert.deepEqual(L.auftraegeVonKunde(ohne.zustand, ohne.kunde.id), []);
});

// ---------------------------------------------------------------- Unveränderlichkeit (A1–A8)

test('A1–A8: keine Funktion verändert den übergebenen Zustand (tief eingefroren und Vergleich)', () => {
  const { z, brueckner, achter, a1, a4 } = testbetrieb();
  const vorher = JSON.stringify(z);
  tiefFrieren(z);
  const aufrufe = [
    () => L.kundeAnlegen(z, { name: 'Neu' }, T2),
    () => L.kundeAendern(z, brueckner.id, { name: 'Anders', telefon: '', email: '', adresse: '', notiz: '' }),
    () => L.kundeLoeschen(z, brueckner.id, { mitAuftraegen: true }),
    () => L.auftragAnlegen(z, { kundeId: achter.id, titel: 'Neu', betrag: '5' }, T2),
    () => L.auftragAendern(z, a1.id, { kundeId: brueckner.id, titel: 'X', beschreibung: '', termin: '', betrag: '' }, T2),
    () => L.statusSetzen(z, a4.id, 'fertig', T2),
    () => L.auftragLoeschen(z, a1.id),
    () => L.auftraegeFiltern(z, { suche: 'bad', status: 'offen' }),
    () => L.auftraegeFiltern(z, {}),
    () => L.kundenFiltern(z, ''),
    () => L.auftraegeVonKunde(z, brueckner.id),
    () => L.csvAuftraege(z, z.auftraege),
    () => L.csvKunden(z, z.kunden),
  ];
  for (const f of aufrufe) f();
  assert.equal(JSON.stringify(z), vorher);
  const r = L.auftragAnlegen(z, { kundeId: achter.id, titel: 'Neu' }, T2);
  assert.notEqual(r.zustand, z);
  assert.notEqual(r.zustand.auftraege, z.auftraege);
  assert.notEqual(L.statusSetzen(z, a4.id, 'fertig', T2), z);
});

// ---------------------------------------------------------------- A10 Sicherung

test('A10: sicherungPruefen akzeptiert eine gültige Sicherung und liefert denselben Zustand', () => {
  const { z, a3 } = testbetrieb();
  const s = L.statusSetzen(z, a3.id, 'fertig', T2);
  const r = L.sicherungPruefen(JSON.stringify(s));
  assert.deepEqual(r.zustand, JSON.parse(JSON.stringify(s)));
});

test('A10: sicherungPruefen lehnt kaputte, leere oder fremde Dateien mit verständlicher Meldung ab', () => {
  for (const t of ['', '{kaputt', '[]', '{}', 'null', '42', '{"version":1}', '{"name":"andere App","daten":[1,2]}',
    '{"version":1,"naechsteNummer":{},"kunden":"x","auftraege":[]}']) {
    assert.throws(() => L.sicherungPruefen(t), istMeldung, 'Eingabe ' + JSON.stringify(t));
  }
});

test('A10: nach Wiederherstellen geht die Nummernvergabe ohne Wiederverwendung weiter', () => {
  const { z, a5, oezdemir } = testbetrieb();
  const ohneLetzten = L.auftragLoeschen(z, a5.id); // 2027-005 gelöscht
  const { zustand } = L.sicherungPruefen(JSON.stringify(ohneLetzten));
  const r = L.auftragAnlegen(zustand, { kundeId: oezdemir.id, titel: 'nach Wiederherstellen' }, zeit(2027, 50));
  assert.equal(r.auftrag.nummer, '2027-006');
  assert.equal(r.zustand.kunden.length, 3);
  assert.equal(r.zustand.auftraege.length, 5);
});
