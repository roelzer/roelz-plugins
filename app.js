'use strict';

/* ================= Daten & Speicherung ================= */

const STORAGE_KEY = 'auftragsbuch.v1';

const STATUS = [
  { key: 'offen', label: 'Offen' },
  { key: 'in_arbeit', label: 'In Arbeit' },
  { key: 'fertig', label: 'Fertig' },
  { key: 'abgerechnet', label: 'Abgerechnet' },
];
const STATUS_LABEL = Object.fromEntries(STATUS.map(s => [s.key, s.label]));

let db = { version: 1, nextNr: 1, kunden: [], auftraege: [] };
let storageOk = true;

function load() {
  let raw;
  try {
    raw = localStorage.getItem(STORAGE_KEY);
  } catch (e) {
    storageOk = false;
    console.error('Kein Zugriff auf localStorage', e);
    return;
  }
  if (!raw) return;
  try {
    db = normalize(JSON.parse(raw));
  } catch (e) {
    // Beschädigte Daten nicht stillschweigend überschreiben: Kopie sichern
    console.error('Gespeicherte Daten unlesbar', e);
    try { localStorage.setItem(STORAGE_KEY + '.defekt.' + Date.now(), raw); } catch { /* egal */ }
    setTimeout(() => alert('Die gespeicherten Daten waren beschädigt und wurden beiseitegelegt. Bitte ggf. eine Sicherung einspielen.'), 0);
  }
}

function save() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(db));
    storageOk = true;
  } catch (e) {
    storageOk = false;
    console.error('Speichern fehlgeschlagen', e);
    toast('Achtung: Speichern im Browser fehlgeschlagen! Bitte „Sichern“ nutzen.', 6000);
  }
}

/** Bringt (auch importierte) Daten in eine gültige Form. */
function normalize(d) {
  if (!d || typeof d !== 'object' || !Array.isArray(d.kunden) || !Array.isArray(d.auftraege)) {
    throw new Error('Ungültiges Datenformat');
  }
  const str = v => (v == null ? '' : String(v));
  const kunden = d.kunden.filter(k => k && k.id).map(k => ({
    id: str(k.id), name: str(k.name), ansprechpartner: str(k.ansprechpartner),
    telefon: str(k.telefon), email: str(k.email), strasse: str(k.strasse),
    plz: str(k.plz), ort: str(k.ort), notiz: str(k.notiz),
    erstellt: str(k.erstellt) || new Date().toISOString(),
  }));
  const kundenIds = new Set(kunden.map(k => k.id));
  let maxNr = 0;
  const auftraege = d.auftraege.filter(a => a && a.id && kundenIds.has(String(a.kundeId))).map(a => {
    const nr = Number.isInteger(a.nr) && a.nr > 0 ? a.nr : 0;
    maxNr = Math.max(maxNr, nr);
    return {
      id: str(a.id), nr, kundeId: str(a.kundeId), titel: str(a.titel),
      beschreibung: str(a.beschreibung), ort: str(a.ort),
      status: STATUS_LABEL[a.status] ? a.status : 'offen',
      datum: str(a.datum), faellig: str(a.faellig),
      betrag: typeof a.betrag === 'number' && isFinite(a.betrag) ? a.betrag : null,
      erstellt: str(a.erstellt) || new Date().toISOString(),
      geaendert: str(a.geaendert) || str(a.erstellt) || new Date().toISOString(),
    };
  });
  // fehlende Nummern nachvergeben
  auftraege.forEach(a => { if (!a.nr) a.nr = ++maxNr; });
  const nextNr = Math.max(Number(d.nextNr) || 1, maxNr + 1);
  return { version: 1, nextNr, kunden, auftraege };
}

const uid = () => (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2));
const kundeById = id => db.kunden.find(k => k.id === id);
const auftraegeVon = kundeId => db.auftraege.filter(a => a.kundeId === kundeId);

/* ================= Hilfsfunktionen ================= */

