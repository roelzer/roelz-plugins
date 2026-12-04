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
  var MAX_SPALTEN = 50;
  var MAX_ROH = 1000; // längere Felder/Zeilen werden gekürzt gespeichert (Speicherschutz)

  /** Bytes -> Text. UTF-8 (mit/ohne BOM), sonst Fallback Windows-1252 (Excel-Export). */
  function dekodiere(bytes) {
    var u8 = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
    if (u8.length >= 2 && ((u8[0] === 0xFF && u8[1] === 0xFE) || (u8[0] === 0xFE && u8[1] === 0xFF))) {
      var le = u8[0] === 0xFF;
      return { text: new TextDecoder(le ? 'utf-16le' : 'utf-16be').decode(u8.subarray(2)), kodierung: le ? 'UTF-16LE' : 'UTF-16BE' };
    }
    if (u8.length >= 3 && u8[0] === 0xEF && u8[1] === 0xBB && u8[2] === 0xBF) {
      // BOM erklärt die Datei zu UTF-8; einzelne kaputte Bytes werden zu U+FFFD.
      return { text: new TextDecoder('utf-8').decode(u8.subarray(3)), kodierung: 'UTF-8' };
    }
    try {
      var t = new TextDecoder('utf-8', { fatal: true }).decode(u8);
      return { text: t.replace(/^\uFEFF/, ''), kodierung: 'UTF-8' };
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
    var nachQuote = false; // Feld wurde mit " geschlossen, es darf nur ; oder Zeilenende folgen
    var zeileNr = 1;
    var roh = '';
    var kaputt = null;
    function zeileFertig() {
      felder.push(feld);
      var leer = !kaputt && felder.length === 1 && feld.trim() === '';
      if (!leer) zeilen.push({ nr: zeileNr, felder: felder, roh: roh, kaputt: kaputt });
      felder = []; feld = ''; roh = ''; kaputt = null; inQuote = false; nachQuote = false;
      zeileNr++;
    }
    for (var i = 0; i < text.length; i++) {
      if (zeilen.length > MAX_ZEILEN) break; // Rest wird nicht mehr zerlegt (Speicherschutz)
      var c = text[i];
      var umbruch = c === '\n' || c === '\r';
      if (umbruch) {
        // Mehrzeilige Felder gibt es in Stundenzetteln nicht: ein offenes " endet an der Zeile,
        // damit ein einzelnes Zeichen nicht den Rest der Datei verschluckt.
        if (inQuote && !kaputt) kaputt = 'Anführungszeichen nicht geschlossen';
        if (c === '\r' && text[i + 1] === '\n') i++;
        zeileFertig();
        continue;
      }
      if (inQuote) {
        if (c === '"') {
          if (text[i + 1] === '"') { feld += '"'; roh += '""'; i++; continue; }
          inQuote = false; nachQuote = true; roh += c; continue;
        }
        if (feld.length <= MAX_ROH) feld += c;
        if (roh.length < MAX_ROH) roh += c;
        continue;
      }
      if (c === ';') {
        if (felder.length < MAX_SPALTEN) felder.push(feld);
        else if (!kaputt) kaputt = 'Zu viele Spalten';
        feld = ''; nachQuote = false; if (roh.length < MAX_ROH) roh += c; continue;
      }
      if (roh.length < MAX_ROH) roh += c;
      if (nachQuote) {
        if (c !== ' ' && c !== '\t' && !kaputt) kaputt = 'Text nach schließendem Anführungszeichen';
        continue;
      }
      if (c === '"') {
        if (feld.trim() === '') { feld = ''; inQuote = true; }
        else if (!kaputt) kaputt = 'Anführungszeichen mitten im Feld';
        continue;
      }
      if (feld.length <= MAX_ROH) feld += c;
    }
    if (inQuote && !kaputt) kaputt = 'Anführungszeichen nicht geschlossen';
    if (feld !== '' || felder.length > 0 || kaputt) zeileFertig();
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
    return felder.length > 0 && felder[0].trim().replace(/^\uFEFF/, '').toLowerCase() === 'mitarbeiter';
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

    var ersteInhaltszeile = true;
    zeilen.forEach(function (z) {
      var f = z.felder.map(function (x) { return x.trim(); });
      if (!z.kaputt && f.every(function (x) { return x === ''; })) return; // Leerzeile
      if (ersteInhaltszeile) { ersteInhaltszeile = false; if (!z.kaputt && istKopfzeile(f)) return; }
      var name = (f[0] || '').slice(0, MAX_FELD_LAENGE);
      // Mitarbeiter und Monat möglichst früh bestimmen, damit auch Strukturfehler zugeordnet werden.
      var d = f.length > 1 ? parseDatum(f[1]) : null;
      var monatSchl = d && name ? d.jahr + '-' + pad2(d.monat) : null;
      function fehl(grund) {
        fehler.push({ zeile: z.nr, mitarbeiter: name, monat: monatSchl, grund: grund, roh: z.roh.slice(0, 300) });
      }
      if (z.kaputt) return fehl(z.kaputt);
      if (f.length !== 5) return fehl('Erwartet 5 Spalten, gefunden ' + f.length);
      if (name === '') return fehl('Mitarbeiter fehlt');
      if (f[0].length > MAX_FELD_LAENGE) { monatSchl = null; return fehl('Mitarbeitername zu lang'); }
      if (!d) return fehl('Ungültiges Datum: "' + f[1].slice(0, 40) + '"');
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

    // Überlappungen je Mitarbeiter erkennen (Dubletten). Geprüft wird in Dateireihenfolge:
    // die spätere Zeile ist die fehlerhafte. Eine Schicht dauert < 24 h, darum reichen Nachbartage.
    var belegt = new Map(); // Mitarbeiter -> Map(Tagindex -> [Einträge])
    var akzeptiert = [];
    gueltig.forEach(function (g) {
      var tage = belegt.get(g.mitarbeiter);
      if (!tage) { tage = new Map(); belegt.set(g.mitarbeiter, tage); }
      var t0 = Math.floor(g.start / 1440);
      var konflikt = null;
      for (var t = t0 - 1; t <= t0 + 1 && !konflikt; t++) {
        (tage.get(t) || []).some(function (h) {
          if (g.start < h.ende && h.start < g.ende) { konflikt = h; return true; }
          return false;
        });
      }
      if (konflikt) {
        fehler.push({ zeile: g.zeile, mitarbeiter: g.mitarbeiter, monat: g.monat,
          grund: 'Überschneidet sich mit Zeile ' + konflikt.zeile, roh: g.roh.slice(0, 300) });
        return;
      }
      if (!tage.has(t0)) tage.set(t0, []);
      tage.get(t0).push(g);
      akzeptiert.push(g);
    });

    // Aggregation
    var gruppen = new Map();
    function gruppe(ma, monat) {
      var k = ma + '\u0000' + monat;
      if (!gruppen.has(k)) gruppen.set(k, { mitarbeiter: ma, monat: monat, arbeitMin: 0, ueberMin: 0, wochenendeMin: 0, tage: new Map(), fehler: 0, eintraege: 0 });
      return gruppen.get(k);
    }
    akzeptiert.forEach(function (g) {
      var gr = gruppe(g.mitarbeiter, g.monat);
      gr.arbeitMin += g.netto;
      gr.eintraege++;
      gr.tage.set(g.datum.schluessel, (gr.tage.get(g.datum.schluessel) || 0) + g.netto);
      if (g.datum.wochentag === 0 || g.datum.wochentag === 6) gr.wochenendeMin += g.netto;
    });
    var ohneZuordnung = 0;
    fehler.forEach(function (f) {
      if (f.mitarbeiter && f.monat) gruppe(f.mitarbeiter, f.monat).fehler++;
      else ohneZuordnung++;
    });
    var ergebnis = Array.from(gruppen.values()).map(function (gr) {
      gr.tage.forEach(function (min) { gr.ueberMin += Math.max(0, min - TAGES_SOLL_MIN); });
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
    // Steuerzeichen (ESC, BEL, C1 …) entfernen: schützt Terminal und Tabellenprogramm.
    var s = String(wert).replace(/[\u0000-\u001f\u007f-\u009f]/g, '?');
    if (/^[=+\-@|%]/.test(s)) s = "'" + s;
    // Auch bei , und Leerzeichen quoten, damit ein Import mit anderem Trennzeichen
    // kein Teilstück wie ",=1+1" als eigene Formelzelle sieht.
    if (/[;",\s]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"';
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
    csvZelle: csvZelle, alsCsv: alsCsv, MAX_BYTES: 50 * 1024 * 1024, parseDatum: parseDatum, parseZeit: parseZeit };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Stundenzettel = api;
})(typeof self !== 'undefined' ? self : this);
