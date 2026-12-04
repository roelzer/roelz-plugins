/*
 * Kernlogik der Auftragsverwaltung – ohne DOM, damit sie in Node testbar ist.
 * Wird im Browser als klassisches Skript geladen (global `Core`), damit die App
 * auch direkt per Doppelklick (file://) funktioniert.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Core = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const STORAGE_KEY = 'handwerk-auftraege-v1';
  const SCHEMA_VERSION = 1;

  const STATUSES = Object.freeze([
    { id: 'offen', label: 'Offen' },
    { id: 'in_arbeit', label: 'In Arbeit' },
    { id: 'fertig', label: 'Fertig' },
    { id: 'abgerechnet', label: 'Abgerechnet' },
  ]);
  const STATUS_IDS = STATUSES.map((s) => s.id);

  const LIMITS = Object.freeze({
    name: 200,
    short: 200,
    long: 5000,
    maxCents: 100000000000, // 1 Mrd. €
  });

  function statusLabel(id) {
    const s = STATUSES.find((x) => x.id === id);
    return s ? s.label : String(id);
  }

  function newId() {
    if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
      return crypto.randomUUID();
    }
    return 'id-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
  }

  /** Text bereinigen: String erzwingen, Steuerzeichen (außer Zeilenumbruch/Tab) entfernen, trimmen, kürzen. */
  function cleanText(value, max, multiline) {
    if (value === null || value === undefined) return '';
    let s = String(value).normalize('NFC');
    s = s.replace(/\r\n?/g, '\n');
    // Steuerzeichen und einsame UTF-16-Surrogate entfernen
    s = s.replace(multiline ? /[\u0000-\u0008\u000B-\u001F\u007F]/g : /[\u0000-\u001F\u007F]/g, multiline ? '' : ' ');
    s = s.replace(/[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF]/g, '');
    s = s.trim();
    if (max && s.length > max) s = truncateGraphemes(s, max).trim();
    return s;
  }

  /** Auf höchstens max UTF-16-Einheiten kürzen, ohne ein sichtbares Zeichen (Emoji-Sequenz, Akzent) zu zerreißen. */
  function truncateGraphemes(s, max) {
    if (typeof Intl !== 'undefined' && typeof Intl.Segmenter === 'function') {
      let out = '';
      for (const { segment } of new Intl.Segmenter('de', { granularity: 'grapheme' }).segment(s)) {
        if (out.length + segment.length > max) break;
        out += segment;
      }
      return out;
    }
    let out = s.slice(0, max);
    if (/[\uD800-\uDBFF]$/.test(out)) out = out.slice(0, -1);
    return out.replace(/[\u200D\uFE0F\u0300-\u036f]+$/, '');
  }

  /**
   * Betrag in deutscher oder internationaler Schreibweise in Cent umwandeln.
   * Leer → null. Ungültig → wirft Error.
   */
  function parseAmount(input) {
    if (input === null || input === undefined) return null;
    let s = String(input)
      .trim()
      .replace(/^(€|EUR)\s*/i, '')
      .replace(/\s*(€|EUR)$/i, '')
      .trim();
    if (s === '') return null;
    if (/\s/.test(s)) {
      // Leerzeichen nur als Tausendertrenner zulassen: „1 234,50“
      if (!/^\d{1,3}([ \u00A0\u202F]\d{3})+([.,]\d*)?$/.test(s)) throw new Error('Betrag ungültig (Leerzeichen an falscher Stelle).');
      s = s.replace(/[ \u00A0\u202F]/g, '');
    }
    if (!/^\d[\d.,]*$/.test(s)) throw new Error('Betrag ungültig (nur Ziffern, Punkt und Komma, nicht negativ).');
    let intPart;
    let frac = '';
    if (s.includes(',')) {
      const parts = s.split(',');
      if (parts.length !== 2) throw new Error('Betrag ungültig (mehrere Kommas).');
      intPart = parts[0];
      frac = parts[1];
      if (intPart.includes('.') && !/^\d{1,3}(\.\d{3})+$/.test(intPart)) {
        throw new Error('Betrag ungültig (Tausenderpunkte falsch gesetzt).');
      }
      intPart = intPart.replace(/\./g, '');
    } else if (s.includes('.')) {
      const parts = s.split('.');
      if (parts.length === 2 && parts[1].length <= 2) {
        intPart = parts[0];
        frac = parts[1];
      } else if (/^\d{1,3}(\.\d{3})+$/.test(s)) {
        intPart = s.replace(/\./g, '');
      } else {
        throw new Error('Betrag ungültig.');
      }
    } else {
      intPart = s;
    }
    if (!/^\d+$/.test(intPart) || !/^\d{0,2}$/.test(frac)) {
      throw new Error('Betrag ungültig (höchstens zwei Nachkommastellen).');
    }
    const stripped = intPart.replace(/^0+(?=\d)/, '');
    if (stripped.length > 12) throw new Error('Betrag zu groß.');
    const cents = Number(stripped) * 100 + Number((frac + '00').slice(0, 2));
    if (!Number.isSafeInteger(cents) || cents > LIMITS.maxCents) throw new Error('Betrag zu groß.');
    return cents;
  }

  function formatAmount(cents) {
    if (cents === null || cents === undefined || !Number.isFinite(cents)) return '';
    const neg = cents < 0;
    const abs = Math.abs(Math.round(cents));
    const euros = Math.floor(abs / 100).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    const c = String(abs % 100).padStart(2, '0');
    return (neg ? '-' : '') + euros + ',' + c;
  }

  /** Nur echte ISO-Zeitstempel (wie von toISOString erzeugt) aus dem Speicher übernehmen. */
  function cleanTimestamp(s) {
    return typeof s === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,3})?Z$/.test(s) && isValidDate(s.slice(0, 10)) ? s : '';
  }

  function isValidDate(s) {
    if (typeof s !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
    const [y, m, d] = s.split('-').map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
  }

  function formatDate(iso) {
    if (!isValidDate(iso)) return '';
    const [y, m, d] = iso.split('-');
    return d + '.' + m + '.' + y;
  }

  /** ISO-Zeitstempel (UTC) → TT.MM.JJJJ in lokaler Zeit. */
  function formatTimestampDate(ts) {
    if (!cleanTimestamp(ts)) return '';
    return formatDate(todayIso(new Date(ts)));
  }

  function todayIso(now) {
    const d = now || new Date();
    const p = (n) => String(n).padStart(2, '0');
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
  }

  // ---------- Validierung ----------

  function validateCustomer(input) {
    const c = {
      name: cleanText(input && input.name, LIMITS.name),
      phone: cleanText(input && input.phone, LIMITS.short),
      email: cleanText(input && input.email, LIMITS.short),
      address: cleanText(input && input.address, LIMITS.long, true),
      note: cleanText(input && input.note, LIMITS.long, true),
    };
    const errors = [];
    if (!c.name) errors.push('Name ist ein Pflichtfeld.');
    if (c.email && !/^[^\s@]+@[^\s@]+$/.test(c.email)) errors.push('E-Mail-Adresse ist ungültig.');
    return { value: c, errors };
  }

  function validateOrder(input, customers) {
    const errors = [];
    const o = {
      customerId: String((input && input.customerId) || ''),
      title: cleanText(input && input.title, LIMITS.short),
      description: cleanText(input && input.description, LIMITS.long, true),
      status: String((input && input.status) || 'offen'),
      date: String((input && input.date) || '').trim(),
      amountCents: null,
    };
    if (!o.title) errors.push('Titel ist ein Pflichtfeld.');
    if (!customers.some((c) => c.id === o.customerId)) errors.push('Bitte einen gültigen Kunden wählen.');
    if (!STATUS_IDS.includes(o.status)) errors.push('Ungültiger Status.');
    if (o.date && !isValidDate(o.date)) errors.push('Datum ist ungültig.');
    try {
      o.amountCents = parseAmount(input && input.amount);
    } catch (e) {
      errors.push(e.message);
    }
    return { value: o, errors };
  }

  // ---------- Zustand ----------

  function emptyState() {
    return { version: SCHEMA_VERSION, customers: [], orders: [] };
  }

  /** Gespeicherte Daten robust einlesen. Unbrauchbare Einträge werden verworfen statt die App zu sprengen. */
  function normalizeState(raw) {
    return inspectState(raw).state;
  }

  /**
   * Wie normalizeState, meldet aber zusätzlich, ob dabei etwas verworfen oder repariert wurde.
   * problems leer ⇔ Daten wurden 1:1 übernommen.
   */
  function inspectState(raw) {
    const state = emptyState();
    const problems = [];
    if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
      problems.push('unbekanntes Format');
      return { state, problems };
    }
    if (raw.version !== undefined && raw.version !== SCHEMA_VERSION) problems.push('Datenversion ' + String(raw.version).slice(0, 20) + ' wird nicht unterstützt');
    for (const k of ['customers', 'orders']) {
      if (raw[k] !== undefined && !Array.isArray(raw[k])) problems.push('Liste „' + k + '“ unlesbar');
    }
    let dropped = 0;
    let repaired = 0;
    const seen = new Set();
    for (const c of Array.isArray(raw.customers) ? raw.customers : []) {
      if (!c || typeof c !== 'object' || typeof c.id !== 'string' || !c.id || seen.has(c.id)) {
        dropped++;
        continue;
      }
      const { value } = validateCustomer(c);
      if (!value.name) {
        dropped++;
        continue;
      }
      seen.add(c.id);
      state.customers.push({ id: c.id, ...value, createdAt: cleanTimestamp(c.createdAt) });
    }
    const seenO = new Set();
    for (const o of Array.isArray(raw.orders) ? raw.orders : []) {
      if (!o || typeof o !== 'object' || typeof o.id !== 'string' || !o.id || seenO.has(o.id) || !seen.has(o.customerId)) {
        dropped++;
        continue;
      }
      const cents = Number.isSafeInteger(o.amountCents) && o.amountCents >= 0 && o.amountCents <= LIMITS.maxCents ? o.amountCents : null;
      const order = {
        id: o.id,
        customerId: o.customerId,
        title: cleanText(o.title, LIMITS.short),
        description: cleanText(o.description, LIMITS.long, true),
        status: STATUS_IDS.includes(o.status) ? o.status : 'offen',
        date: isValidDate(o.date) ? o.date : '',
        amountCents: cents,
        createdAt: cleanTimestamp(o.createdAt),
        updatedAt: cleanTimestamp(o.updatedAt),
      };
      if (!order.title) {
        dropped++;
        continue;
      }
      if (
        order.status !== o.status ||
        order.amountCents !== (o.amountCents === undefined ? null : o.amountCents) ||
        order.date !== (o.date === undefined ? '' : o.date)
      ) {
        repaired++;
      }
      seenO.add(o.id);
      state.orders.push(order);
    }
    if (dropped) problems.push(dropped + ' unlesbare(r) Eintrag/Einträge verworfen');
    if (repaired) problems.push(repaired + ' Auftrag/Aufträge mit ungültigen Werten repariert');
    return { state, problems };
  }

  /**
   * Speicher-Adapter um localStorage (oder ein Ersatzobjekt in Tests).
   * load() liefert { state, warning, readOnly, rawBackup }.
   * Kaputte oder unverständliche Daten werden vor dem ersten Überschreiben gesichert. Gelingt die Sicherung
   * nicht (z. B. Speicher voll), geht die App in den Nur-Lese-Modus: save() verweigert dann, damit die
   * Originaldaten nicht verloren gehen.
   */
  function createStorage(backend, key) {
    key = key || STORAGE_KEY;
    let readOnly = false;
    function backup(text, reason, state) {
      const backupKey = key + '-defekt-' + Date.now();
      try {
        backend.setItem(backupKey, text);
        if (backend.getItem(backupKey) !== text) throw new Error('Sicherung unvollständig');
      } catch (e) {
        readOnly = true;
        return {
          state,
          readOnly: true,
          rawBackup: text,
          warning:
            'Gespeicherte Daten sind ' + reason + '. Eine Sicherung war nicht möglich (Speicher voll?). ' +
            'Die App ist im Nur-Lese-Modus und überschreibt nichts. Bitte „Rohdaten herunterladen“ und Hilfe holen.',
        };
      }
      return {
        state,
        readOnly: false,
        rawBackup: text,
        warning: 'Gespeicherte Daten sind ' + reason + '. Der Originalinhalt wurde unter „' + backupKey + '“ im Browser gesichert.',
      };
    }
    return {
      load() {
        readOnly = false;
        let text;
        try {
          text = backend.getItem(key);
        } catch (e) {
          return { state: emptyState(), readOnly: false, warning: 'Speicher nicht verfügbar – Daten werden nicht dauerhaft gesichert.' };
        }
        if (text === null || text === undefined || text === '') return { state: emptyState(), readOnly: false, warning: null };
        let parsed;
        try {
          parsed = JSON.parse(text);
        } catch (e) {
          return backup(text, 'beschädigt (kein gültiges JSON); die App startet leer', emptyState());
        }
        const { state, problems } = inspectState(parsed);
        if (problems.length) return backup(text, 'unvollständig lesbar (' + problems.join('; ') + ')', state);
        return { state, readOnly: false, warning: null };
      },
      save(state) {
        if (readOnly) return { ok: false, error: 'Nur-Lese-Modus: Änderungen werden nicht gespeichert, um die alten Daten zu schützen.' };
        try {
          backend.setItem(key, JSON.stringify(state));
          return { ok: true };
        } catch (e) {
          return { ok: false, error: 'Speichern fehlgeschlagen (Speicher voll oder gesperrt). Bitte CSV exportieren.' };
        }
      },
      isReadOnly: () => readOnly,
    };
  }

  // ---------- Operationen (reine Funktionen, liefern neuen Zustand) ----------

  function addCustomer(state, input, now) {
    const { value, errors } = validateCustomer(input);
    if (errors.length) return { state, errors };
    const customer = { id: newId(), ...value, createdAt: (now || new Date()).toISOString() };
    return { state: { ...state, customers: [...state.customers, customer] }, errors: [], item: customer };
  }

  const CONFLICT = 'Dieser Datensatz wurde inzwischen in einem anderen Fenster geändert. Bitte Dialog schließen und erneut bearbeiten.';
  const sameRecord = (a, b) => JSON.stringify(a) === JSON.stringify(b);

  /** expected: der Stand des Datensatzes beim Öffnen des Dialogs. Weicht der aktuelle ab → Konflikt statt Überschreiben. */
  function updateCustomer(state, id, input, expected) {
    const existing = state.customers.find((c) => c.id === id);
    if (!existing) return { state, errors: ['Kunde nicht gefunden (evtl. in anderem Fenster gelöscht).'] };
    if (expected && !sameRecord(existing, expected)) return { state, errors: [CONFLICT], conflict: true };
    const { value, errors } = validateCustomer(input);
    if (errors.length) return { state, errors };
    const updated = { ...existing, ...value };
    return { state: { ...state, customers: state.customers.map((c) => (c.id === id ? updated : c)) }, errors: [], item: updated };
  }

  function deleteCustomer(state, id) {
    if (!state.customers.some((c) => c.id === id)) return { state, errors: ['Kunde nicht gefunden.'] };
    const count = state.orders.filter((o) => o.customerId === id).length;
    if (count > 0) {
      return { state, errors: ['Kunde hat noch ' + count + ' Auftrag/Aufträge und kann nicht gelöscht werden.'] };
    }
    return { state: { ...state, customers: state.customers.filter((c) => c.id !== id) }, errors: [] };
  }

  function addOrder(state, input, now) {
    const { value, errors } = validateOrder(input, state.customers);
    if (errors.length) return { state, errors };
    const ts = (now || new Date()).toISOString();
    const order = { id: newId(), ...value, createdAt: ts, updatedAt: ts };
    return { state: { ...state, orders: [...state.orders, order] }, errors: [], item: order };
  }

  function updateOrder(state, id, input, now, expected) {
    const existing = state.orders.find((o) => o.id === id);
    if (!existing) return { state, errors: ['Auftrag nicht gefunden (evtl. in anderem Fenster gelöscht).'] };
    if (expected && !sameRecord(existing, expected)) return { state, errors: [CONFLICT], conflict: true };
    const { value, errors } = validateOrder(input, state.customers);
    if (errors.length) return { state, errors };
    const updated = { ...existing, ...value, updatedAt: (now || new Date()).toISOString() };
    return { state: { ...state, orders: state.orders.map((o) => (o.id === id ? updated : o)) }, errors: [], item: updated };
  }

  function setOrderStatus(state, id, status, now) {
    const existing = state.orders.find((o) => o.id === id);
    if (!existing) return { state, errors: ['Auftrag nicht gefunden.'] };
    if (!STATUS_IDS.includes(status)) return { state, errors: ['Ungültiger Status.'] };
    const updated = { ...existing, status, updatedAt: (now || new Date()).toISOString() };
    return { state: { ...state, orders: state.orders.map((o) => (o.id === id ? updated : o)) }, errors: [], item: updated };
  }

  function deleteOrder(state, id) {
    if (!state.orders.some((o) => o.id === id)) return { state, errors: ['Auftrag nicht gefunden.'] };
    return { state: { ...state, orders: state.orders.filter((o) => o.id !== id) }, errors: [] };
  }

  // ---------- Suche & Filter ----------

  /** Für die Suche: Kleinbuchstaben, Akzente entfernen, ß → ss. „Müller“ findet „mueller“ nicht, aber „muller“ und „MÜLLER“. */
  function fold(s) {
    return String(s || '')
      .normalize('NFKD')
      .replace(/[̀-ͯ]/g, '')
      .toLowerCase()
      .replace(/ß/g, 'ss');
  }

  function filterOrders(state, opts) {
    opts = opts || {};
    const terms = fold(opts.query || '').split(/\s+/).filter(Boolean);
    const byId = new Map(state.customers.map((c) => [c.id, c]));
    return state.orders
      .filter((o) => {
        if (opts.status && opts.status !== 'alle' && o.status !== opts.status) return false;
        if (opts.customerId && o.customerId !== opts.customerId) return false;
        if (!terms.length) return true;
        const c = byId.get(o.customerId) || {};
        const hay = fold([o.title, o.description, c.name, c.address, c.phone, c.email, statusLabel(o.status)].join(' \n '));
        return terms.every((t) => hay.includes(t));
      })
      .sort((a, b) => (b.date || b.createdAt || '').localeCompare(a.date || a.createdAt || '') || a.title.localeCompare(b.title, 'de'));
  }

  function filterCustomers(state, query) {
    const terms = fold(query || '').split(/\s+/).filter(Boolean);
    return state.customers
      .filter((c) => {
        if (!terms.length) return true;
        const hay = fold([c.name, c.address, c.phone, c.email, c.note].join(' \n '));
        return terms.every((t) => hay.includes(t));
      })
      .sort((a, b) => a.name.localeCompare(b.name, 'de'));
  }

  function countByStatus(state) {
    const counts = Object.fromEntries(STATUS_IDS.map((s) => [s, 0]));
    for (const o of state.orders) counts[o.status] = (counts[o.status] || 0) + 1;
    return counts;
  }

  // ---------- CSV ----------

  /**
   * Ein CSV-Feld absichern:
   * - Formel-Injection: Jede Zeile des Werts, die mit = + - @ Tab oder CR (auch Vollbreit-Varianten)
   *   beginnt, bekommt ein ' vorangestellt (OWASP-Empfehlung) – auch nach eingebetteten Zeilenumbrüchen.
   * - Jedes Feld wird in "…" gesetzt, " verdoppelt. Dadurch bleiben Komma, Tab und Zeilenumbrüche auch dann
   *   im Feld, wenn das Programm die Datei mit einem anderen Trenner (Komma, Tab) einliest.
   */
  const FORMULA_START = /(^|[\r\n])([=+\-@\t\uFF1D\uFF0B\uFF0D\uFF20])/g;
  function csvField(value) {
    let s = value === null || value === undefined ? '' : String(value);
    s = s.replace(FORMULA_START, "$1'$2");
    return '"' + s.replace(/"/g, '""') + '"';
  }

  /**
   * CSV für Excel (deutsch): Semikolon als Trenner, CRLF, UTF-8 mit BOM, damit Umlaute korrekt erscheinen.
   * Beträge als Text mit Dezimalkomma, Datum als TT.MM.JJJJ.
   */
  function ordersToCsv(state, orders, opts) {
    const sep = (opts && opts.separator) || ';';
    const byId = new Map(state.customers.map((c) => [c.id, c]));
    const header = ['Auftrag', 'Kunde', 'Telefon', 'E-Mail', 'Adresse', 'Status', 'Datum', 'Betrag (EUR)', 'Beschreibung', 'Angelegt', 'Geändert'];
    const rows = [header];
    for (const o of orders) {
      const c = byId.get(o.customerId) || {};
      rows.push([
        o.title,
        c.name || '',
        c.phone || '',
        c.email || '',
        c.address || '',
        statusLabel(o.status),
        formatDate(o.date),
        formatAmount(o.amountCents),
        o.description,
        formatTimestampDate(o.createdAt),
        formatTimestampDate(o.updatedAt),
      ]);
    }
    return '﻿' + rows.map((r) => r.map((v) => csvField(v)).join(sep)).join('\r\n') + '\r\n';
  }

  function customersToCsv(customers, opts) {
    const sep = (opts && opts.separator) || ';';
    const rows = [['Name', 'Telefon', 'E-Mail', 'Adresse', 'Notiz']];
    for (const c of customers) rows.push([c.name, c.phone, c.email, c.address, c.note]);
    return '﻿' + rows.map((r) => r.map((v) => csvField(v)).join(sep)).join('\r\n') + '\r\n';
  }

  /** Dateiname ohne Pfad- oder Sonderzeichen. */
  function exportFileName(prefix, now) {
    const safe = String(prefix || 'export').replace(/[^A-Za-z0-9_-]/g, '_').slice(0, 50) || 'export';
    return safe + '_' + todayIso(now) + '.csv';
  }

  return {
    STORAGE_KEY,
    STATUSES,
    STATUS_IDS,
    LIMITS,
    statusLabel,
    cleanText,
    parseAmount,
    formatAmount,
    isValidDate,
    cleanTimestamp,
    formatDate,
    todayIso,
    validateCustomer,
    validateOrder,
    emptyState,
    normalizeState,
    inspectState,
    truncateGraphemes,
    formatTimestampDate,
    createStorage,
    addCustomer,
    updateCustomer,
    deleteCustomer,
    addOrder,
    updateOrder,
    setOrderStatus,
    deleteOrder,
    fold,
    filterOrders,
    filterCustomers,
    countByStatus,
    csvField,
    ordersToCsv,
    customersToCsv,
    exportFileName,
  };
});
