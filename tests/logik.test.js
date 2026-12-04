'use strict';
const { test } = require('node:test');
const { strict: assert } = require('node:assert');
const L = require('../app/logik.js');

const JAN = new Date('2026-01-15T10:00:00Z');

function mitKunde(name = 'Bäckerei Müller', extra = {}) {
  return L.kundeAnlegen(L.leererZustand(), { name, adresse: 'Hauptstr. 1, 79100 Freiburg', ...extra }, JAN);
}

test('A1: Kunde ohne Name wird abgelehnt, Felder werden getrimmt', () => {
  assert.throws(() => L.kundeAnlegen(L.leererZustand(), { name: '   ' }), /Namen/);
  const { kunde } = L.kundeAnlegen(L.leererZustand(), { name: '  Meier  ', telefon: ' 0761 ' });
  assert.equal(kunde.name, 'Meier');
  assert.equal(kunde.telefon, '0761');
  assert.equal(kunde.email, '');
});

test('A2: Auftragsnummern fortlaufend je Jahr, nie wiederverwendet', () => {
  let { zustand, kunde } = mitKunde();
  const r1 = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 'Bad' }, JAN);
  const r2 = L.auftragAnlegen(r1.zustand, { kundeId: kunde.id, titel: 'Küche' }, JAN);
  assert.equal(r1.auftrag.nummer, '2026-001');
  assert.equal(r2.auftrag.nummer, '2026-002');
  zustand = L.auftragLoeschen(r2.zustand, r2.auftrag.id);
  const r3 = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 'Dach' }, JAN);
  assert.equal(r3.auftrag.nummer, '2026-003');
  const r4 = L.auftragAnlegen(r3.zustand, { kundeId: kunde.id, titel: 'Neu' }, new Date('2027-02-01T10:00:00Z'));
  assert.equal(r4.auftrag.nummer, '2027-001');
});

test('A2: Pflichtfelder und Betrag', () => {
  const { zustand, kunde } = mitKunde();
  assert.throws(() => L.auftragAnlegen(zustand, { kundeId: 'gibt-es-nicht', titel: 'x' }), /Kunden/);
  assert.throws(() => L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: '' }), /Titel/);
  const fall = (b) => L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't', betrag: b }).auftrag.betragCent;
  assert.equal(fall('1.234,50'), 123450);
  assert.equal(fall('99,9'), 9990);
  assert.equal(fall('120'), 12000);
  assert.equal(fall('12.50'), 1250);
  assert.equal(fall(' 1.250 € '), 125000);
  assert.equal(fall(19.99), 1999);
  assert.equal(fall(''), null);
  assert.throws(() => fall('-5'), /Betrag/);
  assert.throws(() => fall('abc'), /Betrag/);
  assert.equal(L.betragText(123450), '1.234,50 €');
});

test('A3: neuer Auftrag ist offen, Status wechselbar, ungültiger Status abgelehnt', () => {
  const { zustand, kunde } = mitKunde();
  const r = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't', status: 'fertig' });
  assert.equal(r.auftrag.status, 'offen');
  const z2 = L.statusSetzen(r.zustand, r.auftrag.id, 'in_arbeit');
  assert.equal(z2.auftraege[0].status, 'in_arbeit');
  assert.equal(r.zustand.auftraege[0].status, 'offen', 'Eingabe bleibt unverändert');
  assert.throws(() => L.statusSetzen(z2, r.auftrag.id, 'erledigt'));
});

