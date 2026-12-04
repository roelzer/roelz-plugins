/*
 * Kernlogik der Stundenzettel-Auswertung.
 * Läuft unverändert im Browser (globales Objekt `Stundenzettel`) und in Node (module.exports).
 * Alle Zeiten werden intern als ganze Minuten gerechnet.
 */
(function (root) {
  'use strict';

  var TAGES_SOLL_MIN = 8 * 60;
  var MAX_ZEILEN = 200000;
  var MAX_FELD_LAENGE = 200;

  /** Bytes -> Text. UTF-8 (mit/ohne BOM), sonst Fallback Windows-1252 (Excel-Export). */
  function dekodiere(bytes) {
    var u8 = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
    if (u8.length >= 2 && ((u8[0] === 0xFF && u8[1] === 0xFE) || (u8[0] === 0xFE && u8[1] === 0xFF))) {
      var le = u8[0] === 0xFF;
      return { text: new TextDecoder(le ? 'utf-16le' : 'utf-16be').decode(u8.subarray(2)), kodierung: le ? 'UTF-16LE' : 'UTF-16BE' };
    }
    try {
      var t = new TextDecoder('utf-8', { fatal: true }).decode(u8);
      return { text: t.replace(/^﻿/, ''), kodierung: 'UTF-8' };
    } catch (e) {
      return { text: new TextDecoder('windows-1252').decode(u8), kodierung: 'Windows-1252' };
    }
  }

  /** Zerlegt Text in Zeilen mit Feldern; Trennzeichen ';', Anführungszeichen "..." mit "" als Escape. */
  function zerlegeCsv(text) {
    var zeilen = [];
    var felder = [];
    var feld = '';
    var inQuote = false;
    var zeileNr = 1;
    var startNr = 1;
    var roh = '';
    var kaputt = null;
    for (var i = 0; i < text.length; i++) {
      var c = text[i];
      if (inQuote) {
        if (c === '"') {
          if (text[i + 1] === '"') { feld += '"'; roh += '""'; i++; continue; }
          inQuote = false; roh += c; continue;
        }
        if (c === '\n') zeileNr++;
        feld += c; roh += c; continue;
      }
      if (c === '"') {
        if (feld.trim() === '') { feld = ''; inQuote = true; }
        else if (!kaputt) kaputt = 'Anführungszeichen mitten im Feld';
        roh += c; continue;
      }
      if (c === ';') { felder.push(feld); feld = ''; roh += c; continue; }
      if (c === '\r' && text[i + 1] === '\n') continue;
      if (c === '\n' || c === '\r') {
        felder.push(feld);
        zeilen.push({ nr: startNr, felder: felder, roh: roh, kaputt: kaputt });
        felder = []; feld = ''; roh = ''; kaputt = null;
        zeileNr++; startNr = zeileNr;
        continue;
      }
      feld += c; roh += c;
    }
    if (inQuote) kaputt = 'Anführungszeichen nicht geschlossen';
    if (feld !== '' || felder.length > 0 || kaputt) {
      felder.push(feld);
      zeilen.push({ nr: startNr, felder: felder, roh: roh, kaputt: kaputt });
    }
    return zeilen;
  }

  function parseDatum(s) {
    var m = /^(\d{1,2})\.(\d{1,2})\.(\d{4})$/.exec(s) || null;
    var j, mo, t;
    if (m) { t = +m[1]; mo = +m[2]; j = +m[3]; }
    else {
      m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
      if (!m) return null;
      j = +m[1]; mo = +m[2]; t = +m[3];
    }
    if (j < 1900 || j > 2999 || mo < 1 || mo > 12 || t < 1) return null;
    var d = new Date(Date.UTC(j, mo - 1, t));
    if (d.getUTCMonth() !== mo - 1 || d.getUTCDate() !== t) return null;
    return { jahr: j, monat: mo, tag: t, wochentag: d.getUTCDay(), schluessel: j * 10000 + mo * 100 + t };
  }

  function parseZeit(s, erlaube24) {
    var m = /^(\d{1,2}):(\d{2})$/.exec(s);
    if (!m) return null;
    var h = +m[1], mi = +m[2];
    if (mi > 59) return null;
    if (h === 24 && mi === 0 && erlaube24) return 1440;
    if (h > 23) return null;
    return h * 60 + mi;
  }

  function istKopfzeile(felder) {
    return felder.length > 0 && felder[0].trim().replace(/^﻿/, '').toLowerCase() === 'mitarbeiter';
  }

  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  /**
   * Wertet den CSV-Text aus.
   * Regeln (siehe README): Zuordnung jeder Schicht vollständig zum Beginndatum;
   * Ende <= Beginn bedeutet Schicht über Mitternacht; Überstunden je Mitarbeiter und Kalendertag über 8 h.
   */
  function auswerten(text) {
    var zeilen = zerlegeCsv(String(text));
    var fehler = [];
    var gueltig = [];
    var gekappt = false;

    if (zeilen.length > MAX_ZEILEN) { zeilen = zeilen.slice(0, MAX_ZEILEN); gekappt = true; }

    zeilen.forEach(function (z, idx) {
      var f = z.felder.map(function (x) { return x.trim(); });
      if (f.every(function (x) { return x === ''; })) return; // Leerzeile
      if (idx === 0 && istKopfzeile(f)) return;
      var name = f[0] || '';
      var monatSchl = null;
      function fehl(grund) {
        fehler.push({ zeile: z.nr, mitarbeiter: name, monat: monatSchl, grund: grund, roh: z.roh.slice(0, 300) });
      }
      if (z.kaputt) return fehl(z.kaputt);
      if (f.length !== 5) return fehl('Erwartet 5 Spalten, gefunden ' + f.length);
      if (name === '') return fehl('Mitarbeiter fehlt');
      if (name.length > MAX_FELD_LAENGE) { name = name.slice(0, MAX_FELD_LAENGE); return fehl('Mitarbeitername zu lang'); }
      var d = parseDatum(f[1]);
      if (!d) return fehl('Ungültiges Datum: "' + f[1].slice(0, 40) + '"');
      monatSchl = d.jahr + '-' + pad2(d.monat);
      var b = parseZeit(f[2], false);
      if (b === null) return fehl('Ungültiger Beginn: "' + f[2].slice(0, 40) + '"');
      var e = parseZeit(f[3], true);
      if (e === null) return fehl('Ungültiges Ende: "' + f[3].slice(0, 40) + '"');
      var pause = 0;
      if (f[4] !== '') {
        if (!/^\d{1,4}$/.test(f[4])) return fehl('Ungültige Pause: "' + f[4].slice(0, 40) + '"');
        pause = +f[4];
      }
      if (e === b) return fehl('Beginn gleich Ende');
      var ende = e < b ? e + 1440 : e; // über Mitternacht
      var dauer = ende - b;
      if (pause >= dauer) return fehl('Pause (' + pause + ' min) nicht kleiner als Anwesenheit (' + dauer + ' min)');
      gueltig.push({ zeile: z.nr, mitarbeiter: name, datum: d, monat: monatSchl,
        start: tagIndex(d) * 1440 + b, ende: tagIndex(d) * 1440 + ende, netto: dauer - pause, roh: z.roh });
    });

    // Überlappungen je Mitarbeiter erkennen (doppelte Einträge)
    var proMa = {};
    gueltig.forEach(function (g) { (proMa[g.mitarbeiter] = proMa[g.mitarbeiter] || []).push(g); });
    var akzeptiert = [];
    Object.keys(proMa).forEach(function (ma) {
      var liste = proMa[ma].slice().sort(function (a, b) { return a.start - b.start || a.zeile - b.zeile; });
      var letztesEnde = -Infinity, letzteZeile = 0;
      liste.forEach(function (g) {
        if (g.start < letztesEnde) {
          fehler.push({ zeile: g.zeile, mitarbeiter: ma, monat: g.monat,
            grund: 'Überschneidet sich mit Zeile ' + letzteZeile, roh: g.roh.slice(0, 300) });
          return;
        }
        letztesEnde = g.ende; letzteZeile = g.zeile;
        akzeptiert.push(g);
      });
    });

    // Aggregation
    var gruppen = {};
    function gruppe(ma, monat) {
      var k = ma + '\u0000' + monat;
      if (!gruppen[k]) gruppen[k] = { mitarbeiter: ma, monat: monat, arbeitMin: 0, ueberMin: 0, wochenendeMin: 0, tage: {}, fehler: 0, eintraege: 0 };
      return gruppen[k];
    }
    akzeptiert.forEach(function (g) {
      var gr = gruppe(g.mitarbeiter, g.monat);
      gr.arbeitMin += g.netto;
      gr.eintraege++;
      gr.tage[g.datum.schluessel] = (gr.tage[g.datum.schluessel] || 0) + g.netto;
      if (g.datum.wochentag === 0 || g.datum.wochentag === 6) gr.wochenendeMin += g.netto;
    });
    var ohneZuordnung = 0;
    fehler.forEach(function (f) {
      if (f.mitarbeiter && f.monat) gruppe(f.mitarbeiter, f.monat).fehler++;
      else ohneZuordnung++;
    });
    var ergebnis = Object.keys(gruppen).map(function (k) {
      var gr = gruppen[k];
      Object.keys(gr.tage).forEach(function (t) { gr.ueberMin += Math.max(0, gr.tage[t] - TAGES_SOLL_MIN); });
      delete gr.tage;
      return gr;
    }).sort(function (a, b) {
      return a.mitarbeiter < b.mitarbeiter ? -1 : a.mitarbeiter > b.mitarbeiter ? 1 : (a.monat < b.monat ? -1 : a.monat > b.monat ? 1 : 0);
    });
    fehler.sort(function (a, b) { return a.zeile - b.zeile; });
    return { ergebnis: ergebnis, fehler: fehler, fehlerOhneZuordnung: ohneZuordnung, gekappt: gekappt };
  }

  // Fortlaufender Tagesindex (UTC), damit Überlappungen auch über Mitternacht erkannt werden.
  function tagIndex(d) { return Math.round(Date.UTC(d.jahr, d.monat - 1, d.tag) / 86400000); }

  function stunden(min) {
    return (min / 60).toFixed(2).replace('.', ',');
  }

  /** Schützt Zellen vor Formel-Ausführung in Excel/LibreOffice (CSV-Injection). */
  function csvZelle(wert) {
    var s = String(wert);
    if (/^[=+\-@\t\r|%]/.test(s)) s = "'" + s;
    if (/[;"\r\n]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function alsCsv(auswertung) {
    var zeilen = [['Mitarbeiter', 'Monat', 'Arbeitsstunden', 'Ueberstunden', 'Wochenendstunden', 'Fehlerhafte_Zeilen']];
    auswertung.ergebnis.forEach(function (g) {
      zeilen.push([g.mitarbeiter, g.monat, stunden(g.arbeitMin), stunden(g.ueberMin), stunden(g.wochenendeMin), g.fehler]);
    });
    return zeilen.map(function (z) { return z.map(csvZelle).join(';'); }).join('\r\n') + '\r\n';
  }

  var api = { dekodiere: dekodiere, zerlegeCsv: zerlegeCsv, auswerten: auswerten, stunden: stunden,
    csvZelle: csvZelle, alsCsv: alsCsv, parseDatum: parseDatum, parseZeit: parseZeit };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Stundenzettel = api;
})(typeof self !== 'undefined' ? self : this);
