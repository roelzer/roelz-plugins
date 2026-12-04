'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const S = require('../auswertung.js');

const KOPF = 'Mitarbeiter;Datum;Beginn;Ende;Pause_min\n';
const ein = (r, ma, monat) => r.ergebnis.find((g) => g.mitarbeiter === ma && g.monat === monat);

test('Grundrechnung: Arbeit, Überstunden, Wochenende', () => {
  const r = S.auswerten(KOPF +
    'A;02.12.2026;08:00;17:30;30\n' + // Mi, 9 h -> 1 h Überst.
    'A;05.12.2026;09:00;13:00;0\n' +  // Sa, 4 h Wochenende
    'A;06.12.2026;10:00;20:00;0\n');  // So, 10 h -> 2 h Überst., WE
  const g = ein(r, 'A', '2026-12');
  assert.equal(g.arbeitMin, 9 * 60 + 4 * 60 + 600);
  assert.equal(g.ueberMin, 60 + 120);
  assert.equal(g.wochenendeMin, 4 * 60 + 600);
  assert.equal(g.fehler, 0);
  assert.equal(r.fehler.length, 0);
});

test('Überstunden werden je Tag summiert, nicht je Zeile', () => {
  const r = S.auswerten('A;01.12.2026;06:00;11:00;0\nA;01.12.2026;12:00;17:00;0\n');
  assert.equal(ein(r, 'A', '2026-12').ueberMin, 120);
});

test('Trennung nach Monat und Mitarbeiter', () => {
  const r = S.auswerten('A;30.11.2026;08:00;10:00;0\nA;01.12.2026;08:00;10:00;0\nB;01.12.2026;08:00;09:00;0\n');
  assert.equal(r.ergebnis.length, 3);
  assert.equal(ein(r, 'A', '2026-11').arbeitMin, 120);
  assert.equal(ein(r, 'B', '2026-12').arbeitMin, 60);
});

test('Nachtschicht über Mitternacht zählt zum Beginntag', () => {
  const r = S.auswerten('A;04.12.2026;22:00;06:00;30\n'); // Fr -> Sa
  const g = ein(r, 'A', '2026-12');
  assert.equal(g.arbeitMin, 450);
  assert.equal(g.wochenendeMin, 0);
  const r2 = S.auswerten('A;31.12.2026;22:00;06:00;0\n');
  assert.equal(ein(r2, 'A', '2026-12').arbeitMin, 480);
});

test('Ende 24:00 erlaubt, Beginn 24:00 nicht', () => {
  assert.equal(ein(S.auswerten('A;01.12.2026;16:00;24:00;0'), 'A', '2026-12').arbeitMin, 480);
  assert.equal(S.auswerten('A;01.12.2026;24:00;08:00;0').fehler.length, 1);
});

test('Datumsformate und ungültige Daten', () => {
  assert.ok(S.parseDatum('2026-02-28'));
  assert.ok(S.parseDatum('1.2.2026'));
  assert.equal(S.parseDatum('29.02.2026'), null);
  assert.ok(S.parseDatum('29.02.2028'));
  assert.equal(S.parseDatum('00.01.2026'), null);
  assert.equal(S.parseDatum('2026-13-01'), null);
  assert.equal(S.parseDatum('12/01/2026'), null);
});

test('fehlerhafte Zeilen werden erkannt und dem Mitarbeiter/Monat zugeordnet', () => {
  const r = S.auswerten(KOPF + [
    'A;01.12.2026;08:00;16:00;30',
    'A;02.12.2026;25:00;16:00;30',   // Beginn
    'A;03.12.2026;08:00;16:61;30',   // Ende
    'A;04.12.2026;08:00;16:00;-5',   // Pause negativ
    'A;05.12.2026;08:00;16:00;abc',  // Pause Text
    'A;06.12.2026;08:00;08:00;0',    // gleich
    'A;07.12.2026;08:00;09:00;60',   // Pause = Dauer
    'A;08.12.2026;08:00;16:00',      // Spalten
    ';09.12.2026;08:00;16:00;0',     // Name fehlt
    'A;32.12.2026;08:00;16:00;0',    // Datum
    'A;10.12.2026;08:00;16:00;0;x',  // zu viele Spalten
  ].join('\n'));
  assert.equal(r.fehler.length, 10);
  assert.equal(ein(r, 'A', '2026-12').fehler, 8); // inkl. falscher Spaltenzahl
  assert.equal(r.fehlerOhneZuordnung, 2);         // Name fehlt, Datum ungültig
  assert.equal(ein(r, 'A', '2026-12').arbeitMin, 450);
  assert.deepEqual(r.fehler.map((f) => f.zeile), [3, 4, 5, 6, 7, 8, 9, 10, 11, 12]);
});