const $ = sel => document.querySelector(sel);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const eur = new Intl.NumberFormat('de-DE', { style: 'currency', currency: 'EUR' });
const fmtEur = n => (n == null ? '' : eur.format(n));
const fmtDate = iso => {
  if (!iso) return '';
  const [y, m, d] = iso.split('-');
  return d && m && y ? `${d}.${m}.${y}` : iso;
};
const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
};
const nrText = nr => String(nr).padStart(4, '0');

/** "1.234,50" / "1234.5" / "1234,5 €" -> Zahl; leer -> null; ungültig -> NaN */
function parseBetrag(s) {
  s = String(s ?? '').replace(/[€\s]/g, '');
  if (!s) return null;
  if (s.includes(',')) s = s.replace(/\./g, '').replace(',', '.');
  else if (/^\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
  if (!/^-?\d+(\.\d+)?$/.test(s)) return NaN;
  return Math.round(parseFloat(s) * 100) / 100;
}

const norm = s => String(s ?? '').toLocaleLowerCase('de-DE').normalize('NFD').replace(/[̀-ͯ]/g, '');
/** Alle Suchwörter müssen irgendwo vorkommen. */
function matches(haystack, query) {
  const words = norm(query).split(/\s+/).filter(Boolean);
  if (!words.length) return true;
  const h = norm(haystack);
  return words.every(w => h.includes(w));
}

let toastTimer;
function toast(msg, ms = 2500) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), ms);
}

function adresse(k) {
  return [k.strasse, [k.plz, k.ort].filter(Boolean).join(' ')].filter(Boolean).join(', ');
}

/* ================= CSV ================= */

