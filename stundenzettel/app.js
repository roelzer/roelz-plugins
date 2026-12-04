(function () {
  'use strict';
  var S = window.Stundenzettel;
  var ausgabe = document.getElementById('ausgabe');
  var status = document.getElementById('status');
  var letzteUrl = null;
  var MAX_BYTES = S.MAX_BYTES;

  function el(tag, text, cls) {
    var e = document.createElement(tag);
    if (text !== undefined) e.textContent = String(text); // niemals innerHTML: kein XSS über Dateiinhalte
    if (cls) e.className = cls;
    return e;
  }
  function tabelle(kopf, zeilen, numSpalten, cls) {
    var t = el('table');
    if (cls) t.className = cls;
    var tr = el('tr');
    kopf.forEach(function (k) { tr.appendChild(el('th', k)); });
    t.appendChild(el('thead')).appendChild(tr);
    var tb = el('tbody');
    zeilen.forEach(function (z) {
      var r = el('tr');
      z.forEach(function (c, i) { r.appendChild(el('td', c, numSpalten.indexOf(i) >= 0 ? 'n' : '')); });
      tb.appendChild(r);
    });
    t.appendChild(tb);
    return t;
  }

  function zeige(dateiname, bytes) {
    ausgabe.textContent = '';
    status.textContent = '';
    var dek, r;
    try {
      dek = S.dekodiere(bytes);
      r = S.auswerten(dek.text);
    } catch (e) {
      status.textContent = dateiname + ': Auswertung fehlgeschlagen (' + e.message + ')';
      return;
    }
    status.textContent = dateiname + ' – Kodierung: ' + dek.kodierung + ' – ' + r.ergebnis.length + ' Gruppen, ' + r.fehler.length + ' fehlerhafte Zeilen' + (r.gekappt ? ' (Datei gekürzt!)' : '');
    ausgabe.appendChild(el('h2', 'Ergebnis je Mitarbeiter und Monat'));
    ausgabe.appendChild(tabelle(['Mitarbeiter', 'Monat', 'Arbeitsstunden', 'Überstunden (>8 h/Tag)', 'Wochenendstunden', 'Fehlerhafte Zeilen'],
      r.ergebnis.map(function (g) { return [g.mitarbeiter, g.monat, S.stunden(g.arbeitMin), S.stunden(g.ueberMin), S.stunden(g.wochenendeMin), g.fehler]; }),
      [2, 3, 4, 5]));
    if (r.ergebnis.length) {
      var blob = new Blob(['\uFEFF' + S.alsCsv(r)], { type: 'text/csv;charset=utf-8' });
      var a = el('a', 'Ergebnis als CSV herunterladen');
      if (letzteUrl) URL.revokeObjectURL(letzteUrl);
      a.href = letzteUrl = URL.createObjectURL(blob);
      a.download = 'auswertung.csv';
      ausgabe.appendChild(a);
    }
    if (r.fehler.length) {
      ausgabe.appendChild(el('h2', 'Fehlerhafte Zeilen'));
      ausgabe.appendChild(tabelle(['Zeile', 'Grund', 'Inhalt'],
        r.fehler.map(function (f) { return [f.zeile, f.grund, f.roh]; }), [0], 'fehler'));
    }
  }

  function lade(datei) {
    if (!datei) return;
    if (datei.size > MAX_BYTES) { status.textContent = 'Datei zu groß (max. 50 MB).'; return; }
    var fr = new FileReader();
    fr.onload = function () { zeige(datei.name, new Uint8Array(fr.result)); };
    fr.onerror = function () { status.textContent = 'Datei konnte nicht gelesen werden.'; };
    fr.readAsArrayBuffer(datei);
  }

  document.getElementById('datei').addEventListener('change', function (e) { lade(e.target.files[0]); });
  var drop = document.getElementById('drop');
  drop.addEventListener('dragover', function (e) { e.preventDefault(); drop.classList.add('over'); });
  drop.addEventListener('dragleave', function () { drop.classList.remove('over'); });
  drop.addEventListener('drop', function (e) { e.preventDefault(); drop.classList.remove('over'); lade(e.dataTransfer.files[0]); });
})();