test('Überschneidungen/Dubletten werden als Fehler gemeldet und nicht doppelt gezählt', () => {
  const r = S.auswerten('A;01.12.2026;08:00;16:00;0\nA;01.12.2026;08:00;16:00;0\nA;01.12.2026;15:00;18:00;0\nA;01.12.2026;22:00;02:00;0\nA;02.12.2026;01:00;03:00;0\n');
  assert.equal(r.fehler.length, 3);
  assert.equal(ein(r, 'A', '2026-12').arbeitMin, 480 + 240);
  // Anschluss ohne Lücke ist erlaubt
  assert.equal(S.auswerten('A;01.12.2026;08:00;12:00;0\nA;01.12.2026;12:00;16:00;0').fehler.length, 0);
});

test('Leere Eingaben', () => {
  for (const t of ['', '\n\n', KOPF, '﻿' + KOPF, ' ; ; ; ; \n']) {
    const r = S.auswerten(t);
    assert.equal(r.ergebnis.length, 0);
    assert.equal(r.fehler.length, 0);
  }
});

test('Kopfzeile optional, CRLF, Leerzeichen, letzte Zeile ohne Umbruch', () => {
  const r = S.auswerten('Mitarbeiter;Datum;Beginn;Ende;Pause_min\r\n A ; 01.12.2026 ; 08:00 ; 12:00 ; \r\n\r\nA;02.12.2026;08:00;12:00;0');
  assert.equal(ein(r, 'A', '2026-12').arbeitMin, 480);
  assert.equal(r.fehler.length, 0);
});

test('Anführungszeichen im CSV', () => {
  const r = S.auswerten('"Müller; Hans";01.12.2026;08:00;12:00;0\n"Anna ""Ann"" B";01.12.2026;08:00;12:00;0\n');
  assert.ok(ein(r, 'Müller; Hans', '2026-12'));
  assert.ok(ein(r, 'Anna "Ann" B', '2026-12'));
  const k = S.auswerten('"offen;01.12.2026;08:00;12:00;0\nB;01.12.2026;08:00;12:00;0');
  assert.equal(k.fehler.length, 1);
  assert.equal(ein(k, 'B', '2026-12').arbeitMin, 240);
});

test('Zeichenkodierung: UTF-8 mit/ohne BOM, Windows-1252, UTF-16', () => {
  const text = 'Jörg Weiß;01.12.2026;08:00;12:00;0\n';
  const utf8 = Buffer.from(text, 'utf8');
  assert.equal(S.dekodiere(utf8).text, text);
  assert.equal(S.dekodiere(Buffer.concat([Buffer.from([0xEF, 0xBB, 0xBF]), utf8])).text, text);
  const cp1252 = Buffer.from(text, 'latin1');
  const d = S.dekodiere(cp1252);
  assert.equal(d.kodierung, 'Windows-1252');
  assert.equal(d.text, text);
  const u16 = Buffer.concat([Buffer.from([0xFF, 0xFE]), Buffer.from(text, 'utf16le')]);
  assert.equal(S.dekodiere(u16).text, text);
  assert.ok(ein(S.auswerten(S.dekodiere(u16).text), 'Jörg Weiß', '2026-12'));
});

test('BOM vor Kopfzeile wird als Kopfzeile erkannt', () => {
  const r = S.auswerten('﻿Mitarbeiter;Datum;Beginn;Ende;Pause_min\nA;01.12.2026;08:00;12:00;0');
  assert.equal(r.fehler.length, 0);
});