function csvCell(v) {
  let s = v == null ? '' : String(v);
  // Schutz vor Formel-Injektion in Excel/LibreOffice
  if (/^[=+\-@\t\r]/.test(s) && !/^-?\d+([.,]\d+)?$/.test(s)) s = "'" + s;
  return /[";\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

function downloadCsv(filename, header, rows) {
  // Semikolon + BOM: öffnet sich in deutschem Excel direkt korrekt
  const text = '﻿' + [header, ...rows].map(r => r.map(csvCell).join(';')).join('\r\n') + '\r\n';
  download(filename, new Blob([text], { type: 'text/csv;charset=utf-8' }));
}

function download(filename, blob) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

const betragCsv = n => (n == null ? '' : n.toFixed(2).replace('.', ','));

function exportAuftraegeCsv() {
  const list = gefilterteAuftraege();
  if (!list.length) return toast('Keine Aufträge zum Exportieren.');
  const header = ['Nr', 'Titel', 'Kunde', 'Ansprechpartner', 'Telefon', 'E-Mail', 'Einsatzort', 'Status',
    'Datum', 'Fällig bis', 'Betrag netto (EUR)', 'Beschreibung', 'Erstellt', 'Geändert'];
  const rows = list.map(a => {
    const k = kundeById(a.kundeId) || {};
    return [nrText(a.nr), a.titel, k.name, k.ansprechpartner, k.telefon, k.email, a.ort || adresse(k),
      STATUS_LABEL[a.status], fmtDate(a.datum), fmtDate(a.faellig), betragCsv(a.betrag), a.beschreibung,
      fmtDate(a.erstellt.slice(0, 10)), fmtDate(a.geaendert.slice(0, 10))];
  });
  downloadCsv(`auftraege_${today()}.csv`, header, rows);
  toast(`${list.length} Aufträge exportiert.`);
}

function exportKundenCsv() {
  const list = gefilterteKunden();
  if (!list.length) return toast('Keine Kunden zum Exportieren.');
  const header = ['Name', 'Ansprechpartner', 'Telefon', 'E-Mail', 'Straße', 'PLZ', 'Ort', 'Notiz',
    'Aufträge gesamt', 'Aufträge offen/in Arbeit', 'Umsatz netto (EUR)'];
  const rows = list.map(k => {
    const as = auftraegeVon(k.id);
    const aktiv = as.filter(a => a.status === 'offen' || a.status === 'in_arbeit').length;
    const summe = as.reduce((s, a) => s + (a.betrag || 0), 0);
    return [k.name, k.ansprechpartner, k.telefon, k.email, k.strasse, k.plz, k.ort, k.notiz,
      as.length, aktiv, betragCsv(summe)];
  });
  downloadCsv(`kunden_${today()}.csv`, header, rows);
  toast(`${list.length} Kunden exportiert.`);
}

/* ================= Ansicht-Zustand ================= */

const UI_KEY = 'auftragsbuch.ui';
const ui = { view: 'auftraege', aSuche: '', aStatus: '', aKunde: '', kSuche: '', sort: 'nr', desc: true };
try { Object.assign(ui, JSON.parse(localStorage.getItem(UI_KEY) || '{}')); } catch { /* egal */ }
const saveUi = () => { try { localStorage.setItem(UI_KEY, JSON.stringify(ui)); } catch { /* egal */ } };

/* ================= Aufträge ================= */

function gefilterteAuftraege() {
  const list = db.auftraege.filter(a => {
    if (ui.aStatus && a.status !== ui.aStatus) return false;
    if (ui.aKunde && a.kundeId !== ui.aKunde) return false;
    if (!ui.aSuche) return true;
    const k = kundeById(a.kundeId) || {};
    return matches([nrText(a.nr), a.titel, a.beschreibung, a.ort, STATUS_LABEL[a.status],
      k.name, k.ansprechpartner, k.ort, k.strasse, fmtDate(a.datum)].join(' '), ui.aSuche);
  });
  const statusIdx = Object.fromEntries(STATUS.map((s, i) => [s.key, i]));
  const key = {
    nr: a => a.nr,
    titel: a => norm(a.titel),
    kunde: a => norm(kundeById(a.kundeId)?.name),
    datum: a => a.datum || '',
    betrag: a => a.betrag ?? -Infinity,
    status: a => statusIdx[a.status],
  }[ui.sort] || (a => a.nr);
  list.sort((x, y) => {
    const a = key(x), b = key(y);
    const r = a < b ? -1 : a > b ? 1 : x.nr - y.nr;
    return ui.desc ? -r : r;
  });
  return list;
}

function renderAuftraege() {
  // Kundenfilter-Optionen aktualisieren
  const kSel = $('#a-kunde');
  const kunden = [...db.kunden].sort((a, b) => a.name.localeCompare(b.name, 'de'));
  if (ui.aKunde && !kundeById(ui.aKunde)) ui.aKunde = '';
  kSel.innerHTML = '<option value="">Alle Kunden</option>' +
    kunden.map(k => `<option value="${esc(k.id)}">${esc(k.name)}</option>`).join('');
  kSel.value = ui.aKunde;
  $('#a-status').value = ui.aStatus;

  document.querySelectorAll('#view-auftraege th[data-sort]').forEach(th => {
    th.classList.toggle('sorted', th.dataset.sort === ui.sort);
    th.classList.toggle('desc', th.dataset.sort === ui.sort && ui.desc);
  });

  const list = gefilterteAuftraege();
  const heute = today();
  $('#a-liste').innerHTML = list.map(a => {
    const k = kundeById(a.kundeId) || { name: '?' };
    const overdue = a.faellig && a.faellig < heute && (a.status === 'offen' || a.status === 'in_arbeit');
    const opts = STATUS.map(s => `<option value="${s.key}"${s.key === a.status ? ' selected' : ''}>${s.label}</option>`).join('');
    return `<tr data-id="${esc(a.id)}">
      <td class="sub">${nrText(a.nr)}</td>
      <td><button class="link" data-act="edit-auftrag">${esc(a.titel)}</button>
        ${a.ort ? `<div class="sub">${esc(a.ort)}</div>` : ''}
        ${a.faellig ? `<div class="sub ${overdue ? 'overdue' : ''}">fällig ${fmtDate(a.faellig)}${overdue ? ' – überfällig' : ''}</div>` : ''}</td>
      <td>${esc(k.name)}${k.telefon ? `<div class="sub">${esc(k.telefon)}</div>` : ''}</td>
      <td>${fmtDate(a.datum)}</td>
      <td class="num">${fmtEur(a.betrag)}</td>
      <td><select class="status-select st-${a.status}" data-act="status" aria-label="Status von ${esc(a.titel)}">${opts}</select></td>
      <td class="actions-cell"><button class="ghost small" data-act="edit-auftrag">Bearbeiten</button></td>
    </tr>`;
  }).join('');

  const leer = $('#a-leer');
  leer.hidden = list.length > 0;
  if (!db.kunden.length) leer.textContent = 'Noch keine Kunden angelegt. Lege zuerst einen Kunden an – oder direkt einen Auftrag mit neuem Kunden.';
  else if (!db.auftraege.length) leer.textContent = 'Noch keine Aufträge. Mit „+ Neuer Auftrag“ geht’s los.';
  else leer.textContent = 'Keine Aufträge passen zu Suche/Filter.';

  // Zusammenfassung
  const counts = Object.fromEntries(STATUS.map(s => [s.key, 0]));
  let summe = 0;
  list.forEach(a => { counts[a.status]++; summe += a.betrag || 0; });
  $('#a-summary').textContent = db.auftraege.length
    ? `${list.length} von ${db.auftraege.length} Aufträgen · ` +
      STATUS.map(s => `${s.label}: ${counts[s.key]}`).join(' · ') + ` · Summe: ${fmtEur(summe)}`
    : '';
}

/* ================= Kunden ================= */

function gefilterteKunden() {
  return db.kunden
    .filter(k => matches([k.name, k.ansprechpartner, k.telefon, k.email, k.strasse, k.plz, k.ort, k.notiz].join(' '), ui.kSuche))
    .sort((a, b) => a.name.localeCompare(b.name, 'de'));
}

function renderKunden() {
  const list = gefilterteKunden();
  $('#k-liste').innerHTML = list.map(k => {
    const as = auftraegeVon(k.id);
    const aktiv = as.filter(a => a.status === 'offen' || a.status === 'in_arbeit').length;
    return `<tr data-id="${esc(k.id)}">
      <td><button class="link" data-act="edit-kunde">${esc(k.name)}</button>
        ${k.ansprechpartner ? `<div class="sub">${esc(k.ansprechpartner)}</div>` : ''}</td>
      <td>${k.telefon ? `<a href="tel:${esc(k.telefon.replace(/[^\d+]/g, ''))}">${esc(k.telefon)}</a>` : ''}
        ${k.email ? `<div class="sub"><a href="mailto:${esc(k.email)}">${esc(k.email)}</a></div>` : ''}</td>
      <td>${esc(adresse(k))}</td>
      <td class="num">${as.length ? `<button class="link" data-act="zeige-auftraege">${as.length}</button>${aktiv ? `<div class="sub">${aktiv} aktiv</div>` : ''}` : '0'}</td>
      <td class="actions-cell">
        <button class="ghost small" data-act="neuer-auftrag-fuer">+ Auftrag</button>
        <button class="ghost small" data-act="edit-kunde">Bearbeiten</button>
      </td>
    </tr>`;
  }).join('');
  const leer = $('#k-leer');
  leer.hidden = list.length > 0;
  leer.textContent = db.kunden.length ? 'Keine Kunden passen zur Suche.' : 'Noch keine Kunden. Mit „+ Neuer Kunde“ anlegen.';
}

/* ================= Rendering gesamt ================= */

function render() {
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.dataset.view === ui.view));
  $('#view-auftraege').hidden = ui.view !== 'auftraege';
  $('#view-kunden').hidden = ui.view !== 'kunden';
  $('#cnt-auftraege').textContent = db.auftraege.length ? `(${db.auftraege.length})` : '';
  $('#cnt-kunden').textContent = db.kunden.length ? `(${db.kunden.length})` : '';
  renderAuftraege();
  renderKunden();
  saveUi();
}