test('A4/A5: Suche über Kunde und mehrere Wörter, kombiniert mit Filter', () => {
  let { zustand, kunde } = mitKunde();
  const k2 = L.kundeAnlegen(zustand, { name: 'Schreinerei Kunz', adresse: 'Lörrach' });
  zustand = k2.zustand;
  zustand = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 'Heizung tauschen' }).zustand;
  zustand = L.auftragAnlegen(zustand, { kundeId: k2.kunde.id, titel: 'Heizung warten' }).zustand;
  assert.equal(L.auftraegeFiltern(zustand, { suche: 'HEIZUNG' }).length, 2);
  assert.equal(L.auftraegeFiltern(zustand, { suche: 'heizung freiburg' }).length, 1);
  assert.equal(L.auftraegeFiltern(zustand, { suche: 'lörrach' })[0].titel, 'Heizung warten');
  assert.equal(L.auftraegeFiltern(zustand, { kundeId: kunde.id }).length, 1);
  assert.equal(L.auftraegeFiltern(zustand, { status: 'fertig' }).length, 0);
  assert.equal(L.auftraegeFiltern(zustand, { status: 'offen', suche: 'warten' }).length, 1);
  assert.deepEqual(L.kundenFiltern(zustand, '').map((k) => k.name), ['Bäckerei Müller', 'Schreinerei Kunz']);
});

test('A6: CSV für Excel – BOM, Semikolon, Maskierung, Formelschutz', () => {
  let { zustand, kunde } = mitKunde('Müller; "Senior"');
  zustand = L.auftragAnlegen(zustand, {
    kundeId: kunde.id, titel: '=HYPERLINK("x")', beschreibung: 'Zeile1\nZeile2', termin: '2026-03-05', betrag: '1.234,5'
  }, JAN).zustand;
  const csv = L.csvAuftraege(zustand, zustand.auftraege);
  assert.ok(csv.startsWith('﻿Nummer;Kunde;Titel;'));
  const zeilen = csv.split('\r\n');
  assert.equal(zeilen[1], '2026-001;"Müller; ""Senior""";"\'=HYPERLINK(""x"")";"Zeile1\nZeile2";Offen;05.03.2026;1234,50;15.01.2026');
  assert.ok(csv.includes('Zeile2";Offen;05.03.2026;1234,50;15.01.2026\r\n'));
  const kcsv = L.csvKunden(zustand, zustand.kunden);
  assert.ok(kcsv.includes('Name;Telefon;E-Mail;Adresse;Notiz;Aufträge\r\n'));
  assert.ok(kcsv.trimEnd().endsWith(';1'));
});

test('A7/A10: kaputte Daten werfen nicht, Sicherung wird geprüft und rundgereist', () => {
  assert.deepEqual(L.zustandLaden(null), { zustand: L.leererZustand(), fehler: null });
  const kaputt = L.zustandLaden('{nicht json');
  assert.ok(kaputt.fehler);
  assert.equal(kaputt.zustand.kunden.length, 0);
  assert.ok(L.zustandLaden('{"version":1}').fehler);
  let { zustand, kunde } = mitKunde();
  zustand = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't', betrag: '5' }).zustand;
  const geladen = L.zustandLaden(JSON.stringify(zustand));
  assert.equal(geladen.fehler, null);
  assert.deepEqual(geladen.zustand, zustand);
  assert.deepEqual(L.sicherungPruefen(JSON.stringify(zustand)).zustand, zustand);
  assert.throws(() => L.sicherungPruefen('[]'), /Auftragsbuch/);
  const fremd = JSON.parse(JSON.stringify(zustand));
  fremd.auftraege[0].kundeId = 'weg';
  assert.throws(() => L.sicherungPruefen(JSON.stringify(fremd)), /unbekannten Kunden/);
});

test('A8: Kunde mit Aufträgen nur mit ausdrücklicher Zustimmung löschbar', () => {
  let { zustand, kunde } = mitKunde();
  zustand = L.auftragAnlegen(zustand, { kundeId: kunde.id, titel: 't' }).zustand;
  assert.throws(() => L.kundeLoeschen(zustand, kunde.id), /1 Auftrag/);
  const leer = L.kundeLoeschen(zustand, kunde.id, { mitAuftraegen: true });
  assert.equal(leer.kunden.length, 0);
  assert.equal(leer.auftraege.length, 0);
  assert.equal(zustand.kunden.length, 1);
});
