/* Oberfläche. Alle Benutzerdaten werden ausschließlich über textContent / value ins DOM geschrieben (kein innerHTML). */
(function () {
  'use strict';
  const C = window.Core;

  let storageBackend = null;
  try {
    storageBackend = window.localStorage;
  } catch (e) {
    storageBackend = null;
  }
  const memoryBackend = (() => {
    const m = new Map();
    return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)) };
  })();
  const storage = C.createStorage(storageBackend || memoryBackend);

  const loaded = storage.load();
  let state = loaded.state;
  const ui = { view: 'orders', orderQuery: '', orderStatus: 'alle', orderCustomer: '', customerQuery: '' };

  const $ = (sel) => document.querySelector(sel);
  const MAX_ROWS = 500;
  function debounce(fn, ms) {
    let t = null;
    return (...args) => {
      clearTimeout(t);
      t = setTimeout(() => fn(...args), ms);
    };
  }
  function el(tag, props, children) {
    const n = document.createElement(tag);
    if (props) {
      for (const [k, v] of Object.entries(props)) {
        if (k === 'text') n.textContent = v;
        else if (k === 'class') n.className = v;
        else if (k === 'dataset') Object.assign(n.dataset, v);
        else n.setAttribute(k, v);
      }
    }
    for (const ch of children || []) if (ch) n.append(ch);
    return n;
  }

  let noticeTimer = null;
  function notice(msg, kind, action) {
    const n = $('#notice');
    n.replaceChildren(document.createTextNode(msg));
    if (action) {
      const b = el('button', { type: 'button', class: 'secondary notice-action', text: action.label });
      b.addEventListener('click', action.run);
      n.append(' ', b);
    }
    n.className = 'notice ' + (kind || 'info');
    n.hidden = false;
    clearTimeout(noticeTimer);
    if (kind !== 'error') noticeTimer = setTimeout(() => (n.hidden = true), 4000);
  }

  function showLoadWarning(result) {
    if (!result.warning) return;
    const action = result.rawBackup
      ? { label: 'Rohdaten herunterladen', run: () => download(result.rawBackup, C.exportFileName('auftragsbuch_rohdaten').replace(/\.csv$/, '.json'), 'application/json') }
      : null;
    notice(result.warning, 'error', action);
  }

  function commit(result, okMsg) {
    if (result.errors && result.errors.length) return result.errors;
    state = result.state;
    const saved = storage.save(state);
    if (!saved.ok) notice(saved.error, 'error');
    else if (!storageBackend) notice('Hinweis: Browser-Speicher nicht verfügbar, Daten gehen beim Schließen verloren.', 'error');
    else if (okMsg) notice(okMsg, 'info');
    render();
    return [];
  }

  // ---------- Auswahllisten ----------

  function fillStatusOptions(select, withAll) {
    select.replaceChildren();
    if (withAll) select.append(el('option', { value: 'alle', text: 'Alle Status' }));
    for (const s of C.STATUSES) select.append(el('option', { value: s.id, text: s.label }));
  }

  function fillCustomerOptions(select, firstLabel) {
    const current = select.value;
    select.replaceChildren(el('option', { value: '', text: firstLabel }));
    for (const c of C.filterCustomers(state, '')) select.append(el('option', { value: c.id, text: c.name }));
    if ([...select.options].some((o) => o.value === current)) select.value = current;
  }

  // ---------- Rendern ----------

  function render() {
    $('#view-orders').hidden = ui.view !== 'orders';
    $('#view-customers').hidden = ui.view !== 'customers';
    document.querySelectorAll('.tabs [role=tab]').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.view === ui.view)));
    renderOrders();
    renderCustomers();
  }

  function currentOrders() {
    return C.filterOrders(state, { query: ui.orderQuery, status: ui.orderStatus, customerId: ui.orderCustomer });
  }

  function renderOrders() {
    fillCustomerOptions($('#order-customer-filter'), 'Alle Kunden');
    if (ui.orderCustomer && !state.customers.some((c) => c.id === ui.orderCustomer)) ui.orderCustomer = '';
    $('#order-customer-filter').value = ui.orderCustomer;

    const counts = C.countByStatus(state);
    const summary = $('#status-summary');
    summary.replaceChildren(
      ...C.STATUSES.map((s) =>
        el('button', { type: 'button', class: 'chip status-' + s.id + (ui.orderStatus === s.id ? ' active' : ''), dataset: { status: s.id }, 'aria-pressed': String(ui.orderStatus === s.id) }, [
          document.createTextNode(s.label + ' '),
          el('strong', { text: String(counts[s.id] || 0) }),
        ])
      )
    );

    const list = currentOrders();
    const byId = new Map(state.customers.map((c) => [c.id, c]));
    const tbody = $('#order-table tbody');
    const more = $('#order-more');
    more.hidden = list.length <= MAX_ROWS;
    more.textContent = 'Es werden die ersten ' + MAX_ROWS + ' von ' + list.length + ' Aufträgen angezeigt. Suche oder Filter verfeinern. Der CSV-Export enthält alle ' + list.length + '.';
    tbody.replaceChildren(
      ...list.slice(0, MAX_ROWS).map((o) => {
        const c = byId.get(o.customerId);
        const statusSel = el('select', { class: 'status-select status-' + o.status, 'aria-label': 'Status von ' + o.title, dataset: { action: 'status', id: o.id } });
        fillStatusOptions(statusSel, false);
        statusSel.value = o.status;
        const titleCell = el('td', null, [el('div', { class: 'title', text: o.title })]);
        if (o.description) titleCell.append(el('div', { class: 'desc', text: o.description }));
        return el('tr', null, [
          el('td', { text: C.formatDate(o.date) || '–' }),
          titleCell,
          el('td', { text: c ? c.name : '?' }),
          el('td', { class: 'num', text: C.formatAmount(o.amountCents) || '–' }),
          el('td', null, [statusSel]),
          el('td', { class: 'row-actions' }, [
            el('button', { type: 'button', class: 'link', text: 'Bearbeiten', dataset: { action: 'edit-order', id: o.id } }),
            el('button', { type: 'button', class: 'link danger', text: 'Löschen', dataset: { action: 'delete-order', id: o.id } }),
          ]),
        ]);
      })
    );
    const empty = $('#order-empty');
    if (!state.customers.length) {
      empty.textContent = 'Noch keine Kunden angelegt. Legen Sie zuerst unter „Kunden“ einen Kunden an.';
      empty.hidden = false;
    } else if (!state.orders.length) {
      empty.textContent = 'Noch keine Aufträge. Mit „+ Neuer Auftrag“ anlegen.';
      empty.hidden = false;
    } else if (!list.length) {
      empty.textContent = 'Keine Aufträge passen zu Suche/Filter.';
      empty.hidden = false;
    } else empty.hidden = true;
    $('#order-table').hidden = !list.length;
  }

  function renderCustomers() {
    const list = C.filterCustomers(state, ui.customerQuery);
    const moreC = $('#customer-more');
    moreC.hidden = list.length <= MAX_ROWS;
    moreC.textContent = 'Es werden die ersten ' + MAX_ROWS + ' von ' + list.length + ' Kunden angezeigt. Suche verfeinern.';
    const counts = new Map();
    for (const o of state.orders) counts.set(o.customerId, (counts.get(o.customerId) || 0) + 1);
    $('#customer-table tbody').replaceChildren(
      ...list.slice(0, MAX_ROWS).map((c) =>
        el('tr', null, [
          el('td', { class: 'title', text: c.name }),
          el('td', { text: c.phone || '–' }),
          el('td', { text: c.email || '–' }),
          el('td', { class: 'pre', text: c.address || '–' }),
          el('td', { class: 'num' }, [
            el('button', { type: 'button', class: 'link', text: String(counts.get(c.id) || 0), title: 'Aufträge dieses Kunden zeigen', dataset: { action: 'show-orders', id: c.id } }),
          ]),
          el('td', { class: 'row-actions' }, [
            el('button', { type: 'button', class: 'link', text: '+ Auftrag', dataset: { action: 'new-order-for', id: c.id } }),
            el('button', { type: 'button', class: 'link', text: 'Bearbeiten', dataset: { action: 'edit-customer', id: c.id } }),
            el('button', { type: 'button', class: 'link danger', text: 'Löschen', dataset: { action: 'delete-customer', id: c.id } }),
          ]),
        ])
      )
    );
    const empty = $('#customer-empty');
    if (!state.customers.length) {
      empty.textContent = 'Noch keine Kunden. Mit „+ Neuer Kunde“ anlegen.';
      empty.hidden = false;
    } else if (!list.length) {
      empty.textContent = 'Keine Kunden passen zur Suche.';
      empty.hidden = false;
    } else empty.hidden = true;
    $('#customer-table').hidden = !list.length;
  }

  // ---------- Dialoge ----------

  function showErrors(form, errors) {
    const ul = form.querySelector('.errors');
    ul.replaceChildren(...errors.map((e) => el('li', { text: e })));
  }

  function openDialog(dlg) {
    if (typeof dlg.showModal === 'function') dlg.showModal();
    else dlg.setAttribute('open', '');
  }
  function closeDialog(dlg) {
    if (typeof dlg.close === 'function') dlg.close();
    else dlg.removeAttribute('open');
  }

  let editingCustomerId = null;
  let editingCustomerSnapshot = null;
  function openCustomerDialog(id) {
    const form = $('#customer-form');
    form.reset();
    showErrors(form, []);
    editingCustomerId = id || null;
    const c = id ? state.customers.find((x) => x.id === id) : null;
    editingCustomerSnapshot = c;
    $('#customer-dialog-title').textContent = c ? 'Kunde bearbeiten' : 'Neuer Kunde';
    if (c) for (const f of ['name', 'phone', 'email', 'address', 'note']) form.elements[f].value = c[f] || '';
    openDialog($('#customer-dialog'));
    form.elements.name.focus();
  }

  let editingOrderId = null;
  let editingOrderSnapshot = null;
  function openOrderDialog(id, presetCustomerId) {
    if (!state.customers.length) {
      notice('Bitte zuerst einen Kunden anlegen.', 'error');
      ui.view = 'customers';
      render();
      return;
    }
    const form = $('#order-form');
    form.reset();
    showErrors(form, []);
    fillCustomerOptions(form.elements.customerId, '– Kunde wählen –');
    fillStatusOptions(form.elements.status, false);
    editingOrderId = id || null;
    const o = id ? state.orders.find((x) => x.id === id) : null;
    editingOrderSnapshot = o;
    $('#order-dialog-title').textContent = o ? 'Auftrag bearbeiten' : 'Neuer Auftrag';
    if (o) {
      form.elements.customerId.value = o.customerId;
      form.elements.title.value = o.title;
      form.elements.description.value = o.description;
      form.elements.status.value = o.status;
      form.elements.date.value = o.date;
      form.elements.amount.value = C.formatAmount(o.amountCents);
    } else {
      form.elements.customerId.value = presetCustomerId || ui.orderCustomer || '';
      form.elements.status.value = 'offen';
      form.elements.date.value = C.todayIso();
    }
    openDialog($('#order-dialog'));
    (form.elements.customerId.value ? form.elements.title : form.elements.customerId).focus();
  }

  function formData(form, fields) {
    const o = {};
    for (const f of fields) o[f] = form.elements[f].value;
    return o;
  }

  $('#customer-form').addEventListener('submit', (ev) => {
    ev.preventDefault();
    const form = ev.currentTarget;
    const data = formData(form, ['name', 'phone', 'email', 'address', 'note']);
    const result = editingCustomerId ? C.updateCustomer(state, editingCustomerId, data, editingCustomerSnapshot) : C.addCustomer(state, data);
    const errors = commit(result, editingCustomerId ? 'Kunde gespeichert.' : 'Kunde angelegt.');
    if (errors.length) return showErrors(form, errors);
    closeDialog($('#customer-dialog'));
  });

  $('#order-form').addEventListener('submit', (ev) => {
    ev.preventDefault();
    const form = ev.currentTarget;
    const data = formData(form, ['customerId', 'title', 'description', 'status', 'date', 'amount']);
    // Browser liefert bei ungültiger Datumseingabe '' – das wäre sonst stilles Löschen des Datums.
    if (form.elements.date.validity && form.elements.date.validity.badInput) return showErrors(form, ['Datum ist ungültig.']);
    const result = editingOrderId ? C.updateOrder(state, editingOrderId, data, undefined, editingOrderSnapshot) : C.addOrder(state, data);
    const errors = commit(result, editingOrderId ? 'Auftrag gespeichert.' : 'Auftrag angelegt.');
    if (errors.length) return showErrors(form, errors);
    closeDialog($('#order-dialog'));
  });

  document.querySelectorAll('dialog [data-close]').forEach((b) => b.addEventListener('click', () => closeDialog(b.closest('dialog'))));

  // ---------- Export ----------

  function download(text, filename, type) {
    const blob = new Blob([text], { type: (type || 'text/csv') + ';charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = el('a', { href: url, download: filename });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  $('#order-export').addEventListener('click', () => {
    const list = currentOrders();
    if (!list.length) return notice('Keine Aufträge zum Exportieren.', 'error');
    download(C.ordersToCsv(state, list), C.exportFileName('auftraege'));
    notice(list.length + ' Auftrag/Aufträge exportiert.', 'info');
  });
  $('#customer-export').addEventListener('click', () => {
    const list = C.filterCustomers(state, ui.customerQuery);
    if (!list.length) return notice('Keine Kunden zum Exportieren.', 'error');
    download(C.customersToCsv(list), C.exportFileName('kunden'));
    notice(list.length + ' Kunde(n) exportiert.', 'info');
  });

  // ---------- Ereignisse ----------

  document.querySelectorAll('.tabs [role=tab]').forEach((b) =>
    b.addEventListener('click', () => {
      ui.view = b.dataset.view;
      render();
    })
  );

  fillStatusOptions($('#order-status-filter'), true);
  $('#order-search').addEventListener(
    'input',
    debounce((e) => {
      ui.orderQuery = e.target.value;
      renderOrders();
    }, 150)
  );
  $('#order-status-filter').addEventListener('change', (e) => {
    ui.orderStatus = e.target.value;
    renderOrders();
  });
  $('#order-customer-filter').addEventListener('change', (e) => {
    ui.orderCustomer = e.target.value;
    renderOrders();
  });
  $('#customer-search').addEventListener(
    'input',
    debounce((e) => {
      ui.customerQuery = e.target.value;
      renderCustomers();
    }, 150)
  );
  $('#order-new').addEventListener('click', () => openOrderDialog(null));
  $('#customer-new').addEventListener('click', () => openCustomerDialog(null));

  $('#status-summary').addEventListener('click', (e) => {
    const b = e.target.closest('[data-status]');
    if (!b) return;
    ui.orderStatus = ui.orderStatus === b.dataset.status ? 'alle' : b.dataset.status;
    $('#order-status-filter').value = ui.orderStatus;
    renderOrders();
  });

  document.addEventListener('change', (e) => {
    const t = e.target;
    if (t.dataset && t.dataset.action === 'status') {
      commit(C.setOrderStatus(state, t.dataset.id, t.value), 'Status geändert: ' + C.statusLabel(t.value));
    }
  });

  document.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-action]');
    if (!b) return;
    const id = b.dataset.id;
    switch (b.dataset.action) {
      case 'edit-order':
        return openOrderDialog(id);
      case 'delete-order': {
        const o = state.orders.find((x) => x.id === id);
        if (o && window.confirm('Auftrag „' + o.title + '“ wirklich löschen?')) commit(C.deleteOrder(state, id), 'Auftrag gelöscht.');
        return;
      }
      case 'edit-customer':
        return openCustomerDialog(id);
      case 'delete-customer': {
        const c = state.customers.find((x) => x.id === id);
        if (!c) return;
        const r = C.deleteCustomer(state, id);
        if (r.errors.length) return notice(r.errors[0], 'error');
        if (window.confirm('Kunde „' + c.name + '“ wirklich löschen?')) commit(r, 'Kunde gelöscht.');
        return;
      }
      case 'show-orders':
        ui.view = 'orders';
        ui.orderCustomer = id;
        return render();
      case 'new-order-for':
        return openOrderDialog(null, id);
    }
  });

  // Änderungen aus einem anderen Tab übernehmen, statt sie später zu überschreiben.
  window.addEventListener('storage', (e) => {
    if (e.key !== C.STORAGE_KEY) return;
    const r = storage.load();
    state = r.state;
    render();
    if (r.warning) showLoadWarning(r);
    else notice('Daten wurden in einem anderen Fenster geändert und neu geladen.', 'info');
  });

  if (loaded.warning) showLoadWarning(loaded);
  else if (!storageBackend) notice('Browser-Speicher nicht verfügbar – Daten gehen beim Schließen verloren.', 'error');
  render();
})();
