/* Auftragsbuch – reine Logik ohne Oberfläche.
 * Browser: window.HWLogik · Node: module.exports
 * Alle Funktionen geben einen neuen Zustand zurück und verändern die Eingabe nicht. */
(function (wurzel, fabrik) {
  'use strict';
  var modul = fabrik();
  if (typeof module === 'object' && module.exports) module.exports = modul;
  else wurzel.HWLogik = modul;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var STATUS = ['offen', 'in_arbeit', 'fertig', 'abgerechnet'];
  var STATUS_TEXT = { offen: 'Offen', in_arbeit: 'In Arbeit', fertig: 'Fertig', abgerechnet: 'Abgerechnet' };
  var KUNDEN_FELDER = ['name', 'telefon', 'email', 'adresse', 'notiz'];
  var HOECHSTE_NUMMER = 1000000; // Zählerobergrenze je Jahr – größere Werte aus Dateien werden verworfen
  var HOECHSTBETRAG_CENT = Number.MAX_SAFE_INTEGER; // darüber rechnet JavaScript nicht mehr centgenau

  function leererZustand() {
    return { version: 1, naechsteNummer: {}, kunden: [], auftraege: [] };
  }

  function kopie(zustand) {
    return {
      version: 1,
      naechsteNummer: Object.assign({}, zustand.naechsteNummer),
      kunden: zustand.kunden.slice(),
      auftraege: zustand.auftraege.slice()
    };
  }

  function text(wert) {
    return wert === undefined || wert === null ? '' : String(wert).trim();
  }

  function neueId() {
    if (typeof crypto !== 'undefined' && crypto.randomUUID) return crypto.randomUUID();
    return 'id-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
  }

  function zeit(jetzt) {
    return (jetzt instanceof Date ? jetzt : new Date()).toISOString();
  }

  function findeIndex(liste, id) {
    for (var i = 0; i < liste.length; i++) if (liste[i].id === id) return i;
    return -1;
  }

  // ---------- Kunden ----------
  function kundenDaten(daten, basis) {
    var k = Object.assign({}, basis);
    KUNDEN_FELDER.forEach(function (f) {
      if (daten && Object.prototype.hasOwnProperty.call(daten, f)) k[f] = text(daten[f]);
      else if (k[f] === undefined) k[f] = '';
    });
    if (!k.name) throw new Error('Bitte einen Namen für den Kunden eingeben.');
    return k;
  }

  function kundeAnlegen(zustand, daten, jetzt) {
    var kunde = kundenDaten(daten, { id: neueId(), angelegt: zeit(jetzt) });
    var neu = kopie(zustand);
    neu.kunden.push(kunde);
    return { zustand: neu, kunde: kunde };
  }

  function kundeAendern(zustand, id, daten) {
    var i = findeIndex(zustand.kunden, id);
    if (i < 0) throw new Error('Kunde nicht gefunden.');
    var neu = kopie(zustand);
    neu.kunden[i] = kundenDaten(daten, zustand.kunden[i]);
    return neu;
  }

  function auftraegeVonKunde(zustand, kundeId) {
    return zustand.auftraege.filter(function (a) { return a.kundeId === kundeId; });
  }

  function kundeLoeschen(zustand, id, optionen) {
    if (findeIndex(zustand.kunden, id) < 0) throw new Error('Kunde nicht gefunden.');
    var anzahl = auftraegeVonKunde(zustand, id).length;
    if (anzahl > 0 && !(optionen && optionen.mitAuftraegen === true)) {
      throw new Error('Dieser Kunde hat noch ' + anzahl + (anzahl === 1 ? ' Auftrag.' : ' Aufträge.'));
    }
    var neu = kopie(zustand);
    neu.kunden = neu.kunden.filter(function (k) { return k.id !== id; });
    neu.auftraege = neu.auftraege.filter(function (a) { return a.kundeId !== id; });
    return neu;
  }

  // ---------- Beträge ----------
  function betragZuCent(wert) {
    if (wert === undefined || wert === null) return null;
    if (typeof wert === 'number') {
      if (!isFinite(wert) || wert < 0) throw new Error('Bitte einen gültigen Betrag eingeben (z. B. 1.250,00).');
      return hoechstens(Math.round(wert * 100));
    }
    var s = String(wert).replace(/€|EUR/gi, '').replace(/\s/g, '');
    if (s === '') return null;
    if (!/^\d{1,3}(\.\d{3})*(,\d{1,2})?$|^\d+(,\d{1,2})?$|^\d+\.\d{1,2}$/.test(s)) {
      throw new Error('Bitte einen gültigen Betrag eingeben (z. B. 1.250,00).');
    }
    var euro, cent;
    if (/^\d+\.\d{1,2}$/.test(s) && !/^\d{1,3}\.\d{3}$/.test(s)) {
      // Punkt als Dezimaltrenner (z. B. "99.5")
      var t = s.split('.');
      euro = t[0]; cent = t[1];
    } else {
      var teile = s.replace(/\./g, '').split(',');
      euro = teile[0]; cent = teile[1] || '';
    }
    cent = (cent + '00').slice(0, 2);
    return hoechstens(parseInt(euro, 10) * 100 + parseInt(cent, 10));
  }

  function hoechstens(cent) {
    if (cent > HOECHSTBETRAG_CENT) throw new Error('Der Betrag ist zu hoch.');
    return cent;
  }

  function betragText(betragCent) {
    if (betragCent === null || betragCent === undefined) return '';
    var euro = Math.floor(betragCent / 100).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    var cent = ('0' + (betragCent % 100)).slice(-2);
    return euro + ',' + cent + ' €';
  }

  function betragCsv(betragCent) {
    if (betragCent === null || betragCent === undefined) return '';
    return Math.floor(betragCent / 100) + ',' + ('0' + (betragCent % 100)).slice(-2);
  }

  // ---------- Aufträge ----------
  function terminPruefen(wert) {
    var t = text(wert);
    if (t === '') return '';
    var d = new Date(t + 'T00:00:00Z');
    if (!/^\d{4}-\d{2}-\d{2}$/.test(t) || isNaN(d.getTime()) || d.toISOString().slice(0, 10) !== t) {
      throw new Error('Bitte ein gültiges Datum für den Termin eingeben.');
    }
    return t;
  }

  function auftragDaten(zustand, daten, basis) {
    var a = Object.assign({}, basis);
    var hat = function (f) { return daten && Object.prototype.hasOwnProperty.call(daten, f); };
    if (hat('kundeId')) a.kundeId = text(daten.kundeId);
    if (hat('titel')) a.titel = text(daten.titel);
    if (hat('beschreibung')) a.beschreibung = text(daten.beschreibung);
    if (hat('termin')) a.termin = terminPruefen(daten.termin);
    if (hat('betrag')) a.betragCent = betragZuCent(daten.betrag);
    else if (hat('betragCent')) a.betragCent = daten.betragCent === null ? null : betragZuCent(daten.betragCent / 100);
    if (hat('status')) {
      if (STATUS.indexOf(daten.status) < 0) throw new Error('Unbekannter Status.');
      a.status = daten.status;
    }
    if (a.beschreibung === undefined) a.beschreibung = '';
    if (a.termin === undefined) a.termin = '';
    if (a.betragCent === undefined) a.betragCent = null;
    if (!a.kundeId || findeIndex(zustand.kunden, a.kundeId) < 0) throw new Error('Bitte einen Kunden auswählen.');
    if (!a.titel) throw new Error('Bitte einen Titel für den Auftrag eingeben.');
    return a;
  }

  function auftragAnlegen(zustand, daten, jetzt) {
    var datum = jetzt instanceof Date ? jetzt : new Date();
    var a = auftragDaten(zustand, daten, { id: neueId(), status: 'offen' });
    a.status = 'offen';
    var jahr = String(datum.getFullYear());
    var neu = kopie(zustand);
    var lfd = neu.naechsteNummer[jahr] || 1;
    // Sicherheitsnetz: nie eine vorhandene Nummer doppelt vergeben
    var vorhanden = {};
    neu.auftraege.forEach(function (x) { vorhanden[x.nummer] = true; });
    var nummer;
    do { nummer = jahr + '-' + (lfd < 1000 ? ('00' + lfd).slice(-3) : String(lfd)); lfd++; } while (vorhanden[nummer]);
    neu.naechsteNummer[jahr] = lfd;
    a.nummer = nummer;
    a.angelegt = zeit(datum);
    a.geaendert = a.angelegt;
    neu.auftraege.push(a);
    return { zustand: neu, auftrag: a };
  }

  function auftragAendern(zustand, id, daten, jetzt) {
    var i = findeIndex(zustand.auftraege, id);
    if (i < 0) throw new Error('Auftrag nicht gefunden.');
    var a = auftragDaten(zustand, daten, zustand.auftraege[i]);
    a.geaendert = zeit(jetzt);
    var neu = kopie(zustand);
    neu.auftraege[i] = a;
    return neu;
  }

  function statusSetzen(zustand, id, status, jetzt) {
    if (STATUS.indexOf(status) < 0) throw new Error('Unbekannter Status.');
    return auftragAendern(zustand, id, { status: status }, jetzt);
  }

  function auftragLoeschen(zustand, id) {
    if (findeIndex(zustand.auftraege, id) < 0) throw new Error('Auftrag nicht gefunden.');
    var neu = kopie(zustand);
    neu.auftraege = neu.auftraege.filter(function (a) { return a.id !== id; });
    return neu;
  }

  // ---------- Suche und Filter ----------
  function normal(s) {
    return String(s || '').toLocaleLowerCase('de-DE');
  }

  function woerter(suche) {
    return normal(suche).split(/\s+/).filter(Boolean);
  }

  function passt(teile, w) {
    var heu = normal(teile.join(' \u0001 '));
    return w.every(function (x) { return heu.indexOf(x) >= 0; });
  }

  function kundeZu(zustand, id) {
    var i = findeIndex(zustand.kunden, id);
    return i < 0 ? null : zustand.kunden[i];
  }

  function auftraegeFiltern(zustand, filter) {
    filter = filter || {};
    var w = woerter(filter.suche);
    var status = filter.status && filter.status !== 'alle' ? filter.status : null;
    var kundeId = filter.kundeId && filter.kundeId !== 'alle' ? filter.kundeId : null;
    return zustand.auftraege.filter(function (a) {
      if (status && a.status !== status) return false;
      if (kundeId && a.kundeId !== kundeId) return false;
      if (!w.length) return true;
      var k = kundeZu(zustand, a.kundeId) || {};
      return passt([a.nummer, a.titel, a.beschreibung, k.name, k.adresse], w);
    }).sort(function (x, y) {
      if (x.angelegt === y.angelegt) {
        var nx = x.nummer.split('-'), ny = y.nummer.split('-');
        if (nx[0] !== ny[0]) return nx[0] < ny[0] ? 1 : -1;
        return (parseInt(ny[1], 10) || 0) - (parseInt(nx[1], 10) || 0);
      }
      return x.angelegt < y.angelegt ? 1 : -1;
    });
  }

  function kundenFiltern(zustand, suche) {
    var w = woerter(suche);
    return zustand.kunden.filter(function (k) {
      return !w.length || passt([k.name, k.adresse, k.telefon, k.email], w);
    }).sort(function (x, y) { return x.name.localeCompare(y.name, 'de', { sensitivity: 'base' }); });
  }

  // ---------- CSV ----------
  function csvFeld(wert) {
    var s = wert === undefined || wert === null ? '' : String(wert);
    if (/^[=+\-@\t\r]/.test(s)) s = "'" + s;
    // Komma ebenfalls maskieren (Schutz, falls ein Programm Komma als Trenner liest) – außer bei reinen Beträgen.
    if (/[;"\r\n]/.test(s) || (s.indexOf(',') >= 0 && !/^\d+,\d{2}$/.test(s))) s = '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function csvBauen(kopf, zeilen) {
    return '﻿' + [kopf].concat(zeilen).map(function (z) { return z.map(csvFeld).join(';'); }).join('\r\n') + '\r\n';
  }

  function datumDe(iso) {
    if (!iso) return '';
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
    return m ? m[3] + '.' + m[2] + '.' + m[1] : '';
  }

  function csvAuftraege(zustand, auftraege) {
    var zeilen = auftraege.map(function (a) {
      var k = kundeZu(zustand, a.kundeId);
      return [a.nummer, k ? k.name : '', a.titel, a.beschreibung, STATUS_TEXT[a.status] || a.status,
        datumDe(a.termin), betragCsv(a.betragCent), datumDe(a.angelegt)];
    });
    return csvBauen(['Nummer', 'Kunde', 'Titel', 'Beschreibung', 'Status', 'Termin', 'Betrag (EUR)', 'Angelegt'], zeilen);
  }

  function csvKunden(zustand, kunden) {
    var zeilen = kunden.map(function (k) {
      return [k.name, k.telefon, k.email, k.adresse, k.notiz, auftraegeVonKunde(zustand, k.id).length];
    });
    return csvBauen(['Name', 'Telefon', 'E-Mail', 'Adresse', 'Notiz', 'Aufträge'], zeilen);
  }

  // ---------- Laden und Sicherung ----------
  function istText(x) { return typeof x === 'string'; }

  function strukturPruefen(d) {
    if (!d || typeof d !== 'object' || Array.isArray(d)) throw new Error('Die Datei enthält keine Auftragsbuch-Daten.');
    if (d.version !== 1) throw new Error('Unbekannte Datenversion – die Datei stammt nicht aus diesem Auftragsbuch.');
    if (!Array.isArray(d.kunden) || !Array.isArray(d.auftraege)) throw new Error('Die Datei enthält keine Auftragsbuch-Daten.');
    var kundenIds = Object.create(null);
    d.kunden.forEach(function (k) {
      if (!k || !istText(k.id) || !istText(k.name) || !k.name.trim()) throw new Error('Ein Kunde in der Datei ist unvollständig.');
      if (kundenIds[k.id]) throw new Error('Die Datei enthält einen Kunden doppelt.');
      kundenIds[k.id] = true;
    });
    var auftragIds = Object.create(null), nummern = Object.create(null);
    d.auftraege.forEach(function (a) {
      if (!a || !istText(a.id) || !istText(a.nummer) || !istText(a.titel) || STATUS.indexOf(a.status) < 0) {
        throw new Error('Ein Auftrag in der Datei ist unvollständig.');
      }
      if (auftragIds[a.id] || nummern[a.nummer]) throw new Error('Die Datei enthält einen Auftrag doppelt.');
      auftragIds[a.id] = true;
      nummern[a.nummer] = true;
      if (!istText(a.kundeId) || !kundenIds[a.kundeId]) throw new Error('Ein Auftrag in der Datei verweist auf einen unbekannten Kunden.');
      if (a.betragCent !== null && a.betragCent !== undefined && !(Number.isInteger(a.betragCent) && a.betragCent >= 0)) {
        throw new Error('Ein Auftrag in der Datei hat einen ungültigen Betrag.');
      }
    });
    var z = {
      version: 1,
      naechsteNummer: zaehlerPruefen(d.naechsteNummer),
      kunden: d.kunden.map(function (k) {
        var n = { id: k.id, angelegt: istText(k.angelegt) ? k.angelegt : '' };
        KUNDEN_FELDER.forEach(function (f) { n[f] = istText(k[f]) ? k[f] : ''; });
        return n;
      }),
      auftraege: d.auftraege.map(function (a) {
        return {
          id: a.id, nummer: a.nummer, kundeId: a.kundeId, titel: a.titel,
          beschreibung: istText(a.beschreibung) ? a.beschreibung : '', status: a.status,
          termin: istText(a.termin) ? a.termin : '', betragCent: Number.isInteger(a.betragCent) ? a.betragCent : null,
          angelegt: istText(a.angelegt) ? a.angelegt : '', geaendert: istText(a.geaendert) ? a.geaendert : ''
        };
      })
    };
    return z;
  }

  // Nur Einträge „JJJJ“ → positive ganze Zahl übernehmen; alles andere wird verworfen
  // (die Nummernvergabe überspringt vorhandene Nummern ohnehin).
  function zaehlerPruefen(z) {
    var erg = {};
    if (!z || typeof z !== 'object' || Array.isArray(z)) return erg;
    Object.keys(z).forEach(function (jahr) {
      if (/^\d{4}$/.test(jahr) && Number.isInteger(z[jahr]) && z[jahr] >= 1 && z[jahr] <= HOECHSTE_NUMMER) erg[jahr] = z[jahr];
    });
    return erg;
  }

  function zustandLaden(textWert) {
    if (textWert === null || textWert === undefined || String(textWert).trim() === '') {
      return { zustand: leererZustand(), fehler: null };
    }
    try {
      return { zustand: strukturPruefen(JSON.parse(textWert)), fehler: null };
    } catch (e) {
      return {
        zustand: leererZustand(),
        fehler: 'Die gespeicherten Daten sind beschädigt und konnten nicht gelesen werden (' +
          (e instanceof SyntaxError ? 'kein gültiges Format' : e.message) + ').'
      };
    }
  }

  function sicherungPruefen(textWert) {
    var d;
    try { d = JSON.parse(textWert); } catch (e) { throw new Error('Die Datei ist keine gültige Sicherung (kein JSON).'); }
    return { zustand: strukturPruefen(d) };
  }

  return {
    STATUS: STATUS, STATUS_TEXT: STATUS_TEXT,
    leererZustand: leererZustand,
    kundeAnlegen: kundeAnlegen, kundeAendern: kundeAendern, kundeLoeschen: kundeLoeschen,
    auftraegeVonKunde: auftraegeVonKunde,
    auftragAnlegen: auftragAnlegen, auftragAendern: auftragAendern, statusSetzen: statusSetzen,
    auftragLoeschen: auftragLoeschen,
    auftraegeFiltern: auftraegeFiltern, kundenFiltern: kundenFiltern,
    betragText: betragText, betragZuCent: betragZuCent, datumDe: datumDe,
    csvAuftraege: csvAuftraege, csvKunden: csvKunden,
    zustandLaden: zustandLaden, sicherungPruefen: sicherungPruefen
  };
});