/* ================= Dialoge ================= */

function showError(form, msg) {
  const p = form.querySelector('.form-error');
  p.textContent = msg || '';
  p.hidden = !msg;
}

// --- Kunde ---
let kundeDialogCallback = null; // wird nach Speichern aufgerufen (z. B. aus Auftrag-Dialog)

function openKunde(id, onSaved) {
  const dlg = $('#dlg-kunde'), f = $('#f-kunde');
  const k = id ? kundeById(id) : null;
  f.reset();
  showError(f);
  for (const el of f.elements) if (el.name) el.value = k ? (k[el.name] ?? '') : '';
  $('#dlg-kunde-titel').textContent = k ? 'Kunde bearbeiten' : 'Neuer Kunde';
  f.querySelector('[data-action=loeschen]').hidden = !k;
  kundeDialogCallback = onSaved || null;
  dlg.showModal();
  f.elements.name.focus();
}

$('#f-kunde').addEventListener('submit', e => {
  e.preventDefault();
  const f = e.target;
  const v = Object.fromEntries(new FormData(f));
  for (const key in v) v[key] = String(v[key]).trim();
  if (!v.name) return showError(f, 'Bitte einen Namen eingeben.');
  if (v.email && !f.elements.email.checkValidity()) return showError(f, 'Die E-Mail-Adresse sieht ungültig aus.');
  const doppelt = db.kunden.find(k => k.id !== v.id && norm(k.name) === norm(v.name) && norm(k.ort) === norm(v.ort));
  if (doppelt && !confirm(`Es gibt schon einen Kunden „${doppelt.name}“${doppelt.ort ? ' in ' + doppelt.ort : ''}. Trotzdem speichern?`)) return;
  let k = v.id ? kundeById(v.id) : null;
  const felder = ['name', 'ansprechpartner', 'telefon', 'email', 'strasse', 'plz', 'ort', 'notiz'];
  if (k) {
    felder.forEach(x => { k[x] = v[x]; });
  } else {
    k = { id: uid(), erstellt: new Date().toISOString() };
    felder.forEach(x => { k[x] = v[x]; });
    db.kunden.push(k);
  }
  save();
  $('#dlg-kunde').close();
  toast(`Kunde „${k.name}“ gespeichert.`);
  const cb = kundeDialogCallback;
  kundeDialogCallback = null;
  render();
  if (cb) cb(k);
});

