'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { auswerten } = require('../stundenzettel-core.js');

const H = 'Mitarbeiter;Datum;Beginn;Ende;Pause_min\n';
const eins = (csv) => auswerten(H + csv);

test('normaler Tag ohne Überstunden', () => {
  const r = eins('A;2026-11-02;08:00;16:30;30').ergebnisse[0];
  assert.equal(r.arbeitsstunden, 8);
  assert.equal(r.ueberstunden, 0);
  assert.equal(r.wochenendstunden, 0);
});

test('Überstunden werden je Tag über alle Zeilen summiert', () => {
  const r = eins('A;2026-11-10;08:00;12:00;0\nA;2026-11-10;13:00;19:00;0\nA;2026-11-11;08:00;17:00;0').ergebnisse[0];
  assert.equal(r.arbeitsstunden, 19);
  assert.equal(r.ueberstunden, 3); // 2 h am 10., 1 h am 11.
  assert.equal(r.arbeitstage, 2);
});

test('Wochenende (Sa/So) und deutsches Datumsformat', () => {
  const r = eins('A;07.11.2026;09:00;13:00;0\nA;2026-11-08;10:00;12:00;').ergebnisse[0];
  assert.equal(r.wochenendstunden, 6);
});

test('Nachtschicht Fr→Sa: Wochenendanteil anteilig', () => {
  const r = eins('A;2026-11-06;22:00;06:00;30').ergebnisse[0];
  assert.equal(r.arbeitsstunden, 7.5);
  assert.equal(r.wochenendstunden, 5.63); // 6/8 von 7,5 h
});

test('Ende 24:00 erlaubt', () => {
  assert.equal(eins('A;2026-11-02;16:00;24:00;0').ergebnisse[0].arbeitsstunden, 8);
});

test('Trennung nach Mitarbeiter und Monat', () => {
  const res = eins('B;2026-11-30;08:00;16:00;0\nA;2026-12-01;08:00;16:00;0\nA;2026-11-30;08:00;16:00;0');
  assert.deepEqual(res.ergebnisse.map(r => `${r.mitarbeiter}/${r.monat}`), ['A/2026-11', 'A/2026-12', 'B/2026-11']);
});

test('fehlerhafte Zeilen werden erkannt, gezählt und nicht summiert', () => {
  const res = eins([
    'A;2026-11-02;08:00;16:00;30',
    'A;31.11.2026;08:00;16:00;30',      // Datum
    'A;2026-11-03;8 Uhr;16:00;30',      // Beginn
    'A;2026-11-03;08:00;25:00;30',      // Ende
    'A;2026-11-03;08:00;16:00;x',       // Pause
    'A;2026-11-04;08:00;09:00;60',      // Pause >= Anwesenheit
    'A;2026-11-05;08:00;08:00;0',       // gleich
    'A;2026-11-06;08:00;07:00;0',       // 23 h
    'A;2026-11-02;15:00;17:00;0',       // Überschneidung
    'A;2026-11-07;08:00;16:00',         // Spalten
    ';2026-11-07;08:00;16:00;0',        // kein Mitarbeiter
  ].join('\n'));
  assert.equal(res.fehler.length, 10);
  assert.equal(res.zeilenOk, 1);
  const a = res.ergebnisse.find(r => r.mitarbeiter === 'A');
  assert.equal(a.arbeitsstunden, 7.5);
  assert.equal(a.fehlerhafteZeilen, 8); // ungültiges Datum hat keinen Monat
  assert.equal(res.ohneZuordnung.length, 2);
  assert.match(res.fehler.find(f => f.nr === 10).grund, /überschneidet/);
});

test('ohne Kopfzeile, mit BOM, CRLF und Anführungszeichen', () => {
  const res = auswerten('﻿"A";"2026-11-02";"08:00";"16:00";"0"\r\nA;2026-11-03;08:00;16:00;0\r\n');
  assert.equal(res.fehler.length, 0);
  assert.equal(res.ergebnisse[0].arbeitsstunden, 16);
});
