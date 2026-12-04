/* Auftragsbuch – Oberfläche. Nutzt window.HWLogik (logik.js).
 * Sicherheitsregel: Nutzertexte nie als HTML einsetzen – nur über textContent (Funktion el). */
(function () {
  'use strict';
  var L = window.HWLogik;
  var SCHLUESSEL = 'handwerk-auftraege:v1';
  var THEMA_SCHLUESSEL = 'handwerk-auftraege:thema';

  var $ = function (sel, wurzel) { return (wurzel || document).querySelector(sel); };
  var tid = function (id, wurzel) { return $('[data-testid="' + id + '"]', wurzel); };

  // ---------- Zustand und Speicher ----------
  var zustand = L.leererZustand();
  var beschaedigtRoh = null; // unlesbare Speicherdaten (bleiben zum Herunterladen verfügbar)
  var beschaedigtAbgelegt = false; // schon als Kopie unter eigenem Schlüssel abgelegt?
  var ansicht = 'auftraege';
  var suche = { auftraege: '', kunden: '' };
  var filter = { status: 'alle', kundeId: 'alle' };

  function speicherLesen() {
    try { return window.localStorage.getItem(SCHLUESSEL); } catch (e) { speicherWarnung(true); return null; }
  }

  // Dauerhinweis, solange der Browserspeicher nicht schreibbar ist.
  function speicherWarnung(an) { $('#speicher-warnung').hidden = !an; }

  function laden() {
    var roh = speicherLesen();
    var erg = L.zustandLaden(roh);
    zustand = erg.zustand;
    if (erg.fehler) {
      beschaedigtRoh = roh;
      $('#speicher-fehler-text').textContent = erg.fehler;
      $('#speicher-fehler').hidden = false;
    }
  }

  function speichern() {
    try {
      if (beschaedigtRoh !== null && !beschaedigtAbgelegt) {
        // Beschädigte Daten nie stillschweigend überschreiben: vorher unter eigenem Schlüssel ablegen.
        window.localStorage.setItem(SCHLUESSEL + ':beschaedigt:' + new Date().toISOString(), beschaedigtRoh);
        beschaedigtAbgelegt = true;
      }
      window.localStorage.setItem(SCHLUESSEL, JSON.stringify(zustand));
      speicherWarnung(false);
      return true;
    } catch (e) {
      speicherWarnung(true);
      toast('Speichern im Browser fehlgeschlagen – bitte „Sichern“ nutzen, damit nichts verloren geht.', 'fehler');
      return false;
    }
  }

  // Änderung anwenden: Logik ausführen (wirft bei ungültigen Daten, Zustand bleibt dann unverändert),
  // speichern, neu zeichnen. Ergebnis: true nur, wenn auch im Browser gespeichert wurde.
  function aendern(funktion) {
    zustand = funktion(zustand);
    var gespeichert = speichern();
    zeichnen();
    return gespeichert;
  }

  // Für Bestätigungsdialoge: Fehler sichtbar machen statt verschlucken.
  function sicherAendern(funktion, erfolgsText, art) {
    try {
      if (aendern(funktion) && erfolgsText) toast(erfolgsText, art);
      $('#suche').focus({ preventScroll: true }); // Fokus nach dem Schließen nicht verlieren
    } catch (e) {
      toast(e.message, 'fehler');
      zeichnen();
    }
  }

  // Andere Registerkarte hat gespeichert → übernehmen, damit nichts überschrieben wird.
  window.addEventListener('storage', function (e) {
    if (e.key !== SCHLUESSEL || e.newValue === null) return;
    var erg = L.zustandLaden(e.newValue);
    if (!erg.fehler) { zustand = erg.zustand; zeichnen(); }
  });

  // ---------- DOM-Helfer ----------
  function el(tag, attrs, kinder) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'text') e.textContent = v;
      else if (k === 'class') e.className = v;
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    });
    (kinder || []).forEach(function (c) {
      if (c === null || c === undefined || c === false) return;
      e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    });
    return e;
  }

  function icon(name) {
    var ns = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('class', 'ic');
    svg.setAttribute('aria-hidden', 'true');
    var use = document.createElementNS(ns, 'use');
    use.setAttribute('href', '#i-' + name);
    svg.appendChild(use);
    return svg;
  }

  function toast(text, art, testid) {
    var t = el('div', { class: 'toast ' + (art || ''), role: art === 'fehler' ? 'alert' : 'status', 'data-testid': testid }, [icon(art === 'fehler' ? 'alert' : 'check'), el('span', { text: text })]);
    var box = $('#toasts');
    while (box.children.length >= 3) box.firstElementChild.remove();
    box.appendChild(t);
    setTimeout(function () { t.classList.add('raus'); setTimeout(function () { t.remove(); }, 220); }, art === 'fehler' ? 5000 : 2600);
  }

  function heute() {
    var d = new Date();
    return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  }

  var datumDe = L.datumDe;

  function kundeName(id) {
    for (var i = 0; i < zustand.kunden.length; i++) if (zustand.kunden[i].id === id) return zustand.kunden[i].name;
    return '–';
  }

  // ---------- Zeichnen ----------
  function zeichnen() {
    var auftragsAnsicht = ansicht === 'auftraege';
    document.querySelectorAll('.reiter [role="tab"]').forEach(function (b) {
      b.setAttribute('aria-selected', String(b.getAttribute('data-ansicht') === ansicht));
    });
    reiterMarke();
    $('#neu-auftrag').hidden = !auftragsAnsicht;
    $('#neu-kunde').hidden = auftragsAnsicht;
    $('#auftrag-filter').hidden = !auftragsAnsicht;
    var s = $('#suche');
    if (s.value !== suche[ansicht]) s.value = suche[ansicht];
    s.placeholder = auftragsAnsicht ? 'Suchen: Nummer, Titel, Kunde, Ort …' : 'Suchen: Name, Ort, Telefon, E-Mail …';
    filterAuswahlZeichnen();
    kennzahlenZeichnen();
    if (auftragsAnsicht) auftraegeZeichnen(); else kundenZeichnen();
  }

  function reiterMarke() {
    var aktiv = $('.reiter [aria-selected="true"]');
    var marke = $('.reiter-marke');
    if (!aktiv || !marke) return;
    marke.style.width = aktiv.offsetWidth + 'px';
    marke.style.transform = 'translateX(' + aktiv.offsetLeft + 'px)';
  }

  function filterAuswahlZeichnen() {
    var fs = $('#filter-status');
    if (fs.options.length === 1) {
      L.STATUS.forEach(function (st) { fs.appendChild(el('option', { value: st, text: L.STATUS_TEXT[st] })); });
    }
    fs.value = filter.status;
    var fk = $('#filter-kunde');
    var kunden = L.kundenFiltern(zustand, '');
    if (filter.kundeId !== 'alle' && !kunden.some(function (k) { return k.id === filter.kundeId; })) filter.kundeId = 'alle';
    fk.replaceChildren(el('option', { value: 'alle', text: 'Alle Kunden' }));
    kunden.forEach(function (k) { fk.appendChild(el('option', { value: k.id, text: k.name })); });
    fk.value = filter.kundeId;
  }

  var alteZahlen = null;
  var ruhig = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Zahl weich zum neuen Wert zählen (Erfolgsmoment), ohne Bewegungswunsch sofort.
  function hochzaehlen(knoten, von, bis) {
    if (ruhig || von === bis || von === undefined) { knoten.textContent = String(bis); return; }
    var start = null;
    knoten.classList.add('zaehlt');
    function schritt(t) {
      if (start === null) start = t;
      var p = Math.min(1, (t - start) / 450);
      var e = 1 - Math.pow(1 - p, 3);
      knoten.textContent = String(Math.round(von + (bis - von) * e));
      if (p < 1) requestAnimationFrame(schritt); else knoten.classList.remove('zaehlt');
    }
    requestAnimationFrame(schritt);
  }

  function kennzahlenZeichnen() {
    var box = $('#kennzahlen');
    var zahlen = {}, summe = {};
    L.STATUS.forEach(function (st) { zahlen[st] = 0; summe[st] = 0; });
    zustand.auftraege.forEach(function (a) { zahlen[a.status]++; summe[a.status] += a.betragCent || 0; });
    var unter = {
      offen: zahlen.offen ? L.betragText(summe.offen) || 'ohne Betrag' : 'nichts offen',
      in_arbeit: zahlen.in_arbeit ? L.betragText(summe.in_arbeit) || 'ohne Betrag' : 'gerade nichts',
      fertig: zahlen.fertig ? (L.betragText(summe.fertig) || '0,00 €') + ' abzurechnen' : 'alles abgerechnet',
      abgerechnet: L.betragText(summe.abgerechnet) || '0,00 €'
    };
    box.replaceChildren.apply(box, L.STATUS.map(function (st) {
      return el('button', {
        type: 'button', class: 'kennzahl', 'aria-pressed': String(ansicht === 'auftraege' && filter.status === st),
        title: 'Nur „' + L.STATUS_TEXT[st] + '“ anzeigen',
        onclick: function () {
          ansicht = 'auftraege';
          filter.status = filter.status === st ? 'alle' : st;
          zeichnen();
        }
      }, [
        el('span', { class: 'kennzahl-kopf' }, [el('span', { class: 'punkt ' + st }), L.STATUS_TEXT[st]]),
        (function () {
          var w = el('span', { class: 'kennzahl-wert', text: String(zahlen[st]) });
          if (alteZahlen) hochzaehlen(w, alteZahlen[st], zahlen[st]);
          return w;
        })(),
        el('span', { class: 'kennzahl-unter', text: unter[st] })
      ]);
    }));
    alteZahlen = zahlen;
  }

  function leerHinweis(titel, text, knopfText, aktion, iconName) {
    return el('div', { class: 'leer', 'data-testid': 'leer-hinweis' }, [
      el('div', { class: 'leer-zeichen' }, [icon(iconName || 'plus')]),
      el('h3', { text: titel }),
      el('p', { text: text }),
      knopfText ? el('button', { type: 'button', class: 'knopf haupt', onclick: aktion }, [icon('plus'), knopfText]) : null
    ]);
  }

  function anzahlText(n, gesamt, einzahl, mehrzahl) {
    var w = n === 1 ? einzahl : mehrzahl;
    // Dativ nach „von“: „1 von 2 Aufträgen“, „1 von 3 Kunden“
    var dativ = gesamt === 1 ? einzahl : (/n$/.test(mehrzahl) ? mehrzahl : mehrzahl + 'n');
    return n === gesamt ? n + ' ' + w : n + ' von ' + gesamt + ' ' + dativ;
  }

  var bekannteIds = {}; // je Ansicht: Zeilen, die schon zu sehen waren – nur neue gleiten ein

  function neuMarkieren(karten) {
    var bekannt = bekannteIds[ansicht];
    var jetzt = bekannt || Object.create(null);
    karten.forEach(function (k) {
      var id = k.getAttribute('data-id');
      if (bekannt && !bekannt[id]) k.classList.add('neu');
      jetzt[id] = true;
    });
    bekannteIds[ansicht] = jetzt;
    return karten;
  }

  function tageSeit(iso) {
    var a = new Date(iso + 'T00:00:00'), b = new Date(heute() + 'T00:00:00');
    return Math.round((b - a) / 86400000);
  }

  function auftraegeZeichnen() {
    var liste = L.auftraegeFiltern(zustand, { suche: suche.auftraege, status: filter.status, kundeId: filter.kundeId });
    $('#anzahl').textContent = anzahlText(liste.length, zustand.auftraege.length, 'Auftrag', 'Aufträge');
    var box = $('#liste');
    if (!zustand.auftraege.length) {
      box.replaceChildren(zustand.kunden.length
        ? leerHinweis('Noch keine Aufträge', 'Legen Sie den ersten Auftrag an – die Auftragsnummer wird automatisch vergeben.', 'Neuer Auftrag', function () { auftragFormular(); })
        : leerHinweis('Willkommen im Auftragsbuch', 'Legen Sie zuerst einen Kunden an. Danach können Sie Aufträge erfassen, den Status verfolgen und alles als CSV exportieren.', 'Ersten Kunden anlegen', function () { kundeFormular(); }));
      return;
    }
    if (!liste.length) {
      box.replaceChildren(leerHinweis('Nichts gefunden', 'Kein Auftrag passt zu Suche und Filter.', 'Filter zurücksetzen', function () {
        suche.auftraege = ''; filter.status = 'alle'; filter.kundeId = 'alle'; zeichnen();
      }, 'search'));
      return;
    }
    var h = heute();
    box.replaceChildren.apply(box, neuMarkieren(liste.map(function (a) {
      var ueberfaellig = a.termin && a.termin < h && (a.status === 'offen' || a.status === 'in_arbeit');
      var wahl = el('select', {
        class: 'status-wahl', 'data-testid': 'auftrag-status', 'data-status': a.status, 'aria-label': 'Status von Auftrag ' + a.nummer
      }, L.STATUS.map(function (st) { return el('option', { value: st, text: L.STATUS_TEXT[st] }); }));
      wahl.value = a.status;
      wahl.addEventListener('change', function () {
        var neu = wahl.value;
        try {
          var ok = aendern(function (z) { return L.statusSetzen(z, a.id, neu); });
          var zeile = Array.prototype.find.call(document.querySelectorAll('.auftrag-zeile'), function (z) { return z.getAttribute('data-id') === a.id; });
          if (zeile) zeile.querySelector('.status-wahl').classList.add('geaendert');
          if (ok) toast(neu === 'abgerechnet' ? 'Auftrag ' + a.nummer + ' abgerechnet – erledigt!' : a.nummer + ': ' + L.STATUS_TEXT[neu], neu === 'abgerechnet' ? 'fest' : '');
        } catch (e) { toast(e.message, 'fehler'); zeichnen(); }
      });
      return el('article', { class: 'karte auftrag-zeile st-' + a.status, 'data-testid': 'auftrag-zeile', 'data-id': a.id }, [
        el('div', { class: 'karte-haupt' }, [
          el('div', { class: 'karte-titel' }, [
            el('span', { class: 'nummer', 'data-testid': 'auftrag-nummer', text: a.nummer }),
            el('strong', { text: a.titel, title: a.titel })
          ]),
          el('div', { class: 'meta' }, [
            el('span', { title: 'Kunde' }, [icon('pin'), kundeName(a.kundeId)]),
            a.termin ? el('span', { class: ueberfaellig ? 'faellig' : null, title: ueberfaellig ? 'Termin überschritten' : 'Termin' }, [
              icon(ueberfaellig ? 'alert' : 'cal'), datumDe(a.termin),
              ueberfaellig ? el('em', { class: 'etikett', text: (function (t) { return t === 1 ? 'seit 1 Tag überfällig' : 'seit ' + t + ' Tagen überfällig'; })(tageSeit(a.termin)) }) : null
            ]) : null
          ]),
          a.beschreibung ? el('p', { class: 'beschreibung', text: a.beschreibung, title: a.beschreibung }) : null
        ]),
        el('div', { class: 'karte-rechts' }, [
          el('span', { class: 'betrag' + (a.betragCent === null ? ' ohne' : ''), text: a.betragCent === null ? 'kein Betrag' : L.betragText(a.betragCent) }),
          wahl,
          el('button', { type: 'button', class: 'knopf icon', 'data-testid': 'bearbeiten', 'aria-label': 'Auftrag ' + a.nummer + ' bearbeiten', title: 'Bearbeiten', onclick: function () { auftragFormular(a); } }, [icon('edit')]),
          el('button', { type: 'button', class: 'knopf icon loesch', 'data-testid': 'loeschen', 'aria-label': 'Auftrag ' + a.nummer + ' löschen', title: 'Löschen', onclick: function () { auftragLoeschen(a); } }, [icon('trash')])
        ])
      ]);
    })));
  }

  function kundenZeichnen() {
    var liste = L.kundenFiltern(zustand, suche.kunden);
    $('#anzahl').textContent = anzahlText(liste.length, zustand.kunden.length, 'Kunde', 'Kunden');
    var box = $('#liste');
    if (!zustand.kunden.length) {
      box.replaceChildren(leerHinweis('Noch keine Kunden', 'Legen Sie Ihren ersten Kunden mit Name, Telefon und Adresse an.', 'Ersten Kunden anlegen', function () { kundeFormular(); }));
      return;
    }
    if (!liste.length) {
      box.replaceChildren(leerHinweis('Nichts gefunden', 'Kein Kunde passt zur Suche.', 'Suche zurücksetzen', function () { suche.kunden = ''; zeichnen(); }, 'search'));
      return;
    }
    box.replaceChildren.apply(box, neuMarkieren(liste.map(function (k) {
      var anzahl = L.auftraegeVonKunde(zustand, k.id).length;
      return el('article', { class: 'karte kunde-zeile', 'data-testid': 'kunde-zeile', 'data-id': k.id }, [
        el('div', { class: 'karte-haupt' }, [
          el('div', { class: 'karte-titel' }, [el('strong', { text: k.name, title: k.name })]),
          el('div', { class: 'meta' }, [
            k.adresse ? el('span', { title: 'Adresse' }, [icon('pin'), k.adresse]) : null,
            k.telefon ? el('span', { title: 'Telefon' }, [icon('phone'), el('a', { href: 'tel:' + k.telefon.replace(/[^\d+]/g, ''), text: k.telefon })]) : null,
            k.email ? el('span', { title: 'E-Mail' }, [/^[^\s@?&#]+@[^\s@?&#]+$/.test(k.email) ? el('a', { href: 'mailto:' + encodeURIComponent(k.email).replace('%40', '@'), text: k.email }) : k.email]) : null
          ]),
          k.notiz ? el('p', { class: 'beschreibung', text: k.notiz, title: k.notiz }) : null
        ]),
        el('div', { class: 'karte-rechts' }, [
          el('button', {
            type: 'button', class: 'knopf klein geist', title: 'Aufträge dieses Kunden anzeigen',
            onclick: function () { ansicht = 'auftraege'; filter.kundeId = k.id; filter.status = 'alle'; suche.auftraege = ''; zeichnen(); }
          }, [anzahl === 1 ? '1 Auftrag' : anzahl + ' Aufträge']),
          el('button', { type: 'button', class: 'knopf klein', title: 'Neuen Auftrag für diesen Kunden', onclick: function () { auftragFormular(null, k.id); } }, [icon('plus'), 'Auftrag']),
          el('button', { type: 'button', class: 'knopf icon', 'data-testid': 'bearbeiten', 'aria-label': k.name + ' bearbeiten', title: 'Bearbeiten', onclick: function () { kundeFormular(k); } }, [icon('edit')]),
          el('button', { type: 'button', class: 'knopf icon loesch', 'data-testid': 'loeschen', 'aria-label': k.name + ' löschen', title: 'Löschen', onclick: function () { kundeLoeschen(k); } }, [icon('trash')])
        ])
      ]);
    })));
  }

  // ---------- Formular ----------
  var formularAktion = null;

  function feld(beschriftung, name, wert, optionen) {
    optionen = optionen || {};
    var eingabe;
    if (optionen.art === 'textarea') eingabe = el('textarea', { name: name, rows: 3, maxlength: 4000 });
    else if (optionen.art === 'select') {
      eingabe = el('select', { name: name }, optionen.auswahl.map(function (o) { return el('option', { value: o[0], text: o[1] }); }));
    } else eingabe = el('input', { name: name, type: optionen.art || 'text', autocomplete: optionen.autocomplete || 'off', inputmode: optionen.inputmode, placeholder: optionen.platzhalter, maxlength: 300 });
    eingabe.value = wert === undefined || wert === null ? '' : wert;
    return el('label', { class: 'feld' + (optionen.breit ? ' breit' : '') }, [
      el('span', {}, [beschriftung, optionen.pflicht ? el('em', { text: ' *' }) : null]),
      eingabe,
      optionen.hilfe ? el('small', { class: 'hilfe', text: optionen.hilfe }) : null
    ]);
  }

  function formularOeffnen(titel, felder, aktion) {
    $('#formular-titel').textContent = titel;
    $('#formular-felder').replaceChildren.apply($('#formular-felder'), felder);
    var f = $('#formular-fehler');
    f.hidden = true; f.textContent = '';
    formularAktion = aktion;
    var d = $('#formular-dialog');
    if (!d.open) d.showModal();
    var erstes = $('#formular-felder input, #formular-felder select');
    if (erstes) erstes.focus();
  }

  function formularDaten() {
    var daten = {};
    Array.prototype.forEach.call($('#formular').elements, function (e) { if (e.name) daten[e.name] = e.value; });
    return daten;
  }

  function formularSchliessen() { $('#formular-dialog').close(); formularAktion = null; }

  $('#formular').addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (!formularAktion) return;
    try {
      var meldung = formularAktion(formularDaten());
      formularSchliessen();
      if (meldung) toast(meldung, 'fest');
    } catch (e) {
      var f = $('#formular-fehler');
      f.hidden = false;
      f.textContent = e.message;
      // Betroffenes Feld markieren und dorthin springen
      var feldName = /Namen/.test(e.message) ? 'name' : /Kunden/.test(e.message) ? 'kundeId' : /Titel/.test(e.message) ? 'titel'
        : /Betrag/.test(e.message) ? 'betrag' : /Datum/.test(e.message) ? 'termin' : null;
      Array.prototype.forEach.call($('#formular').elements, function (x) { x.removeAttribute('aria-invalid'); });
      var ziel = feldName && $('#formular').elements[feldName];
      if (ziel) { ziel.setAttribute('aria-invalid', 'true'); ziel.setAttribute('aria-describedby', 'formular-fehler'); ziel.focus(); }
      // Neustart der Wackel-Animation
      f.style.animation = 'none'; void f.offsetWidth; f.style.animation = '';
    }
  });
  $('#abbrechen').addEventListener('click', formularSchliessen);
  $('#abbrechen-x').addEventListener('click', formularSchliessen);

  function kundeFormular(k) {
    k = k || {};
    formularOeffnen(k.id ? 'Kunde bearbeiten' : 'Neuer Kunde', [
      feld('Name', 'name', k.name, { pflicht: true, breit: true, autocomplete: 'name', platzhalter: 'z. B. Familie Wagner oder Bäckerei Huber' }),
      feld('Telefon', 'telefon', k.telefon, { art: 'tel', autocomplete: 'tel', inputmode: 'tel' }),
      feld('E-Mail', 'email', k.email, { art: 'email', autocomplete: 'email', inputmode: 'email' }),
      feld('Adresse', 'adresse', k.adresse, { breit: true, platzhalter: 'Straße, PLZ Ort' }),
      feld('Notiz', 'notiz', k.notiz, { art: 'textarea', breit: true, platzhalter: 'z. B. Schlüssel beim Nachbarn, nur vormittags erreichbar' })
    ], function (daten) {
      if (k.id) return aendern(function (z) { return L.kundeAendern(z, k.id, daten); }) ? 'Kunde gespeichert' : null;
      var neuerKunde;
      var ok = aendern(function (z) { var r = L.kundeAnlegen(z, daten); neuerKunde = r.kunde; return r.zustand; });
      return ok ? 'Kunde „' + neuerKunde.name + '“ angelegt' : null;
    });
  }

  function auftragFormular(a, kundeVorwahl) {
    if (!zustand.kunden.length) {
      toast('Bitte zuerst einen Kunden anlegen.');
      kundeFormular();
      return;
    }
    a = a || {};
    var kundenAuswahl = [['', 'Kunde wählen …']].concat(L.kundenFiltern(zustand, '').map(function (k) { return [k.id, k.name]; }));
    var vorwahl = a.kundeId || kundeVorwahl || (filter.kundeId !== 'alle' ? filter.kundeId : (zustand.kunden.length === 1 ? zustand.kunden[0].id : ''));
    var felder = [
      feld('Kunde', 'kundeId', vorwahl, { art: 'select', auswahl: kundenAuswahl, pflicht: true, breit: true }),
      feld('Titel', 'titel', a.titel, { pflicht: true, breit: true, platzhalter: 'z. B. Badsanierung, Heizungswartung' }),
      feld('Beschreibung', 'beschreibung', a.beschreibung, { art: 'textarea', breit: true }),
      feld('Termin', 'termin', a.termin, { art: 'date' }),
      feld('Betrag (€)', 'betrag', a.betragCent === null || a.betragCent === undefined ? '' : L.betragText(a.betragCent).replace(' €', ''), { inputmode: 'decimal', platzhalter: 'z. B. 1.250,00', hilfe: 'optional' })
    ];
    if (a.id) felder.push(feld('Status', 'status', a.status, { art: 'select', auswahl: L.STATUS.map(function (s) { return [s, L.STATUS_TEXT[s]]; }) }));
    formularOeffnen(a.id ? 'Auftrag ' + a.nummer + ' bearbeiten' : 'Neuer Auftrag', felder, function (daten) {
      if (a.id) return aendern(function (z) { return L.auftragAendern(z, a.id, daten); }) ? 'Auftrag ' + a.nummer + ' gespeichert' : null;
      var neu;
      var ok = aendern(function (z) { var r = L.auftragAnlegen(z, daten); neu = r.auftrag; return r.zustand; });
      return ok ? 'Auftrag ' + neu.nummer + ' angelegt' : null;
    });
  }

  // ---------- Bestätigen und Löschen ----------
  var bestaetigenFertig = null;
  function bestaetigen(titel, text, jaText) {
    $('#bestaetigen-titel').textContent = titel;
    $('#bestaetigen-text').textContent = text;
    tid('bestaetigen-ja').textContent = jaText || 'Löschen';
    var d = $('#bestaetigen-dialog');
    d.showModal();
    tid('bestaetigen-nein').focus();
    return new Promise(function (aufloesen) { bestaetigenFertig = aufloesen; });
  }
  function bestaetigenEnde(ja) {
    var d = $('#bestaetigen-dialog');
    if (d.open) d.close();
    if (bestaetigenFertig) { var f = bestaetigenFertig; bestaetigenFertig = null; f(ja); }
  }
  tid('bestaetigen-ja').addEventListener('click', function () { bestaetigenEnde(true); });
  tid('bestaetigen-nein').addEventListener('click', function () { bestaetigenEnde(false); });
  $('#bestaetigen-dialog').addEventListener('cancel', function () { bestaetigenEnde(false); });

  function auftragLoeschen(a) {
    bestaetigen('Auftrag löschen?', 'Auftrag ' + a.nummer + ' „' + a.titel + '“ wird endgültig gelöscht.').then(function (ja) {
      if (!ja) return;
      sicherAendern(function (z) { return L.auftragLoeschen(z, a.id); }, 'Auftrag ' + a.nummer + ' gelöscht');
    });
  }

  function kundeLoeschen(k) {
    var n = L.auftraegeVonKunde(zustand, k.id).length;
    var text = n
      ? '„' + k.name + '“ hat ' + (n === 1 ? '1 Auftrag' : n + ' Aufträge') + '. Kunde und alle seine Aufträge werden endgültig gelöscht.'
      : '„' + k.name + '“ wird endgültig gelöscht.';
    bestaetigen(n ? 'Kunde mit Aufträgen löschen?' : 'Kunde löschen?', text, n ? 'Kunde und Aufträge löschen' : 'Löschen').then(function (ja) {
      if (!ja) return;
      sicherAendern(function (z) { return L.kundeLoeschen(z, k.id, { mitAuftraegen: true }); }, 'Kunde „' + k.name + '“ gelöscht');
    });
  }

  // ---------- Export und Sicherung ----------
  function datei(name, inhalt, typ) {
    var url = URL.createObjectURL(new Blob([inhalt], { type: typ }));
    var a = el('a', { href: url, download: name });
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }

  tid('export-csv').addEventListener('click', function () {
    if (ansicht === 'auftraege') {
      var liste = L.auftraegeFiltern(zustand, { suche: suche.auftraege, status: filter.status, kundeId: filter.kundeId });
      if (!liste.length) { toast('Keine Aufträge zum Exportieren.', 'fehler'); return; }
      datei('auftraege-' + heute() + '.csv', L.csvAuftraege(zustand, liste), 'text/csv;charset=utf-8');
      toast(liste.length + (liste.length === 1 ? ' Auftrag' : ' Aufträge') + ' als CSV exportiert');
    } else {
      var kunden = L.kundenFiltern(zustand, suche.kunden);
      if (!kunden.length) { toast('Keine Kunden zum Exportieren.', 'fehler'); return; }
      datei('kunden-' + heute() + '.csv', L.csvKunden(zustand, kunden), 'text/csv;charset=utf-8');
      toast(kunden.length + (kunden.length === 1 ? ' Kunde' : ' Kunden') + ' als CSV exportiert');
    }
  });

  $('#warnung-sichern').addEventListener('click', function () { tid('sicherung-speichern').click(); });
  tid('sicherung-speichern').addEventListener('click', function () {
    datei('auftragsbuch-sicherung-' + heute() + '.json', JSON.stringify(zustand, null, 2), 'application/json');
    toast('Sicherung gespeichert – Datei gut aufbewahren');
  });

  $('#rohdaten-laden').addEventListener('click', function () {
    if (beschaedigtRoh === null) { toast('Keine beschädigten Daten vorhanden.'); return; }
    datei('auftragsbuch-beschaedigt-' + heute() + '.txt', beschaedigtRoh, 'text/plain');
  });
  $('#fehler-verstanden').addEventListener('click', function () { $('#speicher-fehler').hidden = true; });

  tid('sicherung-laden').addEventListener('change', function (ev) {
    var f = ev.target.files && ev.target.files[0];
    ev.target.value = '';
    if (!f) return;
    var leser = new FileReader();
    leser.onload = function () {
      var neu;
      try { neu = L.sicherungPruefen(String(leser.result)).zustand; } catch (e) { toast(e.message, 'fehler', 'sicherung-fehler'); return; }
      var hinweis = 'Die Sicherung enthält ' + neu.kunden.length + ' Kunden und ' + neu.auftraege.length +
        ' Aufträge. Die aktuellen Daten (' + zustand.kunden.length + ' Kunden, ' + zustand.auftraege.length + ' Aufträge) werden ersetzt.';
      bestaetigen('Sicherung wiederherstellen?', hinweis, 'Wiederherstellen').then(function (ja) {
        if (!ja) return;
        $('#speicher-fehler').hidden = true;
        sicherAendern(function () { return neu; }, 'Sicherung wiederhergestellt', 'fest');
      });
    };
    leser.onerror = function () { toast('Die Datei konnte nicht gelesen werden.', 'fehler', 'sicherung-fehler'); };
    leser.readAsText(f);
  });

  // ---------- Bedienung ----------
  document.querySelectorAll('.reiter [role="tab"]').forEach(function (b) {
    b.addEventListener('click', function () { ansicht = b.getAttribute('data-ansicht'); zeichnen(); });
  });
  $('#suche').addEventListener('input', function (e) { suche[ansicht] = e.target.value; zeichnen(); });
  $('#filter-status').addEventListener('change', function (e) { filter.status = e.target.value; zeichnen(); });
  $('#filter-kunde').addEventListener('change', function (e) { filter.kundeId = e.target.value; zeichnen(); });
  tid('neuer-auftrag').addEventListener('click', function () { auftragFormular(); });
  tid('neuer-kunde').addEventListener('click', function () { kundeFormular(); });
  document.addEventListener('keydown', function (e) {
    var tippt = /^(INPUT|TEXTAREA|SELECT)$/.test((e.target && e.target.tagName) || '');
    if (e.key === '/' && !tippt && !document.querySelector('dialog[open]')) { e.preventDefault(); $('#suche').focus(); }
  });
  window.addEventListener('resize', reiterMarke);

  // Hell/Dunkel
  function themaSetzen(t) {
    if (t) document.documentElement.setAttribute('data-theme', t); else document.documentElement.removeAttribute('data-theme');
  }
  try { themaSetzen(window.localStorage.getItem(THEMA_SCHLUESSEL)); } catch (e) { /* ohne Speicher: Systemeinstellung */ }
  $('#thema').addEventListener('click', function () {
    var dunkelJetzt = document.documentElement.getAttribute('data-theme') === 'dark' ||
      (!document.documentElement.getAttribute('data-theme') && window.matchMedia('(prefers-color-scheme: dark)').matches);
    var neu = dunkelJetzt ? 'light' : 'dark';
    themaSetzen(neu);
    try { window.localStorage.setItem(THEMA_SCHLUESSEL, neu); } catch (e) { /* nur Komfort */ }
  });

  laden();
  zeichnen();
})();
