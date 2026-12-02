import { expect, test } from 'claude-code/testing'

import { nameAusClaudeMd, auswerten, phaseIndex, phasenSvg, letzteArbeit, pfadeAus, rollenStand, waehleProjekt, balken, fortschritt, kasten, kurzname, modellname, nurSimonOffen, offeneFragen, zustand } from './register'

const PANE = {
  plugin: 'dev-team-tafel',
  component: 'Pane',
  requestId: 'dev-team-tafel',
  props: {
    title: 'Dev-Team',
    isFocused: false,
    bodyColumns: 60,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

test('Namen und Modelle werden kurz angezeigt', async () => {
  expect(kurzname('dev-team:entwickler')).toBe('entwickler')
  expect(modellname('claude-sonnet-5-5')).toBe('sonnet')
  expect(modellname('opus')).toBe('opus')
})

test('Status, Log und Testnachweis werden gelesen', async () => {
  const status = '# Status\n\n## Gerade läuft\nPhase 7: Bauen – P3 ⏳\n\n## Ampel\n🟢 läuft\n'
  const log =
    '| Zeit | | Agent | Auftrag |\n|---|---|---|---|\n' +
    '| 2026-10-27 10:00 | ▶ | entwickler | P3 |\n' +
    '| 2026-10-27 10:05 | ⛔ | entwickler | Schreiben außerhalb des Worktrees |\n' +
    '| 2026-10-27 10:09 | ■ 🟢 | reviewer | 🟢 Paket P2 sauber ([Bericht](docs/pruefberichte/x.md)) |\n'
  const test = '| 2026-10-27 10:10 | abc123 | tester | 🟢 | 42 | 0 | – |\n'
  const t = auswerten(status, log, test)
  expect(t.phase).toBe('Phase 7: Bauen – P3 ⏳')
  expect(t.ampel).toBe('🟢 läuft')
  expect(t.ergebnisse.length).toBe(1)
  expect(t.ergebnisse[0]).toBe('10:09 🟢 reviewer: Paket P2 sauber')
  expect(t.sperren[0]).toBe('10:05 ⛔ entwickler: Schreiben außerhalb des Worktrees')
  expect(t.test).toBe('🟢 42 bestanden, 0 Fehler · tester · 10:10 (abc123)')
})

test('Stand-Kasten, Halt und offene Fragen', async () => {
  const status =
    '# Status\n\n> **Jetzt:** P3 im Review · **Zuletzt fertig:** P2 🟢 · **Als Nächstes:** P4 · **Geschätzt fertig:** [Meilenstein – Uhrzeit/Tag] · **Fortschritt:** 2 von 5 Paketen gemergt\n\n' +
    '## Ampel\n🔴 angehalten\n\n## Angehalten wegen\n(nur bei 🔴) Was ist passiert\nReferenzfall F3 rot, Simon entscheidet\n'
  expect(kasten(status)).toEqual([
    ['Jetzt', 'P3 im Review'],
    ['Zuletzt fertig', 'P2 🟢'],
    ['Als Nächstes', 'P4'],
    ['Fortschritt', '2 von 5 Paketen gemergt'],
  ])
  const t = auswerten(status, '', '', '- **Q1** Farbe?\n- ~~Q2~~ erledigt\n- Q3 Logo? ✅\n', true)
  expect(t.angehalten).toBe('Referenzfall F3 rot, Simon entscheidet')
  expect(t.fragen).toBe(1)
  expect(t.durchlauf).toBe(true)
  expect(offeneFragen('')).toBe(0)
})

test('ein gestarteter Agent erscheint auf der Tafel, auf jeder Oberfläche', async ($, on) => {
  on('command.register', () => ({ value: { command: 'tafel' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('clock.every', () => ({ value: undefined }))
  on('fs.read', () => {
    throw new Error('fehlt')
  })
  on('ui.status', () => ({ value: undefined }))
  on('fs.exists', () => ({ value: false }))
  on('agent.list', () => ({ value: [{ id: 'a1', type: 'dev-team:entwickler', description: 'P3', status: 'running' }] }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('agent.spawn', () => ({ model: 'claude-sonnet-5-5', agentId: 'a1' }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.agent.spawn({ prompt: 'x', description: 'P3 Rechenkern', subagentType: 'dev-team:entwickler' })

  // Terminal: Textfassung mit Rolle und Modell
  const term = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const zeile = await term.find({ type: 'Text', text: /entwickler/ })
  expect(zeile?.text.includes('entwickler')).toBe(true)
  expect(zeile?.text.includes('sonnet')).toBe(true)
  await term.unmount()
  // App, Desktop, VS Code: Organigramm als Grafik, der Entwickler arbeitet (Pille hervorgehoben, Auftrag darunter)
  for (const surface of ['desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    const bild = await ui.find({ type: 'Svg' })
    const quelle = String(bild?.props.source ?? '')
    expect(quelle.includes('pille-aktiv')).toBe(true)
    expect(quelle.includes('Entwickler')).toBe(true)
    expect(quelle.includes('P3 Rechenkern')).toBe(true)
    await ui.unmount()
  }
})

test('leere Tafel ohne Projektdateien', async ($, on) => {
  // Organigramm steht auch leer: Projektleiter oben, die Bereiche darunter
  const term = await $.ui.mount({ ...PANE, surface: 'terminal' })
  expect((await term.find({ type: 'Text', text: /baut selbst/ })) !== undefined).toBe(true)
  expect((await term.find({ type: 'Text', text: /PRÜFEN/ })) !== undefined).toBe(true)
  await term.unmount()
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const quelle = String((await ui.find({ type: 'Svg' }))?.props.source ?? '')
  expect(quelle.includes('Projektleiter') && quelle.includes('PRÜFEN')).toBe(true)
  await ui.unmount()
})

test('angehaltener Lauf steht oben, auf jeder Oberfläche', async ($, on) => {
  on('command.register', () => ({ value: { command: 'tafel' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('clock.every', () => ({ value: undefined }))
  on('ui.status', () => ({ value: undefined }))
  on('fs.exists', () => ({ value: false }))
  on('agent.list', () => ({ value: [] }))
  on('fs.read', (_, e) => {
    if (String(e.path).toLowerCase().endsWith('docs/status.md')) {
      return { value: '> **Jetzt:** wartet · **Fortschritt:** 3 von 5\n\n## Ampel\n🔴 angehalten\n\n## Angehalten wegen\nZahlung freigeben\n' }
    }
    throw new Error('fehlt')
  })
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.command.run({ command: 'tafel' } as any)
  const term = await $.ui.mount({ ...PANE, surface: 'terminal' })
  expect((await term.find({ type: 'Text', text: /Braucht dich/ })) !== undefined).toBe(true)
  expect((await term.find({ type: 'Text', text: /Zahlung freigeben/ })) !== undefined).toBe(true)
  await term.unmount()
  for (const surface of ['desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    const quelle = String((await ui.find({ type: 'Svg' }))?.props.source ?? '')
    expect(quelle.includes('Braucht dich')).toBe(true)
    expect(quelle.includes('Deine Entscheidung')).toBe(true)
    expect(quelle.includes('Zahlung freigeben')).toBe(true)
    await ui.unmount()
  }
})

test('Fortschritt, Balken und Zustand', async () => {
  expect(fortschritt('3 von 5 Paketen gemergt')).toEqual({ anteil: 0.6, text: '3 / 5' })
  expect(fortschritt('noch offen')).toBe(null)
  expect(balken(0.5, 10)).toBe('━━━━━╌╌╌╌╌')
  const leer = auswerten('', '', '')
  expect(zustand(leer, 0).text).toBe('Bereit')
  expect(zustand({ ...leer, durchlauf: true }, 0).text).toBe('Läuft')
  expect(zustand({ ...leer, angehalten: 'x' }, 2).text).toBe('Braucht dich')
})

test('Fragen und „Nur Simon“-Liste werden getrennt gezählt', async () => {
  const datei = '# Offene Fragen\n\n## Fragen an Simon\n- **Q1 (blockiert: nein):** CSV? – Empfehlung: ja\n- **Q2** ✅ erledigt\n\n' +
    '## Nur Simon\n- [ ] Seite im privaten Fenster prüfen – so geht es: 1. …\n- [x] Branch geschützt\n- [ ] [Was] – so geht es: 1. …\n'
  expect(offeneFragen(datei)).toBe(1)
  expect(nurSimonOffen(datei)).toBe(1)
})

test('Vorlagenzeilen zählen nicht', async () => {
  const v = '# Offene Fragen\n\n## Fragen an Simon\n- **Q1 (blockiert: ja/nein):** [Frage in einem Satz] – Empfehlung: [ … ]\n\n## Nur Simon\n- [ ] [Was] – so geht es: 1. …\n'
  expect(offeneFragen(v)).toBe(0)
  expect(nurSimonOffen(v)).toBe(0)
})


test('Cloud: nimmt das zuletzt bearbeitete Dev-Team-Projekt', () => {
  expect(waehleProjekt([{ name: 'alt', zeit: 1 }, { name: 'neu', zeit: 5 }, { name: 'mitte', zeit: 3 }])).toBe('neu')
  expect(waehleProjekt([])).toBe('')
})

test('Organigramm: Stand je Rolle aus dem Agenten-Protokoll', () => {
  const log = [
    '| 2026-12-02 09:02 | ▶ | fachpruefer | Fachprüfung Rechnen |',
    '| 2026-12-02 09:15 | ■ 🔴 | fachpruefer | ROT. Ergebnis der Prüfung ([Bericht](docs/x.md)) |',
    '| 2026-12-02 09:41 | ▶ | dev-team:tester | Tester ändert Abnahmetest |',
  ].join('\n')
  const jetzt = new Date('2026-12-02T10:00:00').getTime()
  const r = rollenStand(log, jetzt)
  expect(r.fachpruefer?.zustand).toBe('fertig')
  expect(r.fachpruefer?.ampel).toBe('🔴')
  expect(r.fachpruefer?.text).toBe('ROT. Ergebnis der Prüfung')
  expect(r.tester?.zustand).toBe('arbeitet')
  // nach mehr als 3 Stunden ohne Ende gilt ein Start nicht mehr als „arbeitet“
  expect(rollenStand(log, jetzt + 4 * 3600000).tester?.zustand).toBe('fertig')
})

test('Totes Projekt ohne Team-Arbeit wird nie gewählt', () => {
  expect(waehleProjekt([{ name: 'simfit', zeit: 0 }])).toBe('')
  expect(letzteArbeit('| 2026-12-02 09:43 | ■ 🟢 | tester | ok |\n| 2026-12-01 16:11 | ▶ | x | y |')).toBe(new Date('2026-12-02T09:43:00').getTime())
})

test('Pfade aus Werkzeugaufrufen', () => {
  expect(pfadeAus({ file_path: '/home/user/siro/docs/a.md' })).toEqual(['/home/user/siro/docs/a.md'])
  expect(pfadeAus({ command: 'cd /home/user/siro && git status' })).toEqual(['/home/user/siro'])
  expect(pfadeAus({ command: 'git -C /home/user/enermap log' })).toEqual(['/home/user/enermap'])
  expect(pfadeAus({ command: 'ls' })).toEqual([])
})

test('Phase: aus dem Kasten, sonst aus Stichwörtern', () => {
  expect(phaseIndex('Schlussprüfung', '', false)).toBe(3)
  expect(phaseIndex('', 'Phase B: Fertigstellung – Tester härtet', true)).toBe(2)
  expect(phaseIndex('', 'Phase 7: Bauen – Entwickler P3', true)).toBe(1)
  expect(phaseIndex('', '', true)).toBe(1)
  expect(phaseIndex('', '', false)).toBe(-1)
  expect(phasenSvg(3).includes('Schlussprüfung')).toBe(true)
})

test('Schlussprüfung: Hinweis zum Durchklicken mit Vorschau-Link', async ($, on) => {
  on('command.register', () => ({ value: { command: 'tafel' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('clock.every', () => ({ value: undefined }))
  on('ui.status', () => ({ value: undefined }))
  on('fs.exists', () => ({ value: false }))
  on('agent.list', () => ({ value: [] }))
  on('fs.read', (_, e) => {
    if (String(e.path).toLowerCase().endsWith('docs/status.md')) {
      return { value: '> **Jetzt:** Prüfer laufen · **Phase:** Schlussprüfung · **Vorschau:** https://vorschau.example.dev\n' }
    }
    throw new Error('fehlt')
  })
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.command.run({ command: 'tafel' } as any)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(String((await ui.find({ type: 'Svg' }))?.props.source ?? '').includes('Kannst du schon durchklicken')).toBe(true)
  const link = await ui.find({ type: 'Link' })
  expect(link?.props.href).toBe('https://vorschau.example.dev')
  await ui.unmount()
})

test('Projektname aus der CLAUDE.md', () => {
  expect(nameAusClaudeMd('# SiRo – Regeln für die Arbeit mit Claude\n', 'siro')).toBe('SiRo')
  expect(nameAusClaudeMd('# Projekt „Jack“ – persönlicher KI-Assistent\n', 'jack')).toBe('Jack')
  expect(nameAusClaudeMd('', '../w-rmenetz-dorf')).toBe('w-rmenetz-dorf')
})
