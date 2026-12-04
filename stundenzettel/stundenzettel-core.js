/*
 * Stundenzettel-Auswertung – gemeinsame Logik für Browser und Node.
 *
 * Eingabe: CSV mit Semikolon, Spalten Mitarbeiter;Datum;Beginn;Ende;Pause_min
 * Ausgabe: je Mitarbeiter und Monat Arbeitsstunden, Überstunden (> 8 h/Tag),
 *          Wochenendstunden und fehlerhafte Zeilen.
 *
 * Regeln (siehe README.md):
 *  - Kopfzeile ist optional (wird an "Mitarbeiter" in Spalte 1 erkannt).
 *  - Datum: JJJJ-MM-TT oder TT.MM.JJJJ. Zeit: H:MM oder HH:MM (24:00 als Ende erlaubt).
 *  - Ende vor Beginn = Nachtschicht über Mitternacht. Schichten > 16 h gelten
 *    als fehlerhaft (meist vertauschte Zeiten).
 *  - Pause in ganzen Minuten, leer = 0.
 *  - Überstunden je Mitarbeiter und Kalendertag: Summe netto über 8 h.
 *    Nachtschichten zählen zum Tag ihres Beginns.
 *  - Wochenendstunden: Netto-Anteil, der auf Sa/So fällt (Pause anteilig abgezogen).
 *  - Fehlerhafte Zeilen fließen nicht in die Summen ein, werden aber gezählt
 *    und mit Grund aufgelistet.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.Stundenzettel = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const TAGESSOLL_MIN = 8 * 60;
  const MAX_SCHICHT_MIN = 16 * 60;

  function parseDatum(s) {
    let y, m, d, r;
    if ((r = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(s))) [y, m, d] = [+r[1], +r[2], +r[3]];
    else if ((r = /^(\d{1,2})\.(\d{1,2})\.(\d{4})$/.exec(s))) [d, m, y] = [+r[1], +r[2], +r[3]];
    else return null;
    const dt = new Date(Date.UTC(y, m - 1, d));
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== m - 1 || dt.getUTCDate() !== d) return null;
    return dt;
  }

  function parseZeit(s, istEnde) {
    const r = /^(\d{1,2}):(\d{2})$/.exec(s);
    if (!r) return null;
    const h = +r[1], min = +r[2];
    if (min > 59) return null;
    if (h === 24 && min === 0 && istEnde) return 24 * 60;
    if (h > 23) return null;
    return h * 60 + min;
  }

  function isoTag(dt) { return dt.toISOString().slice(0, 10); }
  function istWochenende(dt) { const w = dt.getUTCDay(); return w === 0 || w === 6; }

  function splitZeile(line) {
    // Einfache Felder, optional in "..." eingeschlossen.
    return line.split(';').map(f => f.trim().replace(/^"(.*)"$/, '$1').trim());
  }

  /**
   * Wertet den CSV-Text aus.
   * @returns {{ergebnisse: Array, fehler: Array, zeilenGesamt: number, zeilenOk: number}}
   */
  function auswerten(text) {
    const zeilen = String(text).replace(/^﻿/, '').split(/\r\n|\n|\r/);
    const gueltig = [];   // {nr, ma, datum, monat, start, ende (abs. Minuten), netto, wochenende}
    const fehler = [];    // {nr, ma, monat, zeile, grund}
    let zeilenGesamt = 0;

    zeilen.forEach((roh, idx) => {
      const nr = idx + 1;
      if (roh.trim() === '') return;
      const f = splitZeile(roh);
      if (idx === 0 && /^mitarbeiter$/i.test(f[0])) return; // Kopfzeile
      zeilenGesamt++;

      const ma = f[0] || '';
      const datum = f.length > 1 ? parseDatum(f[1]) : null;
      const monat = datum ? isoTag(datum).slice(0, 7) : null;
      const err = grund => fehler.push({ nr, ma, monat, zeile: roh, grund });

      if (f.length !== 5) return err(`${f.length} statt 5 Spalten`);
      if (!ma) return err('Mitarbeiter fehlt');
      if (!datum) return err(`ungültiges Datum "${f[1]}"`);
      const b = parseZeit(f[2], false);
      if (b === null) return err(`ungültiger Beginn "${f[2]}"`);
      let e = parseZeit(f[3], true);
      if (e === null) return err(`ungültiges Ende "${f[3]}"`);
      if (e === b) return err('Beginn und Ende gleich');
      if (e < b) e += 24 * 60; // Nachtschicht
      const pauseRoh = f[4];
      if (pauseRoh !== '' && !/^\d+$/.test(pauseRoh)) return err(`ungültige Pause "${pauseRoh}"`);
      const pause = pauseRoh === '' ? 0 : +pauseRoh;
      const brutto = e - b;
      if (brutto > MAX_SCHICHT_MIN) return err(`Schicht ${zahlDE(brutto / 60)} h lang (max. 16 h) – Beginn/Ende vertauscht?`);
      if (pause >= brutto) return err(`Pause (${pause} min) nicht kürzer als Anwesenheit (${brutto} min)`);
      const netto = brutto - pause;

      // Wochenendanteil: Brutto-Minuten je Kalendertag, Pause anteilig.
      const tag1Ende = Math.min(e, 24 * 60);
      const anteil1 = tag1Ende - b, anteil2 = e - tag1Ende;
      const folgetag = new Date(datum.getTime() + 86400000);
      const weBrutto = (istWochenende(datum) ? anteil1 : 0) + (istWochenende(folgetag) ? anteil2 : 0);
      const wochenende = netto * weBrutto / brutto;

      gueltig.push({ nr, ma, tag: isoTag(datum), monat, start: datum.getTime() / 60000 + b,
        ende: datum.getTime() / 60000 + e, netto, wochenende, zeile: roh });
    });

    // Überschneidungen je Mitarbeiter: spätere Zeile (nach Beginn) wird als fehlerhaft markiert.
    const proMa = new Map();
    gueltig.forEach(z => { if (!proMa.has(z.ma)) proMa.set(z.ma, []); proMa.get(z.ma).push(z); });
    const ok = [];
    for (const liste of proMa.values()) {
      liste.sort((a, b) => a.start - b.start || a.nr - b.nr);
      let letzte = null;
      for (const z of liste) {
        if (letzte && z.start < letzte.ende) {
          fehler.push({ nr: z.nr, ma: z.ma, monat: z.monat, zeile: z.zeile,
            grund: `überschneidet sich mit Zeile ${letzte.nr}` });
        } else { ok.push(z); letzte = z; }
      }
    }

    // Aggregation
    const key = (ma, monat) => ma + '\u0000' + monat;
    const agg = new Map();
    const get = (ma, monat) => {
      const k = key(ma, monat);
      if (!agg.has(k)) agg.set(k, { mitarbeiter: ma, monat, arbeitsMin: 0, ueberMin: 0, wochenendMin: 0, fehlerhaft: 0, tage: new Map() });
      return agg.get(k);
    };
    for (const z of ok) {
      const a = get(z.ma, z.monat);
      a.arbeitsMin += z.netto;
      a.wochenendMin += z.wochenende;
      a.tage.set(z.tag, (a.tage.get(z.tag) || 0) + z.netto);
    }
    const ohneZuordnung = [];
    for (const fz of fehler) {
      if (fz.ma && fz.monat) get(fz.ma, fz.monat).fehlerhaft++;
      else ohneZuordnung.push(fz);
    }
    const ergebnisse = [...agg.values()].map(a => {
      for (const m of a.tage.values()) a.ueberMin += Math.max(0, m - TAGESSOLL_MIN);
      return {
        mitarbeiter: a.mitarbeiter, monat: a.monat,
        arbeitstage: a.tage.size,
        arbeitsstunden: runde(a.arbeitsMin / 60),
        ueberstunden: runde(a.ueberMin / 60),
        wochenendstunden: runde(a.wochenendMin / 60),
        fehlerhafteZeilen: a.fehlerhaft,
      };
    }).sort((x, y) => x.mitarbeiter.localeCompare(y.mitarbeiter, 'de') || x.monat.localeCompare(y.monat));

    fehler.sort((a, b) => a.nr - b.nr);
    return { ergebnisse, fehler, ohneZuordnung, zeilenGesamt, zeilenOk: ok.length };
  }

  function runde(x) { return Math.round(x * 100) / 100; }

  function zahlDE(x) { return x.toFixed(2).replace('.', ','); }

  function ergebnisAlsCsv(res) {
    const kopf = 'Mitarbeiter;Monat;Arbeitstage;Arbeitsstunden;Ueberstunden;Wochenendstunden;Fehlerhafte_Zeilen';
    const rows = res.ergebnisse.map(r => [r.mitarbeiter, r.monat, r.arbeitstage, zahlDE(r.arbeitsstunden),
      zahlDE(r.ueberstunden), zahlDE(r.wochenendstunden), r.fehlerhafteZeilen].join(';'));
    return [kopf, ...rows].join('\n') + '\n';
  }

  function fehlerAlsCsv(res) {
    const esc = s => /[;"\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    const rows = res.fehler.map(f => [f.nr, esc(f.ma), f.monat || '', esc(f.grund), esc(f.zeile)].join(';'));
    return ['Zeile;Mitarbeiter;Monat;Grund;Inhalt', ...rows].join('\n') + '\n';
  }

  return { auswerten, ergebnisAlsCsv, fehlerAlsCsv, zahlDE, parseDatum, parseZeit };
});
