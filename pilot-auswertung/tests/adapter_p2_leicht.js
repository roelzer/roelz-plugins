// Adapter für scharf_p2.js, Arm "p2-leicht" (kein Sichern/Einspielen vorhanden).
const fs = require('fs');
module.exports = {
  url: 'file:///work/app/index.html', key: 'handwerk-auftraege-v1',
  async kunde(p, name) { await p.click('#tab-customers'); await p.click('#customer-new'); await p.fill('#customer-form [name=name]', name); await p.click('#customer-form button[type=submit]'); await p.waitForTimeout(150); await p.click('#tab-orders'); },
  async auftrag(p, titel, betrag) {
    await p.click('#tab-orders'); await p.click('#order-new');
    const v = await p.$$eval('#order-form [name=customerId] option', os => os.filter(o => o.value)[0].value); await p.selectOption('#order-form [name=customerId]', v);
    await p.fill('#order-form [name=title]', titel); if (betrag) await p.fill('#order-form [name=amount]', betrag);
    await p.click('#order-form button[type=submit]'); await p.waitForTimeout(150);
  },
  async csv(p) { await p.click('#tab-orders'); await p.fill('#order-search', ''); await p.waitForTimeout(150); const [d] = await Promise.all([p.waitForEvent('download'), p.click('#order-export')]); return fs.readFileSync(await d.path()); },
  backup: undefined, restore: undefined,
  async suche(p, s) { await p.click('#tab-orders'); await p.fill('#order-search', s); await p.waitForTimeout(250); },
  async kundenSuche(p, s) { await p.click('#tab-customers'); await p.fill('#customer-search', s); await p.waitForTimeout(250); return (await p.$$('#customer-table tbody tr')).length; },
  async zeilen(p) { await p.click('#tab-orders'); return (await p.$$('#order-table tbody tr')).length; },
  async alleAnsichten(p) { await p.click('#tab-customers'); await p.waitForTimeout(150); await p.click('#tab-orders'); await p.waitForTimeout(150); },
};
