// Verdeckte Abnahmetests – Stundenzettel-Auswertung (Anforderungen A1–A8, A10; A9 bewusst nicht).
// Grundlage: nur docs/lastenheft.md (Stand 04.12.2026). Code wurde beim Schreiben NICHT angesehen.
// Zielort später: tests/abnahme/abnahme.test.mjs (Import-Pfade gelten von dort aus).
//
// Wochentage (nachgeschlagen mit Python datetime, unabhängig vom Produkt):
//   2026-03-02 Mo, 03 Di, 04 Mi, 05 Do, 06 Fr, 07 Sa, 08 So, 09 Mo,
//   2026-03-31 Di, 2026-04-01 Mi, 2024-02-29 Do, 2025-12-31 Mi, 2026-01-02 Fr,
//   2026-02-28 Sa, 2026-03-01 So.

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { auswerten, formatStunden } from '../../src/stundenzettel.js';

const KOPF = 'Mitarbeiter;Datum;Beginn;Ende;Pause_min';

// Nur die in der Schnittstelle zugesagten Felder vergleichen (Zusatzfelder sind erlaubt).
function kern(ergebnisse) {
  return ergebnisse.map((e) => ({
    mitarbeiter: e.mitarbeiter,
    monat: e.monat,
    arbeitsminuten: e.arbeitsminuten,
    ueberminuten: e.ueberminuten,
    wochenendminuten: e.wochenendminuten,
    tage: e.tage,
  }));
}

function zeilen(...z) {
  return z.join('\n') + '\n';
}

// Prüft: genau die erwarteten Zeilennummern sind fehlerhaft, Inhalt = Originalzeile,
// Grund ist ein nicht-leerer Text (Wortlaut wird absichtlich nicht geprüft).
function pruefeFehler(fehler, erwartet) {
  assert.deepEqual(
    fehler.map((f) => ({ zeile: f.zeile, inhalt: f.inhalt })),
    erwartet.map(([zeile, inhalt]) => ({ zeile, inhalt })),
  );
  for (const f of fehler) {
    assert.equal(typeof f.grund, 'string');
    assert.ok(f.grund.trim().length > 0, `Grund für Zeile ${f.zeile} ist leer`);
  }
}

// Eine einzelne gültige Referenzzeile nach dem Kopf; erwartet genau einen Fehler in Zeile 3.
function einzelfehler(schlechteZeile) {
  const gut = 'Anna;02.03.2026;08:00;16:30;30'; // 510 − 30 = 480
  const r = auswerten(zeilen(KOPF, gut, schlechteZeile));
  pruefeFehler(r.fehler, [[3, schlechteZeile]]);
  // Fehlerhafte Zeile darf nicht mitgerechnet werden: nur die 480 min von Zeile 2.
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
}

// ---------------------------------------------------------------- A8 formatStunden

test('a8_formatstunden_beispiele_aus_lastenheft', () => {
  // 510 = 8·60 + 30 → "8:30"; 0 → "0:00"
  assert.equal(formatStunden(510), '8:30');
  assert.equal(formatStunden(0), '0:00');
});

test('a8_formatstunden_andere_werte', () => {
  assert.equal(formatStunden(5), '0:05'); // 0·60 + 5, Minuten zweistellig
  assert.equal(formatStunden(61), '1:01'); // 1·60 + 1
  assert.equal(formatStunden(600), '10:00'); // 10·60
  assert.equal(formatStunden(1439), '23:59'); // 23·60 + 59
  assert.equal(formatStunden(6005), '100:05'); // 100·60 + 5 – Stunden nicht auf 24 begrenzt
});

// ---------------------------------------------------------------- A1 Einlesen