$('#f-kunde').addEventListener('click', e => {
  const act = e.target.closest('[data-action]')?.dataset.action;
  if (act === 'abbrechen') { kundeDialogCallback = null; $('#dlg-kunde').close(); }
  if (act === 'loeschen') {
    const id = $('#f-kunde').elements.id.value;
    const k = kundeById(id);
    if (!k) return;
    const n = auftraegeVon(id).length;
    const msg = n
      ? `Kunde „${k.name}“ hat ${n} Auftrag/Aufträge. Kunde UND alle zugehörigen Aufträge endgültig löschen?`
      : `Kunde „${k.name}“ endgültig löschen?`;
    if (!confirm(msg)) return;
    db.kunden = db.kunden.filter(x => x.id !== id);
    db.auftraege = db.auftraege.filter(a => a.kundeId !== id);
    save();
    $('#dlg-kunde').close();
    toast('Kunde gelöscht.');
    render();
  }
});

// --- Auftrag ---
function fillKundenSelect(sel, selected) {
  const kunden = [...db.kunden].sort((a, b) => a.name.localeCompare(b.name, 'de'));
  sel.innerHTML = '<option value="">– Kunde wählen –</option>' +
    kunden.map(k => `<option value="${esc(k.id)}">${esc(k.name)}${k.ort ? ' (' + esc(k.ort) + ')' : ''}</option>`).join('');
  sel.value = selected || '';
}

