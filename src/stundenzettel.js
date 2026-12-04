// Kernlogik der Stundenzettel-Auswertung (ES-Modul ohne Abhängigkeiten).
// Läuft im Browser (stundenzettel.html) und in Node (stundenzettel.mjs).
// Gerechnet wird minutengenau mit ganzen Zahlen.

export const TAGES_SOLL_MINUTEN = 8 * 60;
const SPALTEN = ['mitarbeiter', 'datum', 'beginn', 'ende', 'pause_min'];

/** Zerlegt eine CSV-Zeile mit Trennzeichen ';', versteht "..." und "" als Anführungszeichen. */
export function zerlegeZeile(zeile) {
  const felder = [];
  let feld = '';
  let inAnf = false;
  for (let i = 0; i < zeile.length; i++) {
    const c = zeile[i];
    if (inAnf) {
      if (c === '"') {
        if (zeile[i + 1] === '"') { feld += '"'; i++; } else { inAnf = false; }
      } else {
        feld += c;
      }
    } else if (c === '"') {
      inAnf = true;
    } else if (c === ';') {
      felder.push(feld); feld = '';
    } else {
      feld += c;
    }
  }
  felder.push(feld);
  return felder.map((f) => f.trim());
}

/** Datum TT.MM.JJJJ oder JJJJ-MM-TT → {j, m, t, tagNr, wochentag} oder null. */
export function leseDatum(text) {
  let j, m, t;
  let r = /^(\d{1,2})\.(\d{1,2})\.(\d{4})$/.exec(text);
  if (r) { t = +r[1]; m = +r[2]; j = +r[3]; } else {
    r = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text);
    if (!r) return null;
    j = +r[1]; m = +r[2]; t = +r[3];
  }
  const ms = Date.UTC(j, m - 1, t);
  const d = new Date(ms);
  if (d.getUTCFullYear() !== j || d.getUTCMonth() !== m - 1 || d.getUTCDate() !== t) return null;
  return { j, m, t, tagNr: Math.round(ms / 86400000), wochentag: d.getUTCDay() };
}

/** Uhrzeit H:MM / HH:MM → Minuten seit 0:00 oder null. 24:00 nur, wenn erlaubt24. */
export function leseZeit(text, erlaubt24 = false) {
  const r = /^(\d{1,2}):(\d{2})$/.exec(text);
  if (!r) return null;
  const h = +r[1];
  const min = +r[2];
  if (min > 59) return null;
  if (h === 24 && min === 0 && erlaubt24) return 1440;
  if (h > 23) return null;
  return h * 60 + min;
}

/** Minuten → "H:MM" (negativ mit Minus). */
export function formatStunden(minuten) {
  const v = minuten < 0 ? '-' : '';
  const a = Math.abs(minuten);
  return `${v}${Math.floor(a / 60)}:${String(a % 60).padStart(2, '0')}`;
}

/** Minuten → Dezimalstunden mit zwei Nachkommastellen und deutschem Komma. */
export function formatDezimal(minuten) {
  return (Math.round((minuten / 60) * 100) / 100).toFixed(2).replace('.', ',');
}

function istKopfzeile(felder) {
  return felder.length === SPALTEN.length &&
    felder.every((f, i) => f.toLowerCase() === SPALTEN[i]);
}

/** Prüft eine zerlegte Zeile. Liefert {fehler} oder {eintrag}. */
function pruefeZeile(felder) {
  if (felder.length !== 5) {
    return { fehler: `Falsche Spaltenzahl: ${felder.length} statt 5 (Trennzeichen ist ";")` };
  }
  const [mitarbeiter, datumT, beginnT, endeT, pauseT] = felder;
  if (!mitarbeiter) return { fehler: 'Mitarbeiter fehlt' };
  const datum = leseDatum(datumT);
  if (!datum) return { fehler: `Ungültiges Datum "${datumT}" (erwartet TT.MM.JJJJ oder JJJJ-MM-TT)` };
  const beginn = leseZeit(beginnT, false);
  if (beginn === null) return { fehler: `Ungültige Beginn-Zeit "${beginnT}" (erwartet HH:MM)` };
  const ende = leseZeit(endeT, true);
  if (ende === null) return { fehler: `Ungültige Ende-Zeit "${endeT}" (erwartet HH:MM)` };
  if (pauseT === '') return { fehler: 'Pause fehlt (0 eintragen, wenn keine Pause)' };
  if (!/^\d+$/.test(pauseT)) return { fehler: `Pause "${pauseT}" ist keine ganze Zahl Minuten ≥ 0` };
  const pause = Number(pauseT);
  if (beginn === ende) return { fehler: 'Beginn und Ende sind gleich' };
  const anwesend = ende > beginn ? ende - beginn : ende + 1440 - beginn; // über Mitternacht
  if (pause >= anwesend) {
    return { fehler: `Pause (${pause} min) ist nicht kürzer als die Anwesenheit (${formatStunden(anwesend)})` };
  }
  const start = datum.tagNr * 1440 + beginn;
  return {
    eintrag: {
      mitarbeiter,
      datum,
      monat: `${datum.j}-${String(datum.m).padStart(2, '0')}`,
      tagSchluessel: datum.tagNr,
      von: start,
      bis: start + anwesend,
      minuten: anwesend - pause,
    },
  };
}

