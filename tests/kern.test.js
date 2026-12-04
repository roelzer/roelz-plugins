import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { auswerten, formatStunden, formatDezimal, alsCsv } from '../src/stundenzettel.js';

test('Beispieldatei: Summen je Mitarbeiter und Monat (von Hand nachgerechnet)', () => {
  const { ergebnisse, fehler } = auswerten(readFileSync(new URL('../beispiel/stundenzettel.csv', import.meta.url), 'utf8'));
  // Anna: Mo 8:00 + Di 9:45 (Ü 1:45) + Sa 4:00 + So 9:00 (Ü 1:00) + Nachtschicht Mo 7:30
  assert.deepEqual(ergebnisse[0], { mitarbeiter: 'Anna Berger', monat: '2026-11', arbeitsminuten: 2295, ueberminuten: 165, wochenendminuten: 780, tage: 5 });
  // Ben 02.11.: 4:00 + 5:30 = 9:30 an einem Tag → Ü 1:30; dritte Zeile überschneidet sich
  assert.deepEqual(ergebnisse[1], { mitarbeiter: 'Ben Krause', monat: '2026-11', arbeitsminuten: 570, ueberminuten: 90, wochenendminuten: 0, tage: 1 });
  assert.deepEqual(ergebnisse[2], { mitarbeiter: 'Ben Krause', monat: '2026-12', arbeitsminuten: 360, ueberminuten: 0, wochenendminuten: 360, tage: 1 });
  assert.deepEqual(fehler.map((f) => f.zeile), [9, 10, 11, 13, 14, 15, 16]);
});

test('Kopfzeile, BOM, CRLF, Anführungszeichen', () => {
  const r = auswerten('﻿mitarbeiter;DATUM;Beginn;Ende;Pause_min\r\n"Müller; Hans";2024-02-29;06:00;24:00;60\r\n');
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].mitarbeiter, 'Müller; Hans');
  assert.equal(r.ergebnisse[0].arbeitsminuten, 17 * 60);
  assert.equal(r.ergebnisse[0].ueberminuten, 9 * 60);
});

test('Ungültige Kalenderdaten und Zeiten', () => {
  const r = auswerten(['X;29.02.2025;08:00;16:00;0', 'X;01.01.2026;24:00;16:00;0', 'X;01.01.2026;08:60;16:00;0', 'X;01.01.2026;08:00;08:00;0', 'X;01.01.2026;08:00;16:00;-5', 'X;01.01.2026;08:00;16:00;7,5'].join('\n'));
  assert.equal(r.ergebnisse.length, 0);
  assert.deepEqual(r.fehler.map((f) => f.zeile), [1, 2, 3, 4, 5, 6]);
});

test('Überschneidung über Mitternacht wird erkannt, angrenzende Schicht nicht', () => {
  const r = auswerten('X;01.01.2026;22:00;06:00;0\nX;02.01.2026;05:00;07:00;0\nX;02.01.2026;06:00;07:00;0');
  assert.deepEqual(r.fehler.map((f) => f.zeile), [2]);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 9 * 60);
});

test('Formatierung', () => {
  assert.equal(formatStunden(510), '8:30');
  assert.equal(formatStunden(0), '0:00');
  assert.equal(formatDezimal(20), '0,33');
  assert.match(alsCsv(auswerten('X;01.01.2026;08:00;16:20;0')), /X;2026-01;1;8:20;8,33;0:20;0,33;0:00;0,00/);
});

test('stundenzettel.html ist aus Vorlage und Kernlogik aktuell gebaut', async () => {
  const { baue } = await import('../werkzeug/bauen.mjs');
  assert.equal(readFileSync(new URL('../stundenzettel.html', import.meta.url), 'utf8'), baue());
});