function openAuftrag(id, preset = {}) {
  const dlg = $('#dlg-auftrag'), f = $('#f-auftrag');
  const a = id ? db.auftraege.find(x => x.id === id) : null;
  f.reset();
  showError(f);
  f.elements.status.innerHTML = STATUS.map(s => `<option value="${s.key}">${s.label}</option>`).join('');
  fillKundenSelect(f.elements.kundeId, a ? a.kundeId : (preset.kundeId || ui.aKunde));
  f.elements.id.value = a ? a.id : '';
  f.elements.titel.value = a ? a.titel : '';
  f.elements.beschreibung.value = a ? a.beschreibung : '';
  f.elements.ort.value = a ? a.ort : '';
  f.elements.status.value = a ? a.status : 'offen';
  f.elements.datum.value = a ? a.datum : today();
  f.elements.faellig.value = a ? a.faellig : '';
  f.elements.betrag.value = a && a.betrag != null ? a.betrag.toFixed(2).replace('.', ',') : '';
  $('#dlg-auftrag-titel').textContent = a ? `Auftrag ${nrText(a.nr)} bearbeiten` : 'Neuer Auftrag';
  f.querySelector('[data-action=loeschen]').hidden = !a;
  dlg.showModal();
  (f.elements.kundeId.value ? f.elements.titel : f.elements.kundeId).focus();
}

$('#f-auftrag-neukunde').addEventListener('click', () => {
  const f = $('#f-auftrag');
  // Auftrag-Dialog offen lassen, Kunden-Dialog darüber öffnen
  openKunde(null, k => {
    fillKundenSelect(f.elements.kundeId, k.id);
    f.elements.titel.focus();
  });
});

$('#f-auftrag').addEventListener('submit', e => {
  e.preventDefault();
  const f = e.target;
  const v = Object.fromEntries(new FormData(f));
  for (const key in v) v[key] = String(v[key]).trim();
  if (!v.kundeId || !kundeById(v.kundeId)) return showError(f, 'Bitte einen Kunden wählen.');
  if (!v.titel) return showError(f, 'Bitte einen Titel eingeben.');
  const betrag = parseBetrag(v.betrag);
  if (Number.isNaN(betrag)) return showError(f, 'Betrag bitte als Zahl eingeben, z. B. 1.250,00');
  if (v.datum && v.faellig && v.faellig < v.datum) return showError(f, '„Fällig bis“ liegt vor dem Datum.');
  const now = new Date().toISOString();
  let a = v.id ? db.auftraege.find(x => x.id === v.id) : null;
  const daten = {
    kundeId: v.kundeId, titel: v.titel, beschreibung: v.beschreibung, ort: v.ort,
    status: STATUS_LABEL[v.status] ? v.status : 'offen', datum: v.datum, faellig: v.faellig, betrag, geaendert: now,
  };
  if (a) Object.assign(a, daten);
  else {
    a = { id: uid(), nr: db.nextNr++, erstellt: now, ...daten };
    db.auftraege.push(a);
  }
  save();
  $('#dlg-auftrag').close();
  toast(`Auftrag ${nrText(a.nr)} gespeichert.`);
  render();
});

$('#f-auftrag').addEventListener('click', e => {
  const act = e.target.closest('[data-action]')?.dataset.action;
  if (act === 'abbrechen') $('#dlg-auftrag').close();
  if (act === 'loeschen') {
    const id = $('#f-auftrag').elements.id.value;
    const a = db.auftraege.find(x => x.id === id);
    if (!a || !confirm(`Auftrag ${nrText(a.nr)} „${a.titel}“ endgültig löschen?`)) return;
    db.auftraege = db.auftraege.filter(x => x.id !== id);
    save();
    $('#dlg-auftrag').close();
    toast('Auftrag gelöscht.');
    render();
  }
});

/* ================= Events Hauptansicht ================= */

document.querySelectorAll('.tab').forEach(t => t.addEventListener('click', () => { ui.view = t.dataset.view; render(); }));