/**
 * Wertet den CSV-Text aus.
 * @returns {{ergebnisse: Array<{mitarbeiter:string, monat:string, arbeitsminuten:number,
 *   ueberminuten:number, wochenendminuten:number, tage:number}>,
 *   fehler: Array<{zeile:number, inhalt:string, grund:string}>}}
 */
export function auswerten(csvText) {
  const text = String(csvText ?? '').replace(/^﻿/, '');
  const zeilen = text.split(/\r\n|\r|\n/);
  const fehler = [];
  const gueltig = [];
  const intervalle = new Map(); // Mitarbeiter → [{von, bis, zeile}]

  zeilen.forEach((roh, i) => {
    const nr = i + 1;
    if (roh.trim() === '') return;
    const felder = zerlegeZeile(roh);
    if (gueltig.length === 0 && fehler.length === 0 && istKopfzeile(felder)) return;
    const { fehler: grund, eintrag } = pruefeZeile(felder);
    if (grund) { fehler.push({ zeile: nr, inhalt: roh, grund }); return; }
    const liste = intervalle.get(eintrag.mitarbeiter) ?? [];
    const konflikt = liste.find((x) => eintrag.von < x.bis && x.von < eintrag.bis);
    if (konflikt) {
      fehler.push({ zeile: nr, inhalt: roh, grund: `Überschneidet sich mit Zeile ${konflikt.zeile} (gleicher Mitarbeiter)` });
      return;
    }
    liste.push({ von: eintrag.von, bis: eintrag.bis, zeile: nr });
    intervalle.set(eintrag.mitarbeiter, liste);
    gueltig.push(eintrag);
  });

  // Tagessummen je Mitarbeiter und Kalendertag (Datum der Zeile).
  const tage = new Map();
  for (const e of gueltig) {
    const k = `${e.mitarbeiter}\u0000${e.tagSchluessel}`;
    const t = tage.get(k) ?? { mitarbeiter: e.mitarbeiter, monat: e.monat, minuten: 0, wochenende: 0 };
    t.minuten += e.minuten;
    if (e.datum.wochentag === 0 || e.datum.wochentag === 6) t.wochenende += e.minuten;
    tage.set(k, t);
  }

  const monate = new Map();
  for (const t of tage.values()) {
    const k = `${t.mitarbeiter}\u0000${t.monat}`;
    const m = monate.get(k) ??
      { mitarbeiter: t.mitarbeiter, monat: t.monat, arbeitsminuten: 0, ueberminuten: 0, wochenendminuten: 0, tage: 0 };
    m.arbeitsminuten += t.minuten;
    m.ueberminuten += Math.max(0, t.minuten - TAGES_SOLL_MINUTEN);
    m.wochenendminuten += t.wochenende;
    m.tage += 1;
    monate.set(k, m);
  }

  const ergebnisse = [...monate.values()].sort((a, b) =>
    a.mitarbeiter.localeCompare(b.mitarbeiter, 'de') || a.monat.localeCompare(b.monat));
  return { ergebnisse, fehler };
}

/** CSV-Export der Auswertung (Trennzeichen ';', deutsches Dezimalkomma). */
export function alsCsv({ ergebnisse }) {
  // Formelschutz: Excel würde =, +, -, @, Tab, CR am Anfang als Formel ausführen.
  const q = (roh) => {
    const s = /^[=+\-@\t\r]/.test(roh) ? `'${roh}` : roh;
    return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const kopf = 'Mitarbeiter;Monat;Arbeitstage;Arbeitsstunden;Arbeitsstunden_dez;Ueberstunden;Ueberstunden_dez;Wochenendstunden;Wochenendstunden_dez';
  const zeilen = ergebnisse.map((r) => [
    q(r.mitarbeiter), r.monat, r.tage,
    formatStunden(r.arbeitsminuten), formatDezimal(r.arbeitsminuten),
    formatStunden(r.ueberminuten), formatDezimal(r.ueberminuten),
    formatStunden(r.wochenendminuten), formatDezimal(r.wochenendminuten),
  ].join(';'));
  return [kopf, ...zeilen].join('\n') + '\n';
}