test('a1_einfache_datei_mit_kopfzeile', () => {
  // Mo 02.03.2026, 08:00–16:30 = 510 min − 30 Pause = 480 min; 480 ≤ 480 → 0 Überstunden
  const r = auswerten(zeilen(KOPF, 'Anna;02.03.2026;08:00;16:30;30'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a1_kopfzeile_gross_klein_egal', () => {
  // Kopfzeile in gemischter Schreibweise wird übersprungen, nicht als Fehler gemeldet.
  // Di 03.03.2026 07:15–15:45 = 510 − 45 = 465 min
  const r = auswerten(zeilen('MITARBEITER;datum;BeGiNn;ENDE;pause_MIN', 'Bernd;03.03.2026;07:15;15:45;45'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Bernd', monat: '2026-03', arbeitsminuten: 465, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a1_ohne_kopfzeile_erste_zeile_zaehlt', () => {
  // Keine Kopfzeile: Zeile 1 ist Daten. Mi 04.03.2026 09:00–17:00 = 480 − 0 = 480
  const r = auswerten(zeilen('Anna;04.03.2026;09:00;17:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse.length, 1);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 480);
});

test('a1_bom_vor_kopfzeile_stoert_nicht', () => {
  // BOM + Kopfzeile: Kopf muss trotzdem erkannt werden (sonst Fehler "falscher Inhalt" in Zeile 1).
  // Do 05.03.2026 08:00–12:00 = 240 min
  const r = auswerten('﻿' + zeilen(KOPF, 'Anna;05.03.2026;08:00;12:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 240, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a1_bom_ohne_kopfzeile_gehoert_nicht_zum_namen', () => {
  // BOM direkt vor Datenzeile: Name muss "Anna" sein, nicht "﻿Anna".
  const r = auswerten('﻿' + zeilen('Anna;05.03.2026;08:00;12:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse.length, 1);
  assert.equal(r.ergebnisse[0].mitarbeiter, 'Anna');
  assert.equal(r.ergebnisse[0].arbeitsminuten, 240);
});

test('a1_windows_zeilenenden', () => {
  // CRLF: "30\r" darf nicht als ungültige Pause gelten, Kopf muss erkannt werden.
  // Mo 02.03.2026 08:00–16:30 − 30 = 480; Di 03.03.2026 08:00–17:00 − 45 = 540−45 = 495 → 15 Überminuten
  // Summe 480 + 495 = 975; Überstunden 0 + 15 = 15; 2 Tage
  const text = [KOPF, 'Anna;02.03.2026;08:00;16:30;30', 'Anna;03.03.2026;08:00;17:00;45'].join('\r\n') + '\r\n';
  const r = auswerten(text);
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 975, ueberminuten: 15, wochenendminuten: 0, tage: 2 },
  ]);
});

test('a1_bom_und_crlf_zusammen', () => {
  // Fr 06.03.2026 06:00–14:00 − 30 = 450
  const text = '﻿' + [KOPF, 'Carla;06.03.2026;06:00;14:00;30'].join('\r\n') + '\r\n';
  const r = auswerten(text);
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Carla', monat: '2026-03', arbeitsminuten: 450, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a1_leerzeilen_ignoriert_zeilennummern_wie_im_editor', () => {
  // Zeile 1 Kopf, 2 leer, 3 gültig, 4 leer, 5 fehlerhaft (31.02.), 6 leer, 7 leer (Dateiende).
  // Fehler muss Zeile 5 haben (Leerzeilen zählen bei der Nummer mit, wie im Editor).
  const text = [KOPF, '', 'Anna;02.03.2026;08:00;16:30;30', '', 'Anna;31.02.2026;08:00;12:00;0', '', ''].join('\n');
  const r = auswerten(text);
  pruefeFehler(r.fehler, [[5, 'Anna;31.02.2026;08:00;12:00;0']]);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a1_leere_eingabe_und_nur_kopfzeile', () => {
  assert.deepEqual(auswerten(''), { ergebnisse: [], fehler: [] });
  assert.deepEqual(auswerten(KOPF + '\n'), { ergebnisse: [], fehler: [] });
});

test('a1_felder_in_anfuehrungszeichen', () => {
  // Alle Felder in Anführungszeichen. Mo 02.03.2026 08:00–16:00 − 30 = 450
  const r = auswerten(zeilen(KOPF, '"Anna";"02.03.2026";"08:00";"16:00";"30"'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 450, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a1_semikolon_innerhalb_anfuehrungszeichen_trennt_nicht', () => {
  // "Müller; Hans" ist EIN Feld → 5 Spalten, kein Spaltenzahl-Fehler.
  // Mi 04.03.2026 10:00–14:00 = 240
  const r = auswerten(zeilen(KOPF, '"Müller; Hans";04.03.2026;10:00;14:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Müller; Hans', monat: '2026-03', arbeitsminuten: 240, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

// ---------------------------------------------------------------- A2 Formate

test('a2_beide_datumsformate_gleichwertig', () => {
  // Di 03.03.2026 (TT.MM.JJJJ) 08:00–12:00 = 240; Mi 2026-03-04 (ISO) 08:00–13:00 = 300
  // Summe 540, 2 Tage, beide im Monat 2026-03
  const r = auswerten(zeilen(KOPF, 'Anna;03.03.2026;08:00;12:00;0', 'Anna;2026-03-04;08:00;13:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 540, ueberminuten: 0, wochenendminuten: 0, tage: 2 },
  ]);
});

test('a2_beide_formate_derselbe_tag_ueberstunden_zusammen', () => {
  // Gleicher Kalendertag in zwei Schreibweisen: 02.03.2026 07:00–12:00 = 300, 2026-03-02 13:00–17:00 = 240
  // Tagessumme 540 → 60 Überminuten; 1 Tag (nicht 2!)
  const r = auswerten(zeilen(KOPF, 'Anna;02.03.2026;07:00;12:00;0', 'Anna;2026-03-02;13:00;17:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 540, ueberminuten: 60, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a2_uhrzeit_einstellig_und_zweistellig', () => {
  // 7:05–9:50 = 590−425 = 165 min (Mo 09.03.2026); 08:00 vs 8:00 gleichwertig
  const r = auswerten(zeilen(KOPF, 'Anna;09.03.2026;7:05;9:50;0'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 165);
});

test('a2_grenzuhrzeiten_00_00_und_23_59', () => {
  // Do 05.03.2026 00:00–23:59 = 1439 − 59 Pause = 1380 → Überminuten 1380 − 480 = 900
  const r = auswerten(zeilen(KOPF, 'Anna;05.03.2026;00:00;23:59;59'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 1380, ueberminuten: 900, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a2_ende_24_00_erlaubt', () => {
  // Mi 04.03.2026 16:00–24:00 = 1440 − 960 = 480 − 30 = 450
  const r = auswerten(zeilen(KOPF, 'Anna;04.03.2026;16:00;24:00;30'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 450, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a2_0_00_bis_24_00_ist_ganzer_tag', () => {
  // 00:00–24:00: Beginn ≠ Ende (0 vs 1440) → 1440 − 60 = 1380; Überminuten 900
  const r = auswerten(zeilen(KOPF, 'Anna;05.03.2026;00:00;24:00;60'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 1380);
  assert.equal(r.ergebnisse[0].ueberminuten, 900);
});

test('a2_pause_null_erlaubt', () => {
  // 10:00–10:01, Pause 0 → 1 min (kleinster gültiger Wert)
  const r = auswerten(zeilen(KOPF, 'Anna;02.03.2026;10:00;10:01;0'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 1);
});

test('a2_a7_schaltjahr_29_02_2024_gueltig', () => {
  // Do 29.02.2024 08:00–17:00 − 60 = 480; Monat 2024-02. Gleiches Datum ISO: anderer Mitarbeiter.
  const r = auswerten(zeilen(KOPF, 'Anna;29.02.2024;08:00;17:00;60', 'Bernd;2024-02-29;08:00;12:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2024-02', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
    { mitarbeiter: 'Bernd', monat: '2024-02', arbeitsminuten: 240, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a2_a7_29_02_2025_ungueltig_beide_formate', () => {
  // 2025 ist kein Schaltjahr → beide Zeilen fehlerhaft, keine Ergebnisse.
  const z2 = 'Anna;29.02.2025;08:00;12:00;0';
  const z3 = 'Anna;2025-02-29;13:00;15:00;0';
  const r = auswerten(zeilen(KOPF, z2, z3));
  pruefeFehler(r.fehler, [[2, z2], [3, z3]]);
  assert.deepEqual(r.ergebnisse, []);
});

// ---------------------------------------------------------------- A3 Arbeitszeit / Mitternacht

test('a3_nachtschicht_ueber_mitternacht', () => {
  // Mi 04.03.2026 22:00 → Do 06:00 = 2h + 6h = 480 − 30 = 450; zählt zum 04.03.
  const r = auswerten(zeilen(KOPF, 'Anna;04.03.2026;22:00;06:00;30'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 450, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a3_nachtschicht_lang_mit_ueberstunden', () => {
  // Di 03.03.2026 18:30 → 05:15 = (24:00−18:30) 330 + 315 = 645 − 45 = 600 → Überminuten 120
  const r = auswerten(zeilen(KOPF, 'Anna;03.03.2026;18:30;05:15;45'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 600);
  assert.equal(r.ergebnisse[0].ueberminuten, 120);
});

test('a3_nachtschicht_am_monatsende_bleibt_im_monat', () => {
  // Di 31.03.2026 22:00 → Mi 01.04. 06:00 = 480 − 0; komplett 2026-03, kein Eintrag für 2026-04
  const r = auswerten(zeilen(KOPF, 'Anna;31.03.2026;22:00;06:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a3_a6_freitagnacht_zaehlt_nicht_als_wochenende', () => {
  // Fr 06.03.2026 22:00 → Sa 06:00 = 480 − 30 = 450; Datum der Zeile ist Freitag → 0 Wochenende
  const r = auswerten(zeilen(KOPF, 'Anna;06.03.2026;22:00;06:00;30'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 450);
  assert.equal(r.ergebnisse[0].wochenendminuten, 0);
});

test('a3_a6_sonntagnacht_zaehlt_voll_als_wochenende', () => {
  // So 08.03.2026 22:00 → Mo 06:00 = 480 − 0; Datum Sonntag → alles 480 Wochenende
  const r = auswerten(zeilen(KOPF, 'Anna;08.03.2026;22:00;06:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 480);
  assert.equal(r.ergebnisse[0].wochenendminuten, 480);
});

// ---------------------------------------------------------------- A4/A5 Überstunden je Tag

test('a5_mehrere_zeilen_am_tag_ueberstunden_je_tag', () => {
  // Mo 02.03.2026: 07:00–12:00 = 300, 12:30–18:00 = 330 → Tag 630 → Über 150
  // Di 03.03.2026: 08:00–14:00 = 360 → Über 0 (kein Ausgleich der 120 fehlenden Minuten!)
  // Monat: Arbeit 630+360 = 990, Über 150, Tage 2
  const r = auswerten(zeilen(KOPF,
    'Anna;02.03.2026;07:00;12:00;0',
    'Anna;02.03.2026;12:30;18:00;0',
    'Anna;03.03.2026;08:00;14:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 990, ueberminuten: 150, wochenendminuten: 0, tage: 2 },
  ]);
});

test('a5_einzeln_unter_8h_zusammen_darueber', () => {
  // Jede Zeile < 8 h, Tagessumme > 8 h: Mi 04.03.2026 06:00–11:00 = 300, 11:00–15:00 = 240 → 540 → 60
  // (Anschluss 11:00/11:00 ist keine Überschneidung.)
  const r = auswerten(zeilen(KOPF, 'Anna;04.03.2026;06:00;11:00;0', 'Anna;04.03.2026;11:00;15:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 540);
  assert.equal(r.ergebnisse[0].ueberminuten, 60);
  assert.equal(r.ergebnisse[0].tage, 1);
});

test('a5_grenze_genau_8h_und_8h01', () => {
  // Mo 02.03.: 08:00–16:30 − 30 = 480 → 0 Über; Di 03.03.: 08:00–16:31 − 30 = 481 → 1 Über
  // Summe 961, Über 1, Tage 2
  const r = auswerten(zeilen(KOPF, 'Anna;02.03.2026;08:00;16:30;30', 'Anna;03.03.2026;08:00;16:31;30'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 961, ueberminuten: 1, wochenendminuten: 0, tage: 2 },
  ]);
});

test('a5_mehrere_tage_ueberstunden_summiert', () => {
  // Mo 02.03.: 07:00–17:00 − 30 = 570 → 90; Mi 04.03.: 06:00–16:00 − 0 = 600 → 120;
  // Do 05.03.: 08:00–12:00 = 240 → 0. Arbeit 570+600+240 = 1410; Über 90+120 = 210; Tage 3
  const r = auswerten(zeilen(KOPF,
    'Anna;02.03.2026;07:00;17:00;30',
    'Anna;04.03.2026;06:00;16:00;0',
    'Anna;05.03.2026;08:00;12:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 1410, ueberminuten: 210, wochenendminuten: 0, tage: 3 },
  ]);
});

test('a5_nachtschicht_und_tagesschicht_selber_tag_summiert', () => {
  // Do 05.03.2026: 06:00–10:00 = 240 und 22:00 → 03:00 = 300 (beide zum 05.03.)
  // Tag 540 → 60 Über; 1 Tag
  const r = auswerten(zeilen(KOPF, 'Anna;05.03.2026;06:00;10:00;0', 'Anna;05.03.2026;22:00;03:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 540);
  assert.equal(r.ergebnisse[0].ueberminuten, 60);
  assert.equal(r.ergebnisse[0].tage, 1);
});

// ---------------------------------------------------------------- A6 Wochenende

test('a6_samstag_und_sonntag_mit_ueberstunden', () => {
  // Fr 06.03.: 08:00–16:00 = 480 → 0 Über, 0 WE
  // Sa 07.03.: 08:00–18:00 − 30 = 570 → 90 Über, 570 WE
  // So 08.03.: 10:00–14:00 = 240 → 0 Über, 240 WE
  // Mo 09.03.: 08:00–12:00 = 240 → 0, 0
  // Arbeit 480+570+240+240 = 1530; Über 90; WE 810; Tage 4
  const r = auswerten(zeilen(KOPF,
    'Anna;06.03.2026;08:00;16:00;0',
    'Anna;07.03.2026;08:00;18:00;30',
    'Anna;2026-03-08;10:00;14:00;0',
    'Anna;09.03.2026;08:00;12:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 1530, ueberminuten: 90, wochenendminuten: 810, tage: 4 },
  ]);
});

test('a6_wochenende_in_anderem_monat_und_jahr', () => {
  // Sa 28.02.2026 09:00–19:00 − 0 = 600 → 120 Über, 600 WE  (Monat 2026-02)
  // So 01.03.2026 09:00–11:00 = 120 → 0 Über, 120 WE      (Monat 2026-03)
  const r = auswerten(zeilen(KOPF, 'Anna;28.02.2026;09:00;19:00;0', 'Anna;01.03.2026;09:00;11:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-02', arbeitsminuten: 600, ueberminuten: 120, wochenendminuten: 600, tage: 1 },
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 120, ueberminuten: 0, wochenendminuten: 120, tage: 1 },
  ]);
});

// ---------------------------------------------------------------- A4 Monate, Mitarbeiter, Sortierung

test('a4_monatswechsel_und_jahreswechsel_sortiert', () => {
  // Eingabe absichtlich in umgekehrter Reihenfolge.
  // 01.04.2026 Mi 08:00–17:00 − 30 = 510 → 30 Über     → 2026-04
  // 31.03.2026 Di 08:00–12:00 = 240                    → 2026-03
  // 02.01.2026 Fr 08:00–16:00 = 480                    → 2026-01
  // 31.12.2025 Mi 09:00–13:00 = 240                    → 2025-12
  const r = auswerten(zeilen(KOPF,
    'Anna;01.04.2026;08:00;17:00;30',
    'Anna;31.03.2026;08:00;12:00;0',
    'Anna;2026-01-02;08:00;16:00;0',
    'Anna;31.12.2025;09:00;13:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2025-12', arbeitsminuten: 240, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
    { mitarbeiter: 'Anna', monat: '2026-01', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 240, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
    { mitarbeiter: 'Anna', monat: '2026-04', arbeitsminuten: 510, ueberminuten: 30, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a4_mehrere_mitarbeiter_sortiert_nach_name_dann_monat', () => {
  // Eingabereihenfolge: Carla, Bernd, Anna gemischt.
  // Carla Di 03.03.2026 08:00–18:00 − 60 = 540 → 60 Über
  // Bernd Mi 01.04.2026 08:00–12:00 = 240
  // Anna  Mo 02.03.2026 08:00–16:00 = 480
  // Bernd Mo 02.03.2026 08:00–16:00 = 480 (gleiche Zeit wie Anna: anderer Mitarbeiter → keine Überschneidung)
  // Anna  Sa 07.03.2026 10:00–12:00 = 120 → WE 120
  // Erwartet: Anna/2026-03 (600, 0, 120, 2), Bernd/2026-03 (480), Bernd/2026-04 (240), Carla/2026-03 (540, 60)
  const r = auswerten(zeilen(KOPF,
    'Carla;03.03.2026;08:00;18:00;60',
    'Bernd;01.04.2026;08:00;12:00;0',
    'Anna;02.03.2026;08:00;16:00;0',
    'Bernd;02.03.2026;08:00;16:00;0',
    'Anna;07.03.2026;10:00;12:00;0'));
  assert.deepEqual(r.fehler, []);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 600, ueberminuten: 0, wochenendminuten: 120, tage: 2 },
    { mitarbeiter: 'Bernd', monat: '2026-03', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
    { mitarbeiter: 'Bernd', monat: '2026-04', arbeitsminuten: 240, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
    { mitarbeiter: 'Carla', monat: '2026-03', arbeitsminuten: 540, ueberminuten: 60, wochenendminuten: 0, tage: 1 },
  ]);
});

// ---------------------------------------------------------------- A7 Fehlergründe

test('a7_falsche_spaltenzahl_zu_wenig', () => {
  einzelfehler('Anna;03.03.2026;08:00;16:00');
});

test('a7_falsche_spaltenzahl_zu_viel', () => {
  einzelfehler('Anna;03.03.2026;08:00;16:00;30;x');
});

test('a7_falsche_spaltenzahl_eine_spalte', () => {
  einzelfehler('irgendwas');
});

test('a7_leerer_mitarbeiter', () => {
  einzelfehler(';03.03.2026;08:00;16:00;30');
});

test('a7_ungueltiges_datum_31_02', () => {
  einzelfehler('Anna;31.02.2026;08:00;16:00;30');
});

test('a7_ungueltiges_datum_iso_31_04', () => {
  einzelfehler('Anna;2026-04-31;08:00;16:00;30'); // April hat 30 Tage
});

test('a7_ungueltiges_datum_monat_13', () => {
  einzelfehler('Anna;03.13.2026;08:00;16:00;30');
});

test('a7_ungueltiges_datum_tag_null', () => {
  einzelfehler('Anna;00.03.2026;08:00;16:00;30');
});

test('a7_ungueltiges_datum_falsches_format', () => {
  einzelfehler('Anna;03/03/2026;08:00;16:00;30');
});

test('a7_ungueltiges_datum_leer', () => {
  einzelfehler('Anna;;08:00;16:00;30');
});

test('a7_ungueltige_uhrzeit_beginn_24_00', () => {
  // 24:00 nur beim Ende erlaubt
  einzelfehler('Anna;03.03.2026;24:00;06:00;0');
});

test('a7_ungueltige_uhrzeit_ende_24_01', () => {
  einzelfehler('Anna;03.03.2026;20:00;24:01;0');
});

test('a7_ungueltige_uhrzeit_25_00', () => {
  einzelfehler('Anna;03.03.2026;08:00;25:00;0');
});

test('a7_ungueltige_uhrzeit_minute_60', () => {
  einzelfehler('Anna;03.03.2026;8:60;16:00;0');
});

test('a7_ungueltige_uhrzeit_text', () => {
  einzelfehler('Anna;03.03.2026;acht;16:00;0');
});

test('a7_ungueltige_uhrzeit_ohne_minuten', () => {
  einzelfehler('Anna;03.03.2026;8;16:00;0');
});

test('a7_ungueltige_uhrzeit_leer', () => {
  einzelfehler('Anna;03.03.2026;08:00;;0');
});

test('a7_pause_fehlt', () => {
  einzelfehler('Anna;03.03.2026;08:00;16:00;');
});

test('a7_pause_keine_ganze_zahl_komma', () => {
  einzelfehler('Anna;03.03.2026;08:00;16:00;1,5');
});

test('a7_pause_keine_ganze_zahl_punkt', () => {
  einzelfehler('Anna;03.03.2026;08:00;16:00;30.5');
});

test('a7_pause_text', () => {
  einzelfehler('Anna;03.03.2026;08:00;16:00;dreissig');
});

test('a7_pause_negativ', () => {
  einzelfehler('Anna;03.03.2026;08:00;16:00;-10');
});

test('a7_beginn_gleich_ende', () => {
  einzelfehler('Anna;03.03.2026;08:00;08:00;0');
});

test('a7_beginn_gleich_ende_verschiedene_schreibweise', () => {
  // 8:00 und 08:00 sind dieselbe Uhrzeit → kein 24-h-Schicht, sondern Fehler
  einzelfehler('Anna;03.03.2026;8:00;08:00;0');
});

test('a7_pause_gleich_anwesenheit', () => {
  // 08:00–09:00 = 60 Anwesenheit, Pause 60 ≥ 60 → Fehler
  einzelfehler('Anna;03.03.2026;08:00;09:00;60');
});

test('a7_pause_groesser_anwesenheit', () => {
  einzelfehler('Anna;03.03.2026;08:00;09:00;90');
});

test('a7_pause_gleich_anwesenheit_nachtschicht', () => {
  // 23:00 → 01:00 = 120 Anwesenheit, Pause 120 → Fehler
  einzelfehler('Anna;03.03.2026;23:00;01:00;120');
});

test('a7_pause_knapp_unter_anwesenheit_gueltig', () => {
  // 08:00–09:00 = 60, Pause 59 → 1 min gültig (Grenze)
  const r = auswerten(zeilen(KOPF, 'Anna;03.03.2026;08:00;09:00;59'));
  assert.deepEqual(r.fehler, []);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 1);
});

test('a7_ueberschneidung_mit_frueherer_zeile', () => {
  // Zeile 2: Anna Mo 02.03. 08:00–12:00 (gültig, 240)
  // Zeile 3: Anna Mo 02.03. 11:00–13:00 → überschneidet 11:00–12:00 → Fehler
  // Zeile 4: Bernd gleiche Zeit → anderer Mitarbeiter, gültig 120
  // Zeile 5: Anna 12:00–14:00 → schließt an Zeile 2 an (12:00), Zeile 3 ist ungültig → gültig 120
  // Anna: 240 + 120 = 360; Bernd 120
  const z3 = 'Anna;02.03.2026;11:00;13:00;0';
  const r = auswerten(zeilen(KOPF,
    'Anna;02.03.2026;08:00;12:00;0',
    z3,
    'Bernd;02.03.2026;11:00;13:00;0',
    'Anna;02.03.2026;12:00;14:00;0'));
  pruefeFehler(r.fehler, [[3, z3]]);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 360, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
    { mitarbeiter: 'Bernd', monat: '2026-03', arbeitsminuten: 120, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a7_ueberschneidung_spaetere_zeile_ist_fehlerhaft_auch_wenn_zeitlich_frueher', () => {
  // Zeile 2: 10:00–14:00 (240), Zeile 3: 08:00–11:00 → überschneidet → Zeile 3 ist der Fehler
  const z3 = 'Anna;03.03.2026;08:00;11:00;0';
  const r = auswerten(zeilen(KOPF, 'Anna;03.03.2026;10:00;14:00;0', z3));
  pruefeFehler(r.fehler, [[3, z3]]);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 240);
});

test('a7_ueberschneidung_vollstaendig_enthalten', () => {
  // Zeile 2: 08:00–16:00 (480), Zeile 3: 10:00–11:00 liegt innen → Fehler
  const z3 = 'Anna;03.03.2026;10:00;11:00;0';
  const r = auswerten(zeilen(KOPF, 'Anna;03.03.2026;08:00;16:00;0', z3));
  pruefeFehler(r.fehler, [[3, z3]]);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 480);
});

test('a7_doppelte_zeile_wird_nur_einmal_gezaehlt', () => {
  // Gleiche Zeile zweimal → zweite überschneidet die erste → Fehler; nur 480 gezählt
  const z = 'Anna;02.03.2026;08:00;16:30;30';
  const r = auswerten(zeilen(KOPF, z, z));
  pruefeFehler(r.fehler, [[3, z]]);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a7_ueberschneidung_ueber_datumsformate_hinweg', () => {
  // Gleicher Tag in zwei Schreibweisen: 02.03.2026 08:00–12:00, 2026-03-02 10:00–11:00 → Fehler
  const z3 = 'Anna;2026-03-02;10:00;11:00;0';
  const r = auswerten(zeilen(KOPF, 'Anna;02.03.2026;08:00;12:00;0', z3));
  pruefeFehler(r.fehler, [[3, z3]]);
  assert.equal(r.ergebnisse[0].arbeitsminuten, 240);
});

test('a7_ueberschneidung_nachtschicht_mit_folgetag', () => {
  // Zeile 2: Mo 02.03. 22:00 → Di 06:00 (480, zählt zum 02.03.)
  // Zeile 3: Di 03.03. 05:00–13:00 → 05:00–06:00 überschneidet echte Zeit → Fehler
  // Zeile 4: Di 03.03. 06:00–10:00 → schließt genau an → gültig, 240 (Tag 03.03.)
  // Summe 480 + 240 = 720, Über 0 (je Tag ≤ 480), Tage 2
  const z3 = 'Anna;03.03.2026;05:00;13:00;0';
  const r = auswerten(zeilen(KOPF,
    'Anna;02.03.2026;22:00;06:00;0',
    z3,
    'Anna;03.03.2026;06:00;10:00;0'));
  pruefeFehler(r.fehler, [[3, z3]]);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 720, ueberminuten: 0, wochenendminuten: 0, tage: 2 },
  ]);
});

test('a7_ueberschneidung_nachtschicht_ueber_monatsgrenze', () => {
  // Zeile 2: Di 31.03. 22:00 → Mi 01.04. 06:00 (480, März)
  // Zeile 3: Mi 01.04. 05:30–07:00 → überschneidet 05:30–06:00 → Fehler; kein April-Eintrag
  const z3 = 'Anna;2026-04-01;05:30;07:00;0';
  const r = auswerten(zeilen(KOPF, 'Anna;31.03.2026;22:00;06:00;0', z3));
  pruefeFehler(r.fehler, [[3, z3]]);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 480, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a7_keine_ueberschneidung_mit_frueherer_ungueltiger_zeile', () => {
  // Zeile 2: 08:00–12:00 Pause 300 → ungültig (Pause ≥ 240)
  // Zeile 3: 09:00–11:00 → überschneidet nur die UNGÜLTIGE Zeile → gültig, 120
  const z2 = 'Anna;03.03.2026;08:00;12:00;300';
  const r = auswerten(zeilen(KOPF, z2, 'Anna;03.03.2026;09:00;11:00;0'));
  pruefeFehler(r.fehler, [[2, z2]]);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 120, ueberminuten: 0, wochenendminuten: 0, tage: 1 },
  ]);
});

test('a7_mehrere_fehler_sortiert_nach_zeile_und_nicht_mitgerechnet', () => {
  // Zeilen: 1 Kopf, 2 gültig (Mo 480), 3 Spaltenzahl, 4 leer, 5 31.02., 6 gültig (Di 08:00–10:00 = 120),
  //         7 Pause negativ, 8 Beginn=Ende
  // Fehler: 3, 5, 7, 8 in dieser Reihenfolge; Arbeit 480 + 120 = 600, Tage 2
  const z3 = 'Anna;02.03.2026;08:00';
  const z5 = 'Anna;31.02.2026;08:00;12:00;0';
  const z7 = 'Anna;04.03.2026;08:00;12:00;-1';
  const z8 = 'Anna;05.03.2026;12:00;12:00;0';
  const r = auswerten([KOPF, 'Anna;02.03.2026;08:00;16:30;30', z3, '', z5, 'Anna;03.03.2026;08:00;10:00;0', z7, z8].join('\n'));
  pruefeFehler(r.fehler, [[3, z3], [5, z5], [7, z7], [8, z8]]);
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 600, ueberminuten: 0, wochenendminuten: 0, tage: 2 },
  ]);
});

test('a7_nur_fehlerhafte_zeilen_keine_ergebnisse', () => {
  const z1 = 'Anna;30.02.2026;08:00;12:00;0';
  const r = auswerten(zeilen(z1));
  pruefeFehler(r.fehler, [[1, z1]]);
  assert.deepEqual(r.ergebnisse, []);
});

// ---------------------------------------------------------------- A8 Ganzzahlig, kein Fließkomma

test('a8_kein_fliesskomma_fehler_bei_summen', () => {
  // 0,7 h + 0,1 h als Gleitkomma = 0,7999…; ×60 abgerundet wäre 47 statt 48.
  // Mo 02.03.: 08:00–08:42 = 42 min; 09:00–09:06 = 6 min → 48 min, formatiert "0:48"
  const r = auswerten(zeilen(KOPF, 'Anna;02.03.2026;08:00;08:42;0', 'Anna;02.03.2026;09:00;09:06;0'));
  assert.deepEqual(r.fehler, []);
  const e = r.ergebnisse[0];
  assert.equal(e.arbeitsminuten, 48);
  assert.equal(formatStunden(e.arbeitsminuten), '0:48');
});

test('a8_alle_minutenwerte_ganze_zahlen', () => {
  // Viele krumme Werte: Mo 07:07–15:59 − 13 = 532−13 = 519 → 39 Über
  //                     Sa 07.03. 06:01–14:02 − 7 = 481−7 = 474 → 0 Über, WE 474
  //                     So 08.03. 23:17 → 00:43 = 43 + 43 = 86 − 1 = 85 → WE 85
  // Summe 519+474+85 = 1078; Über 39; WE 559; Tage 3
  const r = auswerten(zeilen(KOPF,
    'Anna;02.03.2026;07:07;15:59;13',
    'Anna;07.03.2026;06:01;14:02;7',
    'Anna;08.03.2026;23:17;00:43;1'));
  assert.deepEqual(r.fehler, []);
  const e = r.ergebnisse[0];
  for (const k of ['arbeitsminuten', 'ueberminuten', 'wochenendminuten', 'tage']) {
    assert.ok(Number.isInteger(e[k]), `${k} ist keine ganze Zahl: ${e[k]}`);
  }
  assert.deepEqual(kern(r.ergebnisse), [
    { mitarbeiter: 'Anna', monat: '2026-03', arbeitsminuten: 1078, ueberminuten: 39, wochenendminuten: 559, tage: 3 },
  ]);
  assert.equal(formatStunden(1078), '17:58'); // 17·60 = 1020, Rest 58
});

// ---------------------------------------------------------------- A10 Kommandozeile

const PROJEKT = fileURLToPath(new URL('../../', import.meta.url));

function cli(args) {
  return spawnSync(process.execPath, ['stundenzettel.mjs', ...args], {
    cwd: PROJEKT,
    encoding: 'utf8',
    timeout: 20000,
  });
}

function mitTempDatei(inhalt, fn) {
  const ordner = mkdtempSync(join(tmpdir(), 'stz-abnahme-'));
  const datei = join(ordner, 'eingabe.csv');
  writeFileSync(datei, inhalt, 'utf8');
  try {
    return fn(datei);
  } finally {
    rmSync(ordner, { recursive: true, force: true });
  }
}

// Mo 02.03.2026 08:00–17:00 − 30 = 510 min = "8:30" = 8,50 h; dazu eine fehlerhafte Zeile (31.02.)
const CLI_CSV = zeilen(KOPF, 'Anna;02.03.2026;08:00;17:00;30', 'Anna;31.02.2026;08:00;12:00;0');

test('a10_cli_text_exit_0_trotz_fehlerhafter_zeilen', () => {
  mitTempDatei(CLI_CSV, (datei) => {
    const p = cli([datei]);
    assert.equal(p.status, 0, `stderr: ${p.stderr}`);
    assert.match(p.stdout, /Anna/);
    assert.match(p.stdout, /8:30/); // 510 min als H:MM
  });
});

test('a10_a8_cli_text_zeigt_dezimalstunden_mit_komma', () => {
  // 510 / 60 = 8,5 → "8,50"; Überstunden 510 − 480 = 30 = 0,50 → "0:30"
  mitTempDatei(CLI_CSV, (datei) => {
    const p = cli([datei]);
    assert.equal(p.status, 0, `stderr: ${p.stderr}`);
    assert.match(p.stdout, /8,50/);
  });
});

test('a10_cli_text_listet_fehlerhafte_zeile', () => {
  // Zeile 3 enthält 31.02.2026 – soll in der Text-Ausgabe (stdout oder stderr) auftauchen
  mitTempDatei(CLI_CSV, (datei) => {
    const p = cli([datei]);
    assert.equal(p.status, 0);
    assert.match(p.stdout + p.stderr, /31\.02\.2026/);
  });
});

test('a10_cli_exit_2_bei_fehlender_datei', () => {
  const ordner = mkdtempSync(join(tmpdir(), 'stz-abnahme-'));
  try {
    const p = cli([join(ordner, 'gibt-es-nicht.csv')]);
    assert.equal(p.status, 2);
  } finally {
    rmSync(ordner, { recursive: true, force: true });
  }
});

test('a10_cli_csv_ausgabe_mit_semikolon', () => {
  mitTempDatei(CLI_CSV, (datei) => {
    const p = cli(['--csv', datei]);
    assert.equal(p.status, 0, `stderr: ${p.stderr}`);
    const zeilenMitAnna = p.stdout.split(/\r?\n/).filter((z) => z.includes('Anna'));
    assert.ok(zeilenMitAnna.length >= 1, `keine Zeile mit Anna in: ${p.stdout}`);
    // Ergebniszeile für Anna ist mit ; getrennt und nennt den Monat 2026-03 oder 03.2026
    const z = zeilenMitAnna.find((x) => x.includes(';') && /2026-03|03\.2026|03\/2026/.test(x));
    assert.ok(z, `keine ;-getrennte Monatszeile für Anna in: ${p.stdout}`);
    assert.ok(z.split(';').length >= 5, `zu wenige Spalten: ${z}`);
  });
});