$('#a-status').innerHTML += STATUS.map(s => `<option value="${s.key}">${s.label}</option>`).join('');
$('#a-suche').addEventListener('input', e => { ui.aSuche = e.target.value; renderAuftraege(); saveUi(); });
$('#a-status').addEventListener('change', e => { ui.aStatus = e.target.value; renderAuftraege(); saveUi(); });
$('#a-kunde').addEventListener('change', e => { ui.aKunde = e.target.value; renderAuftraege(); saveUi(); });
$('#k-suche').addEventListener('input', e => { ui.kSuche = e.target.value; renderKunden(); saveUi(); });

$('#a-neu').addEventListener('click', () => openAuftrag(null));
$('#k-neu').addEventListener('click', () => openKunde(null));
$('#a-csv').addEventListener('click', exportAuftraegeCsv);
$('#k-csv').addEventListener('click', exportKundenCsv);

document.querySelectorAll('#view-auftraege th[data-sort]').forEach(th => th.addEventListener('click', () => {
  if (ui.sort === th.dataset.sort) ui.desc = !ui.desc;
  else { ui.sort = th.dataset.sort; ui.desc = ['nr', 'datum', 'betrag'].includes(ui.sort); }
  renderAuftraege();
  saveUi();
}));

$('#a-liste').addEventListener('click', e => {
  const btn = e.target.closest('[data-act=edit-auftrag]');
  if (btn) openAuftrag(btn.closest('tr').dataset.id);
});
$('#a-liste').addEventListener('change', e => {
  if (e.target.dataset.act !== 'status') return;
  const a = db.auftraege.find(x => x.id === e.target.closest('tr').dataset.id);
  if (!a) return;
  a.status = e.target.value;
  a.geaendert = new Date().toISOString();
  save();
  toast(`Auftrag ${nrText(a.nr)}: ${STATUS_LABEL[a.status]}`);
  render();
});

$('#k-liste').addEventListener('click', e => {
  const btn = e.target.closest('[data-act]');
  if (!btn) return;
  const id = btn.closest('tr').dataset.id;
  if (btn.dataset.act === 'edit-kunde') openKunde(id);
  if (btn.dataset.act === 'neuer-auftrag-fuer') openAuftrag(null, { kundeId: id });
  if (btn.dataset.act === 'zeige-auftraege') {
    Object.assign(ui, { view: 'auftraege', aKunde: id, aStatus: '', aSuche: '' });
    $('#a-suche').value = '';
    render();
  }
});

/* ================= Sichern / Einspielen ================= */

$('#btn-backup').addEventListener('click', () => {
  download(`auftragsbuch_sicherung_${today()}.json`,
    new Blob([JSON.stringify(db, null, 2)], { type: 'application/json' }));
  toast('Sicherung heruntergeladen.');
});

$('#inp-restore').addEventListener('change', async e => {
  const file = e.target.files[0];
  e.target.value = '';
  if (!file) return;
  try {
    const neu = normalize(JSON.parse(await file.text()));
    if (!confirm(`Sicherung enthält ${neu.kunden.length} Kunden und ${neu.auftraege.length} Aufträge.\n` +
      'Die aktuellen Daten werden dabei ERSETZT. Fortfahren?')) return;
    db = neu;
    save();
    render();
    toast('Sicherung eingespielt.');
  } catch (err) {
    alert('Die Datei konnte nicht eingelesen werden: ' + err.message);
  }
});

// Änderungen aus anderem Tab übernehmen
window.addEventListener('storage', e => {
  if (e.key !== STORAGE_KEY) return;
  load();
  render();
});

/* ================= Start ================= */

load();
$('#a-suche').value = ui.aSuche;
$('#k-suche').value = ui.kSuche;
render();
if (!storageOk) toast('Hinweis: Der Browser erlaubt keine dauerhafte Speicherung. Bitte regelmäßig „Sichern“.', 8000);