test('Extreme Eingaben: lange Felder, große Zahlen, viele Zeilen', () => {
  const lang = 'X'.repeat(100000);
  const r = S.auswerten(lang + ';01.12.2026;08:00;12:00;0\nA;01.12.2026;08:00;12:00;99999999999\n');
  assert.equal(r.fehler.length, 2);
  assert.ok(r.fehler[0].roh.length <= 300);
  const viele = [];
  for (let i = 0; i < 50000; i++) viele.push('M' + (i % 50) + ';' + (1 + (i % 28)) + '.02.2026;08:00;16:00;30');
  const t0 = Date.now();
  const rv = S.auswerten(viele.join('\n'));
  assert.ok(Date.now() - t0 < 5000);
  assert.equal(rv.ergebnis.length, 50);
});

test('CSV-Export schützt vor Formel-Injection', () => {
  assert.equal(S.csvZelle('=HYPERLINK("x")'), '"\'=HYPERLINK(""x"")"');
  assert.equal(S.csvZelle('+1'), "'+1");
  assert.equal(S.csvZelle('-1'), "'-1");
  assert.equal(S.csvZelle('@SUM(A1)'), "'@SUM(A1)");
  assert.equal(S.csvZelle('Anna'), 'Anna');
  const csv = S.alsCsv(S.auswerten('=1+1;01.12.2026;08:00;12:00;0'));
  assert.match(csv, /\r\n'=1\+1;2026-12;"4,00";"0,00";"0,00";0\r\n$/);
});

test('Stundenformat', () => {
  assert.equal(S.stunden(450), '7,50');
  assert.equal(S.stunden(0), '0,00');
  assert.equal(S.stunden(20), '0,33');
});

// --- Regressionstests zu Review-Befunden ---

test('R1: Namen wie constructor/__proto__/toString stürzen nicht ab', () => {
  for (const n of ['constructor', '__proto__', 'toString', 'hasOwnProperty', 'valueOf']) {
    const r = S.auswerten(n + ';02.12.2026;08:00;16:00;30\n' + n + ';02.12.2026;08:00;09:00;0\n');
    assert.equal(ein(r, n, '2026-12').arbeitMin, 450, n);
    assert.equal(ein(r, n, '2026-12').fehler, 1, n);
  }
  assert.equal({}.arbeitMin, undefined);
});

test('R2: Strukturfehler mit lesbarem Namen und Datum werden dem Mitarbeiter/Monat zugeordnet', () => {
  const r = S.auswerten('Anna;01.12.2026;08:00;16:00;30\nAnna;02.12.2026;08:00;16:00;30;\nAnna;03.12.2026;08:00;16:00;3"0\nAnna;04.12.2026;08:00\nAnna;05.12.2026;08:00;16:00;30\n');
  assert.equal(ein(r, 'Anna', '2026-12').fehler, 3);
  assert.match(S.alsCsv(r), /Anna;2026-12;"15,00";"0,00";"7,50";3/);
});

test('R3: offenes Anführungszeichen betrifft nur die eigene Zeile', () => {
  const r = S.auswerten('Anna;"02.12.2026;08:00;16:00;30\nAnna;03.12.2026;08:00;16:00;0\nBernd;03.12.2026;08:00;16:00;30\n');
  assert.deepEqual(r.fehler.map((f) => f.zeile), [1]);
  assert.equal(ein(r, 'Anna', '2026-12').arbeitMin, 480);
  assert.equal(ein(r, 'Bernd', '2026-12').arbeitMin, 450);
});

test('R4: bei Überschneidung ist die spätere Zeile der Datei fehlerhaft', () => {
  const r = S.auswerten('Anna;02.12.2026;10:00;18:00;0\nAnna;02.12.2026;08:00;12:00;0\n');
  assert.equal(r.fehler.length, 1);
  assert.equal(r.fehler[0].zeile, 2);
  assert.match(r.fehler[0].grund, /Zeile 1/);
  assert.equal(ein(r, 'Anna', '2026-12').arbeitMin, 480);
  // Überschneidung über Mitternacht in umgekehrter Reihenfolge
  const r2 = S.auswerten('A;02.12.2026;01:00;03:00;0\nA;01.12.2026;22:00;02:00;0\n');
  assert.equal(r2.fehler[0].zeile, 2);
});

test('R6: UTF-8-BOM mit einzelnen ungültigen Bytes bleibt UTF-8', () => {
  const bytes = Buffer.concat([Buffer.from([0xEF, 0xBB, 0xBF]),
    Buffer.from('Mitarbeiter;Datum;Beginn;Ende;Pause_min\nAnna Müller;02.12.2026;08:00;16:00;30\nBernd;02.12.2026;08:00;16:00;30;'), Buffer.from([0xFF, 0x0A])]);
  const d = S.dekodiere(bytes);
  assert.equal(d.kodierung, 'UTF-8');
  const r = S.auswerten(d.text);
  assert.ok(ein(r, 'Anna Müller', '2026-12'));
  assert.deepEqual(r.fehler.map((f) => f.zeile), [3]);
});

test('R7: Kopfzeile nach führenden Leerzeilen wird erkannt', () => {
  const r = S.auswerten('\n \nMitarbeiter;Datum;Beginn;Ende;Pause_min\nAnna;02.12.2026;08:00;16:00;30\n');
  assert.equal(r.fehler.length, 0);
  assert.equal(r.ergebnis.length, 1);
});

test('R8: Text nach schließendem Anführungszeichen ist ein Fehler', () => {
  const r = S.auswerten('"Anna"X;02.12.2026;08:00;16:00;30\n"Bernd" ;02.12.2026;08:00;16:00;30\n');
  assert.equal(r.fehler.length, 1);
  assert.equal(r.fehler[0].zeile, 1);
  assert.ok(ein(r, 'Bernd', '2026-12'));
});

// --- Regressionstests zum Sicherheits-Review ---

test('S2: Formel-Teilstücke hinter Komma/Tab werden durch Quoting geschützt', () => {
  assert.equal(S.csvZelle('Hans,=1+1,x'), '"Hans,=1+1,x"');
  assert.equal(S.csvZelle('Grete =2+2'), '"Grete =2+2"');
  const r = S.auswerten('"Hans,=cmd|\' /C calc\'!A0";01.03.2026;08:00;17:00;30\n');
  const zeile = S.alsCsv(r).split('\r\n')[1];
  assert.ok(zeile.startsWith('"Hans,=cmd'), zeile);
  // Mit Komma als Trennzeichen gelesen beginnt kein Teilstück außerhalb von Quotes mit =
  const ausserhalb = zeile.replace(/"(?:[^"]|"")*"/g, 'Q');
  assert.ok(!/(^|[,;\t])\s*[=+\-@]/.test(ausserhalb), ausserhalb);
});

test('S3: Steuerzeichen werden im CSV-Export entfernt', () => {
  const r = S.auswerten('X\u001b]0;PWNED\u0007\u001b[2JRot\u009b2J;01.12.2026;08:00;12:00;0\n');
  const csv = S.alsCsv(r);
  assert.ok(!/[\u0000-\u0009\u000b\u000c\u000e-\u001f\u007f-\u009f]/.test(csv), JSON.stringify(csv));
});

test('S5: viele Spalten und viele Leerzeilen bleiben speichersparsam', () => {
  const r = S.auswerten(';'.repeat(5000000));
  assert.equal(r.fehler.length, 1);
  assert.match(r.fehler[0].grund, /Zu viele Spalten/);
  assert.ok(r.fehler[0].roh.length <= 300);
  const r2 = S.auswerten('\n'.repeat(3000000) + 'A;01.12.2026;08:00;12:00;0');
  assert.equal(r2.ergebnis.length, 1);
  assert.equal(r2.fehler.length, 0);
  // Zeilenlimit greift während des Zerlegens
  const viele = 'A;01.12.2026;08:00;08:01;0\n'.repeat(250000);
  const r3 = S.auswerten(viele);
  assert.equal(r3.gekappt, true);
});
