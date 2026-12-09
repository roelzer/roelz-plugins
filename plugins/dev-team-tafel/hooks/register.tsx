import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Lauf, Rolle, Tafel } from '../types'

const PANE = 'dev-team-tafel'
const TITEL = 'Dev-Team'
const leer: Tafel = { kasten: [], angehalten: '', durchlauf: false, fragen: 0, nurSimon: 0, phase: '', ampel: '', test: '', ergebnisse: [], sperren: [] }

const laeufe = atom({ plugin: 'dev-team-tafel', key: 'laeufe' } as const, [] as Lauf[], { shape: 'laeufe-1' })
const tafel = atom({ plugin: 'dev-team-tafel', key: 'tafel' } as const, leer, { shape: 'tafel-3' })
/** Ordner des Projekts relativ zum Arbeitsordner ('' = der Arbeitsordner selbst) und sein Name für den Kopf. */
const testkurz = atom({ plugin: 'dev-team-tafel', key: 'testkurz' } as const, '', { shape: 'testkurz-1' })
const rollen = atom({ plugin: 'dev-team-tafel', key: 'rollen' } as const, {} as Record<string, Rolle>, { shape: 'rollen-1' })

/** Organigramm: wer gehört wohin. Der Projektleiter steht oben. */
export const GRUPPEN: [string, string[]][] = [
  ['Planung', ['architekt', 'kritiker', 'rechercheur']],
  ['Bauen', ['entwickler', 'designer']],
  ['Prüfen', ['tester', 'reviewer', 'fachpruefer', 'sicherheitspruefer', 'produktpruefer', 'angreifer']],
  ['Beraten', ['gastgeber', 'berater', 'vorsitz', 'auditor']],
]

/** Letzter Stand je Rolle aus dem Agenten-Protokoll: ▶ ohne späteres ■ = arbeitet (höchstens 3 Stunden alt). */
export const rollenStand = (log: string, jetzt: number): Record<string, Rolle> => {
  const stand: Record<string, Rolle> = {}
  for (const l of log.split('\n')) {
    const m = /^\|\s*(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})\s*\|\s*([▶■])\s*([🟢🟡🔴]?)[^|]*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|?\s*$/u.exec(l)
    if (!m) continue
    const zeit = new Date(`${m[1]}T${m[2]}:00`).getTime()
    const name = kurzname(m[5] ?? '')
    const text = (m[6] ?? '').replace(/\(\[Bericht\]\([^)]*\)\)/, '').replace(/[#*]/g, '').replace(/^[🟢🟡🔴]\s*/u, '').trim().slice(0, 90)
    stand[name] = m[3] === '▶' ? { zustand: 'arbeitet', ampel: '', zeit, text } : { zustand: 'fertig', ampel: m[4] ?? '', zeit, text }
  }
  for (const [k, v] of Object.entries(stand)) if (v.zustand === 'arbeitet' && jetzt - v.zeit > 3 * 3600000) stand[k] = { ...v, zustand: 'fertig', ampel: '' }
  return stand
}

const projekt = atom({ plugin: 'dev-team-tafel', key: 'projekt' } as const, { ordner: '', name: '' }, { shape: 'projekt-1' })

/** "dev-team:entwickler" → "entwickler" */
export const kurzname = (typ: string): string => typ.replace(/^dev-team:/, '')

/** "claude-sonnet-5-5" → "sonnet" */
export const modellname = (m: string): string => {
  const t = m.toLowerCase()
  for (const n of ['opus', 'sonnet', 'haiku', 'fable', 'mythos']) if (t.includes(n)) return n
  return m || '?'
}

export const dauer = (ms: number): string => {
  const s = Math.max(0, Math.round(ms / 1000))
  return s < 60 ? `${s} s` : s < 3600 ? `${Math.floor(s / 60)} min` : `${Math.floor(s / 3600)} h ${Math.floor((s % 3600) / 60)} min`
}

/** "> **Jetzt:** P3 baut · **Als Nächstes:** P4" → [["Jetzt", "P3 baut"], ["Als Nächstes", "P4"]] */
export const kasten = (status: string): [string, string][] => {
  const zeile = status.split('\n').find(l => /^>\s*\*\*Jetzt:\*\*/.test(l))
  if (!zeile) return []
  return zeile
    .replace(/^>\s*/, '')
    .split(/\s+·\s+(?=\*\*)/)
    .map(teil => /^\*\*([^*]+?):\*\*\s*(.*)$/.exec(teil.trim()))
    .filter((m): m is RegExpExecArray => m !== null && !/^\[.*\]$/.test(m[2].trim()))
    .map(m => [m[1].trim(), m[2].trim().slice(0, 400)] as [string, string])
}

/** Offene Fragen: Listenpunkte in docs/OFFENE_FRAGEN.md, die nicht als erledigt markiert sind (ohne „Nur Simon“). */
export const offeneFragen = (text: string): number => {
  let nurSimon = false
  let n = 0
  for (const l of text.split('\n')) {
    if (/^#{1,3}\s/.test(l)) nurSimon = /nur simon/i.test(l)
    else if (!nurSimon && /^\s*[-*]\s+(?!\[[ xX]\])\S/.test(l) && !/~~|✅|erledigt|beantwortet|entschieden/i.test(l) && !/:\*\*\s*\[[^\]]+\]/.test(l)) n++
  }
  return n
}

/** „Nur Simon“-Liste: offene Kästchen `- [ ]` (Vorlagenzeile mit eckigen Platzhaltern zählt nicht). */
export const nurSimonOffen = (text: string): number =>
  text.split('\n').filter(l => /^\s*[-*]\s+\[ \]\s+(?!\[)/.test(l)).length

/** Liest die Tafel-Daten aus den Dateien, die das Dev-Team im Projekt führt. */
export const auswerten = (status: string, log: string, test: string, fragen = '', durchlauf = false): Tafel => {
  const z = status.split('\n')
  let phase = ''
  const i = z.findIndex(l => /^##\s+Gerade läuft/.test(l))
  if (i >= 0) phase = z.slice(i + 1).find(l => l.trim() !== '')?.trim() ?? ''
  let ampel = ''
  const j = z.findIndex(l => /^##\s+Ampel/.test(l))
  if (j >= 0) ampel = z.slice(j + 1).find(l => l.trim() !== '')?.trim() ?? ''
  const zeilen = log.split('\n').filter(l => l.startsWith('| 20'))
  const zelle = (l: string) => l.split('|').map(s => s.trim())
  const ergebnisse = zeilen
    .filter(l => zelle(l)[2]?.startsWith('■'))
    .slice(-6)
    .reverse()
    .map(l => {
      const c = zelle(l)
      const text = (c[4] ?? '').replace(/\(\[Bericht\]\([^)]*\)\)/, '').replace(/[#*]/g, '').trim().replace(/^[🟢🟡🔴]\s*/u, '')
      return `${c[1]?.slice(11) ?? ''} ${(c[2] ?? '').replace('■', '').trim()} ${c[3]}: ${text}`.slice(0, 160)
    })
  const sperren = zeilen
    .filter(l => zelle(l)[2] === '⛔' || zelle(l)[2] === '⚠')
    .slice(-4)
    .reverse()
    .map(l => {
      const c = zelle(l)
      return `${c[1]?.slice(11) ?? ''} ${c[2]} ${c[3]}: ${c[4] ?? ''}`.slice(0, 140)
    })
  const t = test.split('\n').filter(l => l.startsWith('| 20')).pop()
  let testText = ''
  if (t) {
    const c = zelle(t)
    testText = `${c[4] ?? ''} ${c[5] ?? ''} bestanden, ${c[6] ?? '?'} Fehler · ${c[3] ?? ''} · ${c[1]?.slice(11) ?? ''} (${c[2] ?? ''})`
  }
  let angehalten = ''
  if (ampel.includes('🔴')) {
    const k = z.findIndex(l => /^##\s+Angehalten/.test(l))
    const grund = k >= 0 ? z.slice(k + 1).find(l => l.trim() !== '' && !l.startsWith('#') && !/^\(nur bei/.test(l.trim())) : ''
    angehalten = (grund ?? '').trim().slice(0, 220) || 'Ampel rot – siehe docs/STATUS.md'
  }
  return {
    kasten: kasten(status),
    angehalten,
    durchlauf,
    fragen: offeneFragen(fragen),
    nurSimon: nurSimonOffen(fragen),
    phase: phase.slice(0, 220),
    ampel: ampel.slice(0, 120),
    test: testText,
    ergebnisse,
    sperren,
  }
}

const lies = async ($: any, pfad: string): Promise<string> => {
  try {
    return await $.fs.read(pfad)
  } catch {
    return ''
  }
}

const da = async ($: any, pfad: string): Promise<boolean> => {
  try {
    return await $.fs.exists(pfad)
  } catch {
    return false
  }
}

/** Jüngster Zeitstempel im Agenten-Protokoll ("| 2026-12-02 09:43 | …") in ms – echte Team-Arbeit, nicht Dateidatum. */
export const letzteArbeit = (log: string): number => {
  let t = 0
  for (const m of log.matchAll(/^\|\s*(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})\s*\|/gm)) {
    const ms = new Date(`${m[1]}T${m[2]}:00`).getTime()
    if (!Number.isNaN(ms) && ms > t) t = ms
  }
  return t
}

/** Welches Projekt zeigt die Tafel? 1. der Arbeitsordner, wenn er ein Dev-Team-Projekt ist; 2. das Projekt, in dem
 *  diese Sitzung zuletzt gearbeitet hat (Dateipfade der Werkzeuge); 3. das Unterprojekt, dessen Team zuletzt
 *  gearbeitet hat (Agenten-Protokoll). Projekte ohne Team-Arbeit („tot“) werden nie geraten. */
export const waehleProjekt = (kandidaten: { name: string; zeit: number }[]): string =>
  [...kandidaten].filter(k => k.zeit > 0).sort((a, b) => b.zeit - a.zeit)[0]?.name ?? ''

let gefolgt = ''
let gesucht = 0

/** Pfade aus einem Werkzeugaufruf (Datei, Ordner, cd/-C im Befehl). */
export const pfadeAus = (e: Record<string, unknown>): string[] => {
  const p: string[] = []
  for (const k of ['file_path', 'path', 'notebook_path']) if (typeof e[k] === 'string') p.push(e[k] as string)
  if (typeof e.command === 'string') for (const m of (e.command as string).matchAll(/(?:\bcd|-C)\s+["']?(\/[^\s"';&|]+)/g)) if (m[1]) p.push(m[1])
  return p.filter(x => x.startsWith('/'))
}

const folgen = async ($: any, pfade: string[]) => {
  for (const pfad of pfade) {
    const teile = pfad.split('/')
    for (let i = teile.length; i > 1; i--) {
      const ordner = teile.slice(0, i).join('/')
      if (ordner === gefolgt) return
      if (await da($, `${ordner}/.claude/dev-team.json`)) {
        gefolgt = ordner
        gesucht = 0
        return
      }
    }
  }
}

/** Name für den Kopf: erste Überschrift der CLAUDE.md („# SiRo – Regeln …“ → „SiRo“), sonst der Ordnername. */
export const nameAusClaudeMd = (text: string, ordner: string): string => {
  const z = text.split('\n').find(l => l.startsWith('# '))
  const n = z ? (z.slice(2).split(/\s[–—-]\s|:/)[0] ?? '').replace(/^Projekt\s+/i, '').replace(/[„“"]/g, '').trim() : ''
  return n !== '' && n.length <= 32 ? n : (ordner.split('/').pop() ?? ordner)
}
const projektName = async ($: any, ordner: string): Promise<string> =>
  ordner === '' ? '' : nameAusClaudeMd(await lies($, `${ordner}/CLAUDE.md`), ordner)

const projektSuchen = async ($: any): Promise<{ ordner: string; name: string }> => {
  if (await da($, '.claude/dev-team.json')) return { ordner: '', name: '' }
  if (gefolgt !== '') return { ordner: gefolgt, name: await projektName($, gefolgt) }
  if (Date.now() - gesucht < 60000) return await read($, projekt)
  gesucht = Date.now()
  // Unterordner des Arbeitsordners und seine Geschwister (Cloud: Repos liegen nebeneinander unter /home/user)
  const kandidaten: { name: string; zeit: number }[] = []
  for (const basis of ['', '../']) {
    let eintraege: { name: string; kind: string }[] = []
    try {
      eintraege = await $.fs.list(basis === '' ? undefined : '..')
    } catch {
      continue
    }
    for (const e of eintraege.filter(x => x.kind === 'dir' && !x.name.startsWith('.')).slice(0, 40)) {
      const ordner = basis + e.name
      if (!(await da($, `${ordner}/.claude/dev-team.json`))) continue
      kandidaten.push({ name: ordner, zeit: letzteArbeit(await lies($, `${ordner}/docs/AGENTEN_LOG.md`)) })
    }
  }
  const ordner = waehleProjekt(kandidaten)
  return { ordner, name: await projektName($, ordner) }
}

const auffrischen = async ($: any) => {
  const p = await projektSuchen($)
  await update($, projekt, alt => (alt.ordner === p.ordner && alt.name === p.name ? alt : p))
  const v = p.ordner === '' ? '' : p.ordner + '/'
  const [s1, s2, l, t, f, d] = await Promise.all([
    lies($, v + 'docs/STATUS.md'),
    lies($, v + 'docs/status.md'), // unter Linux (Cloud) zählt die Schreibweise
    lies($, v + 'docs/AGENTEN_LOG.md'),
    lies($, v + 'docs/TESTNACHWEIS.md'),
    lies($, v + 'docs/OFFENE_FRAGEN.md'),
    da($, v + '.dev-team/durchlauf'),
  ])
  const neu = auswerten(s1 || s2, l, t, f, d)
  const r = rollenStand(l, Date.now())
  const tk = testZeile(t)
  await update($, testkurz, alt => (alt === tk ? alt : tk))
  await update($, rollen, alt => (JSON.stringify(alt) === JSON.stringify(r) ? alt : r))
  await update($, tafel, alt => (JSON.stringify(alt) === JSON.stringify(neu) ? alt : neu))
  // Kurzzeile in der Statusleiste, auch wenn die Tafel zu ist
  try {
    const fortschritt = neu.kasten.find(([k]) => k === 'Fortschritt')?.[1] ?? ''
    const kurz = neu.angehalten !== '' ? '🔴 braucht dich' : `${neu.ampel.slice(0, 2)}${fortschritt !== '' ? ' ' + fortschritt : ''}`
    $.ui.status(s1 || s2 ? `Dev-Team: ${kurz.trim() || 'läuft'}${neu.fragen > 0 ? ` · ${neu.fragen} Fragen` : ''}` : undefined)
  } catch {
    // ohne Statusleiste weiter
  }
  // Laufende Agenten mit der Liste des Motors abgleichen.
  let liste: { id: string; status: string }[] = []
  try {
    liste = await $.agent.list()
  } catch {
    return
  }
  const jetzt = Date.now()
  await update($, laeufe, alt => {
    let geaendert = false
    const neu2 = alt.map(x => {
      if (x.status !== 'laeuft') return x
      const a = liste.find(y => y.id === x.id)
      if (a && ['pending', 'running', 'waiting'].includes(a.status)) return x
      if (!a && jetzt - x.start < 15000) return x
      geaendert = true
      const st: Lauf['status'] = a && (a.status === 'failed' || a.status === 'killed') ? 'abgebrochen' : 'fertig'
      return { ...x, status: st, ende: jetzt }
    })
    return geaendert ? neu2 : alt
  })
}

/** Gesamtzustand für den Kopf der Tafel. */
export const zustand = (t: Tafel, aktiv: number): { zeichen: string; text: string; farbe: string } => {
  if (t.angehalten !== '') return { zeichen: '●', text: 'Braucht dich', farbe: 'error' }
  if (t.ampel.includes('🔴')) return { zeichen: '●', text: 'Angehalten', farbe: 'error' }
  if (t.ampel.includes('🟡') || t.fragen > 0) return { zeichen: '●', text: aktiv > 0 ? 'Läuft · offene Punkte' : 'Offene Punkte', farbe: 'warning' }
  if (aktiv > 0 || t.durchlauf) return { zeichen: '●', text: 'Läuft', farbe: 'success' }
  return { zeichen: '○', text: 'Bereit', farbe: 'subtle' }
}

/** "3 von 5 Paketen gemergt" → { anteil: 0.6, text: "3 / 5" } */
export const fortschritt = (text: string): { anteil: number; text: string } | null => {
  const m = /(\d+)\s*(?:von|\/|of)\s*(\d+)/.exec(text)
  if (!m) return null
  const n = Number(m[1])
  const g = Number(m[2])
  if (!g) return null
  return { anteil: Math.max(0, Math.min(1, n / g)), text: `${n} / ${g}` }
}

/** Balken aus Blockzeichen – sieht auf jeder Oberfläche gleich aus. */
export const balken = (anteil: number, breite: number): string => {
  const voll = Math.round(anteil * breite)
  return '━'.repeat(voll) + '╌'.repeat(Math.max(0, breite - voll))
}

// ── Tafel als eine Grafik (App, Desktop, VS Code) ────────────────────────────────────────────────
// Alles in einem Bild, damit es überall gleich und aufgeräumt aussieht; das Terminal bekommt die Textfassung.
// Reine Funktionen ohne Motor: dieselbe Funktion zeichnet die Tafel und die Vorschau-Bilder im Test.

export type Knoten = { rolle: string; zustand: 'arbeitet' | 'fertig' | 'ruhig'; ampel: string; info: string; zeit?: string }
export type OrgDaten = { leiter: string; leiterAktiv: boolean; gruppen: [string, Knoten[]][] }
export type Ton = 'ok' | 'warn' | 'fehler' | 'ruhig' | 'aktiv'
export type TafelBild = {
  projekt: string
  zustand: { text: string; ton: Ton }
  phase: number
  hinweis: { ton: Ton; titel: string; text: string } | null
  jetzt: string
  naechstes: string
  fertigBis: string
  fortschritt: { anteil: number; text: string } | null
  org: OrgDaten
  test: string
}

/** Phasen eines Auftrags, wie sie im Stand-Kasten stehen (**Phase:**). */
export const PHASEN = ['Entwurf', 'Bauen', 'Fertigstellung', 'Schlussprüfung', 'Auf main'] as const

/** Index der aktuellen Phase: aus **Phase:** im Kasten, sonst aus Stichwörtern im Stand; -1 = unbekannt. */
export const phaseIndex = (kastenPhase: string, phaseText: string, durchlauf: boolean): number => {
  const quelle = (kastenPhase || phaseText).toLowerCase()
  if (/auf main|zusammengeführt|ausgeliefert|abgeschlossen/.test(quelle)) return 4
  if (/schlussprüfung|abnahme|produktprüf|schlussrunde/.test(quelle)) return 3
  if (/fertigstellung|phase b|härten|feinschliff|gesamtprüfung|review/.test(quelle)) return 2
  if (/bau|phase a|aufbau|prototyp|paket/.test(quelle)) return 1
  if (/entwurf/.test(quelle)) return 0
  return durchlauf ? 1 : -1
}

const ANZEIGE: Record<string, string> = {
  architekt: 'Architekt', kritiker: 'Kritiker', rechercheur: 'Rechercheur', entwickler: 'Entwickler', designer: 'Designer',
  tester: 'Tester', reviewer: 'Reviewer', fachpruefer: 'Fachprüfer', sicherheitspruefer: 'Sicherheit', produktpruefer: 'Produkt',
  angreifer: 'Angreifer', gastgeber: 'Gastgeber', berater: 'Berater', vorsitz: 'Vorsitz', auditor: 'Auditor',
  // frühere Rollen (seit Dev-Team 3.69 im Agenten berater), damit alte Protokolle lesbar bleiben
  fachexperte: 'Fachexperte', pragmatiker: 'Pragmatiker', 'langfrist-architekt': 'Langfrist',
}
export const anzeigeName = (r: string): string => ANZEIGE[r] ?? r.charAt(0).toUpperCase() + r.slice(1)

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
/** grobe Textbreite in px (Systemschrift) */
const breite = (s: string, px: number) => Math.ceil(s.length * px * 0.55)

/** Text für die Tafel säubern: Markdown, Backticks, Klammerzusätze und Commit-Kennungen raus. */
export const saeubern = (s: string): string =>
  s
    .replace(/\*\*|`/g, '')
    .replace(/\([^)]*\)/g, '')
    .replace(/\b[0-9a-f]{7,40}\b/g, '')
    .replace(/\s+([,.;:])/g, '$1')
    .replace(/\s{2,}/g, ' ')
    .trim()

/** Befundtext kurz: „AMPEL: 🟡 Die Recherche …“ → „Die Recherche …“. */
export const kurzBefund = (s: string): string =>
  saeubern(s)
    .replace(/[🟢🟡🔴✅⛔⚠]/gu, '')
    .replace(/^\s*(ampel|gesamt|ergebnis|status)\s*:?\s*/i, '')
    .replace(/^\s*(rot|gelb|grün|gruen)\b[\s.:–-]*/i, '')
    .replace(/^\s*[–-]\s*/, '')
    .trim()

/** Zeilenumbruch nach Wortgrenzen, höchstens `zeilen` Zeilen, letzte mit „…“. */
export const umbrechen = (text: string, maxZeichen: number, zeilen: number): string[] => {
  const woerter = text.split(/\s+/).filter(Boolean)
  const aus: string[] = []
  let z = ''
  for (const w of woerter) {
    if ((z + ' ' + w).trim().length > maxZeichen && z !== '') {
      aus.push(z)
      z = w
      if (aus.length === zeilen) break
    } else z = (z + ' ' + w).trim()
  }
  if (aus.length < zeilen && z !== '') aus.push(z)
  const alles = woerter.join(' ')
  if (aus.join(' ').length < alles.length && aus.length > 0) {
    const letzte = aus[aus.length - 1] ?? ''
    aus[aus.length - 1] = (letzte.length > maxZeichen - 1 ? letzte.slice(0, maxZeichen - 1) : letzte).replace(/[,;:.\s]+$/, '') + '…'
  }
  return aus
}

const FARBE: Record<Ton, string> = { ok: 'gruen', warn: 'gelb', fehler: 'rot', ruhig: 'grau', aktiv: 'orange' }

const STIL = `
  text{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
  .karte{fill:#fff;stroke:#e8e6e0;stroke-width:1}
  .karte-aktiv{fill:#fff;stroke:#d97757;stroke-width:1.5}
  .titel{font-size:17px;font-weight:700;fill:#1f1e1d}
  .unter{font-size:11px;fill:#8a8780}
  .label{font-size:10px;font-weight:600;letter-spacing:.08em;fill:#8a8780}
  .text{font-size:12.5px;fill:#3d3b37}
  .text-stark{font-size:12.5px;font-weight:600;fill:#1f1e1d}
  .klein{font-size:11.5px;fill:#6b6862}
  .klein-stark{font-size:11.5px;font-weight:600;fill:#3d3b37}
  .chip-gruen{fill:#e8f3ec}.chip-gelb{fill:#fbf3dd}.chip-rot{fill:#fbe7e5}.chip-grau{fill:#f1f0ec}.chip-orange{fill:#fbeee8}
  .chiptext-gruen{font-size:11.5px;font-weight:600;fill:#2f7a4a}.chiptext-gelb{font-size:11.5px;font-weight:600;fill:#8a6a12}
  .chiptext-rot{font-size:11.5px;font-weight:600;fill:#b2362d}.chiptext-grau{font-size:11.5px;font-weight:600;fill:#6b6862}
  .chiptext-orange{font-size:11.5px;font-weight:600;fill:#b5532f}
  .gruen{fill:#3f9b5f}.gelb{fill:#d4a72c}.rot{fill:#d1453b}.grau{fill:#c9c6bf}.orange{fill:#d97757}
  .balken{fill:#efeee9}.balken-voll{fill:#d97757}.balken-fertig{fill:#3f9b5f}
  .linie{stroke:#dcd9d2;stroke-width:1.5;fill:none}.linie-aktiv{stroke:#d97757}
  .bahn{stroke:#e4e2dc;stroke-width:2.5;stroke-linecap:round}.bahn-fertig{stroke:#3f9b5f;stroke-width:2.5;stroke-linecap:round}
  .p-fertig{fill:#3f9b5f}.p-jetzt{fill:#d97757}.p-offen{fill:#fff;stroke:#d6d3cc;stroke-width:1.5}
  .haken{stroke:#fff;stroke-width:1.6;fill:none;stroke-linecap:round;stroke-linejoin:round}
  .pname{font-size:10.5px;font-weight:500;fill:#8a8780}.pname-jetzt{font-size:11px;font-weight:700;fill:#b5532f}
  .pille-aktiv{fill:#fbeee8;stroke:#d97757;stroke-width:1.2}.pille-fertig{fill:#f5f4f0;stroke:#e4e2dc}
  .pille-ruhig{fill:none;stroke:#e6e4de;stroke-dasharray:3 3}
  .name{font-size:12px;font-weight:500;fill:#3d3b37}.name-aktiv{font-size:12px;font-weight:600;fill:#b5532f}
  .name-ruhig{font-size:12px;fill:#aeaba4}
  .hinweis-gruen{fill:#eef7f1}.hinweis-gelb{fill:#fdf6e3}.hinweis-rot{fill:#fdeceb}.hinweis-orange{fill:#fdf1ec}.hinweis-grau{fill:#f4f3ef}
  @media (prefers-color-scheme: dark){
    .karte{fill:#262624;stroke:#3a3936}.karte-aktiv{fill:#262624}
    .titel,.text-stark{fill:#f0eee9}.unter,.label,.pname{fill:#8f8c85}.text,.klein-stark,.name{fill:#dcd9d3}.klein{fill:#a3a09a}
    .chip-gruen{fill:#1f3a29}.chip-gelb{fill:#3a3218}.chip-rot{fill:#3d211e}.chip-grau{fill:#33322f}.chip-orange{fill:#3b2a23}
    .chiptext-gruen{fill:#7fcf9c}.chiptext-gelb{fill:#e6c66a}.chiptext-rot{fill:#f08a80}.chiptext-grau{fill:#a3a09a}.chiptext-orange{fill:#f0a284}
    .balken{fill:#33322f}.linie{stroke:#4a4844}.bahn{stroke:#3a3936}.p-offen{fill:#262624;stroke:#4a4844}.pname-jetzt{fill:#f0a284}
    .pille-aktiv{fill:#3b2a23}.pille-fertig{fill:#302f2c;stroke:#45433f}.pille-ruhig{stroke:#3f3d39}.name-aktiv{fill:#f0a284}.name-ruhig{fill:#76736d}
    .hinweis-gruen{fill:#1c3325}.hinweis-gelb{fill:#332c16}.hinweis-rot{fill:#381e1b}.hinweis-orange{fill:#352620}.hinweis-grau{fill:#2c2b28}
  }`

type Teil = { body: string; h: number }

const phasenTeil = (aktuell: number, W: number, y0: number): Teil => {
  const pad = 24
  const schritt = (W - 2 * pad) / (PHASEN.length - 1)
  const y = y0 + 12
  const t: string[] = [`<path d="M${pad} ${y} H${W - pad}" class="bahn"/>`]
  if (aktuell > 0) t.push(`<path d="M${pad} ${y} H${pad + schritt * Math.min(aktuell, PHASEN.length - 1)}" class="bahn-fertig"/>`)
  PHASEN.forEach((name, i) => {
    const x = pad + schritt * i
    const cls = i < aktuell ? 'p-fertig' : i === aktuell ? 'p-jetzt' : 'p-offen'
    if (i === aktuell)
      t.push(`<circle cx="${x}" cy="${y}" r="10" class="orange" opacity=".3"><animate attributeName="r" values="7;12;7" dur="1.8s" repeatCount="indefinite"/><animate attributeName="opacity" values=".45;0;.45" dur="1.8s" repeatCount="indefinite"/></circle>`)
    t.push(`<circle cx="${x}" cy="${y}" r="${i === aktuell ? 7 : 5.5}" class="${cls}"/>`)
    if (i < aktuell) t.push(`<path d="M${x - 2.6} ${y + 0.2} l1.9 1.9 l3.4 -3.6" class="haken"/>`)
    const anker = i === 0 ? 'start' : i === PHASEN.length - 1 ? 'end' : 'middle'
    const tx = i === 0 ? x - 6 : i === PHASEN.length - 1 ? x + 6 : x
    t.push(`<text x="${tx}" y="${y + (i % 2 === 0 ? 24 : 39)}" text-anchor="${anker}" class="${i === aktuell ? 'pname-jetzt' : 'pname'}">${name}</text>`)
  })
  return { body: t.join(''), h: 58 }
}

const orgTeil = (d: OrgDaten, W: number, y0: number): Teil => {
  const pad = 14
  const t: string[] = []
  let y = y0
  const leiterZeilen = d.leiter !== '' ? umbrechen(saeubern(d.leiter), Math.floor((W - 2 * pad - 46) / 6.4), 2) : []
  const lh = 40 + leiterZeilen.length * 16
  t.push(`<rect x="${pad}" y="${y}" width="${W - 2 * pad}" height="${lh}" rx="12" class="${d.leiterAktiv ? 'karte-aktiv' : 'karte'}"/>`)
  t.push(`<circle cx="${pad + 18}" cy="${y + 20}" r="5" class="${d.leiterAktiv ? 'orange' : 'grau'}">${d.leiterAktiv ? '<animate attributeName="opacity" values="1;.35;1" dur="1.6s" repeatCount="indefinite"/>' : ''}</circle>`)
  t.push(`<text x="${pad + 32}" y="${y + 24}" class="text-stark">Projektleiter</text>`)
  const arbeiten = d.gruppen.reduce((n, [, ks]) => n + ks.filter(k => k.zustand === 'arbeitet').length, 0)
  t.push(`<text x="${W - pad - 14}" y="${y + 24}" text-anchor="end" class="unter">${arbeiten > 0 ? `führt ${arbeiten} ${arbeiten === 1 ? 'Rolle' : 'Rollen'}` : d.leiterAktiv ? 'baut selbst' : 'bereit'}</text>`)
  leiterZeilen.forEach((z, i) => t.push(`<text x="${pad + 32}" y="${y + 42 + i * 16}" class="klein">${esc(z)}</text>`))
  const stammX = pad + 18
  y += lh
  const stammStart = y
  const kx = pad + 30
  const kw = W - kx - pad
  let stammEnde = y
  const rang = { arbeitet: 0, fertig: 1, ruhig: 2 } as const
  for (const [gruppe, knoten] of d.gruppen) {
    y += 10
    const sortiert = [...knoten].sort((a, b) => rang[a.zustand] - rang[b.zustand])
    const pillen: { k: Knoten; x: number; w: number; z: number }[] = []
    let x = 12
    let z = 0
    for (const k of sortiert) {
      const w = breite(anzeigeName(k.rolle), 12) + (k.zustand === 'ruhig' ? 20 : 30)
      if (x + w > kw - 12 && x > 12) {
        z++
        x = 12
      }
      pillen.push({ k, x, w, z })
      x += w + 6
    }
    const zeilen = pillen.length ? z + 1 : 0
    const details = sortiert.filter(k => k.zustand !== 'ruhig' && k.info !== '').slice(0, 3)
    const h = 30 + zeilen * 30 + details.length * 17 + (details.length ? 4 : 0)
    const aktiv = knoten.some(k => k.zustand === 'arbeitet')
    t.push(`<path d="M${stammX} ${y + 16} H${kx}" class="linie${aktiv ? ' linie-aktiv' : ''}"/>`)
    stammEnde = y + 16
    t.push(`<rect x="${kx}" y="${y}" width="${kw}" height="${h}" rx="12" class="${aktiv ? 'karte-aktiv' : 'karte'}"/>`)
    t.push(`<text x="${kx + 12}" y="${y + 20}" class="label">${esc(gruppe.toUpperCase())}</text>`)
    for (const p of pillen) {
      const py = y + 30 + p.z * 30
      const cls = p.k.zustand === 'arbeitet' ? 'pille-aktiv' : p.k.zustand === 'fertig' ? 'pille-fertig' : 'pille-ruhig'
      t.push(`<rect x="${kx + p.x}" y="${py}" width="${p.w}" height="24" rx="12" class="${cls}"/>`)
      if (p.k.zustand !== 'ruhig') {
        const pk = p.k.zustand === 'arbeitet' ? 'orange' : p.k.ampel === '🔴' ? 'rot' : p.k.ampel === '🟡' ? 'gelb' : 'gruen'
        t.push(`<circle cx="${kx + p.x + 13}" cy="${py + 12}" r="4" class="${pk}">${p.k.zustand === 'arbeitet' ? '<animate attributeName="r" values="4;5.5;4" dur="1.4s" repeatCount="indefinite"/>' : ''}</circle>`)
      }
      const nk = p.k.zustand === 'arbeitet' ? 'name-aktiv' : p.k.zustand === 'fertig' ? 'name' : 'name-ruhig'
      t.push(`<text x="${kx + p.x + (p.k.zustand === 'ruhig' ? 10 : 22)}" y="${py + 16}" class="${nk}">${esc(anzeigeName(p.k.rolle))}</text>`)
    }
    let dy = y + 30 + zeilen * 30 + 10
    for (const k of details) {
      const name = anzeigeName(k.rolle)
      const zeit = k.zeit ?? ''
      const platz = Math.floor((kw - 24 - breite(name, 11.5) - breite(zeit, 11) - 14) / (11.5 * 0.55))
      const rest = umbrechen(kurzBefund(k.info), Math.max(8, platz), 1)[0] ?? ''
      t.push(`<text x="${kx + 12}" y="${dy}" class="klein"><tspan class="klein-stark">${esc(name)}</tspan>  ${esc(rest)}</text>`)
      if (zeit) t.push(`<text x="${kx + kw - 12}" y="${dy}" text-anchor="end" class="unter">${esc(zeit)}</text>`)
      dy += 17
    }
    y += h
  }
  t.unshift(`<path d="M${stammX} ${stammStart} V${stammEnde}" class="linie"/>`)
  return { body: t.join(''), h: y - y0 }
}

/** Letzter Testnachweis als kurze Zeile: „1884 Tests grün · 10:45“ bzw. „3 Tests rot · 10:45“. */
export const testZeile = (nachweis: string): string => {
  const z = nachweis.split('\n').filter(l => l.startsWith('| 20')).pop()
  if (!z) return ''
  const c = z.split('|').map(x => x.trim())
  const uhr = (c[1] ?? '').slice(11, 16)
  const zahlen = c.slice(2).join(' ')
  const ok = /🟢|grün|gruen|\bok\b/i.test(zahlen) && !/🔴|\brot\b/i.test(zahlen)
  const bestanden = /(\d{2,6})\s*(bestanden|passed)?/.exec(c.slice(3).join(' '))?.[1] ?? ''
  return ok ? `${bestanden ? bestanden + ' Tests ' : 'Tests '}grün${uhr ? ' · ' + uhr : ''}` : `Tests rot${uhr ? ' · ' + uhr : ''}`
}

/** Die ganze Tafel als ein Bild. */
export const tafelSvg = (d: TafelBild, W = 360, px = Math.round(W * 1.6)): string => {
  const pad = 14
  const t: string[] = []
  let y = 6
  // Kopf: Projekt und Zustand
  const chipText = d.zustand.text
  const cw = breite(chipText, 11.5) + 30
  const f = FARBE[d.zustand.ton]
  t.push(`<text x="${pad}" y="${y + 20}" class="titel">${esc(d.projekt || 'Dev-Team')}</text>`)
  // Unter dem Namen: bis wann das Ergebnis da ist (Simon: „eine Schätzung, bis wann ich ein Ergebnis hab“)
  const eta = saeubern(d.fertigBis)
  t.push(
    eta !== ''
      ? `<text x="${pad}" y="${y + 38}" class="chiptext-orange">Ergebnis ${esc(/^(heute|morgen|gegen|ca|bis|um)\b/i.test(eta) ? eta : 'ca. ' + eta)}</text>`
      : `<text x="${pad}" y="${y + 37}" class="unter">${d.projekt ? 'Dev-Team' : 'kein Projekt erkannt'}</text>`,
  )
  t.push(`<rect x="${W - pad - cw}" y="${y + 6}" width="${cw}" height="24" rx="12" class="chip-${f}"/>`)
  t.push(`<circle cx="${W - pad - cw + 14}" cy="${y + 18}" r="4" class="${f}"/>`)
  t.push(`<text x="${W - pad - cw + 24}" y="${y + 22}" class="chiptext-${f}">${esc(chipText)}</text>`)
  y += 50
  // Phasen
  if (d.phase >= 0) {
    const p = phasenTeil(d.phase, W, y)
    t.push(p.body)
    y += p.h
  }
  // Hinweis (Entscheidung, Fragen, Durchklicken)
  if (d.hinweis) {
    const hf = FARBE[d.hinweis.ton]
    const zeilen = umbrechen(saeubern(d.hinweis.text), Math.floor((W - 2 * pad - 30) / 6.4), 2)
    const h = 34 + zeilen.length * 16
    t.push(`<rect x="${pad}" y="${y}" width="${W - 2 * pad}" height="${h}" rx="12" class="hinweis-${hf}"/>`)
    t.push(`<rect x="${pad}" y="${y + 10}" width="3" height="${h - 20}" rx="1.5" class="${hf}"/>`)
    t.push(`<text x="${pad + 16}" y="${y + 22}" class="chiptext-${hf}">${esc(d.hinweis.titel)}</text>`)
    zeilen.forEach((z, i) => t.push(`<text x="${pad + 16}" y="${y + 40 + i * 16}" class="klein">${esc(z)}</text>`))
    y += h + 12
  }
  // Stand: Jetzt, Als Nächstes, Fortschritt
  const zeichen = Math.floor((W - 2 * pad - 28) / 6.9)
  const jetzt = umbrechen(saeubern(d.jetzt), zeichen, 3)
  const naechst = umbrechen(saeubern(d.naechstes), zeichen, 2)
  if (jetzt.length || naechst.length || d.fortschritt) {
    const hStand = 16 + (jetzt.length ? 16 + jetzt.length * 17 : 0) + (naechst.length ? 22 + naechst.length * 17 : 0) + (d.fortschritt ? 34 : 0) + 6
    t.push(`<rect x="${pad}" y="${y}" width="${W - 2 * pad}" height="${hStand}" rx="12" class="karte"/>`)
    let sy = y + 22
    if (jetzt.length) {
      t.push(`<text x="${pad + 14}" y="${sy}" class="label">JETZT</text>`)
      jetzt.forEach((z, i) => t.push(`<text x="${pad + 14}" y="${sy + 18 + i * 17}" class="text">${esc(z)}</text>`))
      sy += 16 + jetzt.length * 17 + 8
    }
    if (naechst.length) {
      t.push(`<text x="${pad + 14}" y="${sy + 6}" class="label">ALS NÄCHSTES${d.fertigBis ? '' : ''}</text>`)
      naechst.forEach((z, i) => t.push(`<text x="${pad + 14}" y="${sy + 24 + i * 17}" class="text">${esc(z)}</text>`))
      sy += 22 + naechst.length * 17
    }
    if (d.fortschritt) {
      const bw = W - 2 * pad - 28 - 50
      t.push(`<rect x="${pad + 14}" y="${sy + 12}" width="${bw}" height="8" rx="4" class="balken"/>`)
      t.push(`<rect x="${pad + 14}" y="${sy + 12}" width="${Math.max(8, bw * d.fortschritt.anteil)}" height="8" rx="4" class="${d.fortschritt.anteil >= 1 ? 'balken-fertig' : 'balken-voll'}"/>`)
      t.push(`<text x="${W - pad - 14}" y="${sy + 20}" text-anchor="end" class="klein-stark">${esc(d.fortschritt.text)}</text>`)
    }
    y += hStand + 16
  }
  // Team
  t.push(`<text x="${pad}" y="${y + 4}" class="label">TEAM</text>`)
  y += 14
  const o = orgTeil(d.org, W, y)
  t.push(o.body)
  y += o.h + 14
  // Tests
  if (d.test !== '') {
    const ok = !/\brot\b/i.test(d.test)
    t.push(`<circle cx="${pad + 7}" cy="${y + 6}" r="7" class="${ok ? 'gruen' : 'rot'}"/>`)
    t.push(ok ? `<path d="M${pad + 4} ${y + 6.2} l2 2 l3.6 -3.8" class="haken"/>` : `<path d="M${pad + 4.5} ${y + 3.5} l5 5 M${pad + 9.5} ${y + 3.5} l-5 5" class="haken"/>`)
    t.push(`<text x="${pad + 20}" y="${y + 10}" class="klein">${esc(d.test)}</text>`)
    y += 22
  }
  // Legende: was die Punkte vor den Rollen bedeuten
  const legende: [string, string][] = [['orange', 'arbeitet'], ['gruen', 'ok'], ['gelb', 'Hinweise'], ['rot', 'Befund']]
  let lx = pad
  for (const [farbe, wort] of legende) {
    t.push(`<circle cx="${lx + 4}" cy="${y + 6}" r="4" class="${farbe}"/>`)
    t.push(`<text x="${lx + 12}" y="${y + 10}" class="unter">${wort}</text>`)
    lx += 12 + breite(wort, 11) + 14
  }
  y += 20
  // Eigene Größe 1,6-fach: Die Fläche begrenzt das Bild auf ihre Breite und skaliert die Höhe mit (sonst blieb es winzig).
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${y}" width="${px}" height="${Math.round((y * px) / W)}" preserveAspectRatio="xMidYMin meet"><style>${STIL}</style>${t.join('')}</svg>`
}

/** Einzelbilder (für Tests und kleine Flächen). */
export const organigrammSvg = (d: OrgDaten, W = 360): string => {
  const o = orgTeil(d, W, 8)
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${o.h + 16}" width="100%"><style>${STIL}</style>${o.body}</svg>`
}
export const phasenSvg = (aktuell: number, W = 360): string => {
  const p = phasenTeil(aktuell, W, 4)
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${p.h}" width="100%"><style>${STIL}</style>${p.body}</svg>`
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'tafel', description: 'Dev-Team-Tafel öffnen: wer gerade arbeitet' })
    void $.ui.open({ id: PANE, title: TITEL })
    void auffrischen($)
    $.clock.every(5000, () => void auffrischen($))
    return next(e)
  })

  // Die Tafel folgt dem Projekt, in dem diese Sitzung gerade arbeitet.
  on('tool.call', async ($, e, next) => {
    const pfade = pfadeAus(e as unknown as Record<string, unknown>)
    if (pfade.length > 0) {
      const vorher = gefolgt
      await folgen($, pfade)
      if (gefolgt !== vorher) void auffrischen($)
    }
    return next(e)
  }).catch((_, e, next) => next(e)) // nie einen Werkzeugaufruf verhindern

  on('command.run', { command: 'tafel' }, async $ => {
    await $.ui.open({ id: PANE, title: TITEL })
    await auffrischen($)
    return { text: 'Dev-Team-Tafel geöffnet.' }
  })

  on('agent.spawn', async ($, e, next) => {
    const r = await next(e)
    if (r.deny === undefined && r.agentId) {
      const lauf: Lauf = {
        id: r.agentId,
        agent: kurzname(e.subagentType),
        beschreibung: (e.description ?? '').slice(0, 80),
        modell: modellname(r.model ?? ''),
        start: Date.now(),
        status: 'laeuft',
      }
      try {
        await update($, laeufe, alt => [...alt.filter(x => x.id !== lauf.id), lauf].slice(-60))
      } catch {
        // Anzeige nicht möglich: Start trotzdem durchlassen.
      }
    }
    return r
  }).catch((_, e, next) => next(e)) // die Tafel darf nie einen Agentenstart verhindern

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const elemente = $.ui.resolve(e) as any
    const { Box, Text } = elemente
    const Svg = e.surface === 'terminal' ? undefined : elemente.Svg
    const alle = await read($, laeufe)
    const t = await read($, tafel)
    const pr = await read($, projekt)
    const testText = await read($, testkurz)
    const rs = await read($, rollen)
    const jetzt = Date.now()
    // Zeichenbalken: im Terminal so breit wie die Tafel, sonst fest (Proportionalschrift)
    const breite = e.surface === 'terminal' ? Math.max(12, Math.min(40, (e.props?.bodyColumns ?? 40) - 12)) : 22
    const aktiv = alle.filter(x => x.status === 'laeuft')
    const lage = zustand(t, aktiv.length)
    const feld = (k: string) => t.kasten.find(([n]) => n === k)?.[1] ?? ''
    const fort = fortschritt(feld('Fortschritt'))
    const weitere = t.kasten.filter(([k]) => !['Fortschritt', 'Phase', 'Vorschau'].includes(k))
    const phase = phaseIndex(feld('Phase'), t.phase, t.durchlauf)
    const vorschau = feld('Vorschau')
    const vorschauLink = /^https:\/\//.test(vorschau) ? vorschau : (/\((https:\/\/[^)\s]+)\)/.exec(vorschau)?.[1] ?? '')
    const { Link } = elemente
    const kurz = (ms: number) => (ms >= 3600000 ? `${Math.floor(ms / 3600000)} h` : dauer(ms))
    const orgDaten: OrgDaten = {
      leiter: '',
      leiterAktiv: aktiv.length > 0 || t.durchlauf,
      gruppen: GRUPPEN.map(([g, rs2]) => [
        g,
        rs2.map((r): Knoten => {
          const l = aktiv.find(x => x.agent === r)
          const st = rs[r]
          if (l) return { rolle: r, zustand: 'arbeitet', ampel: '', info: l.beschreibung, zeit: dauer(jetzt - l.start) }
          // Ergebnisse älter als 12 Stunden gehören zu einem früheren Auftrag
          if (!st || jetzt - st.zeit > 12 * 3600000) return { rolle: r, zustand: 'ruhig', ampel: '', info: '' }
          return st.zustand === 'arbeitet'
            ? { rolle: r, zustand: 'arbeitet', ampel: '', info: st.text, zeit: dauer(jetzt - st.zeit) }
            : { rolle: r, zustand: 'fertig', ampel: st.ampel, info: st.text, zeit: `vor ${kurz(jetzt - st.zeit)}` }
        }),
      ]),
    }

    const abschnitt = (titel: string, anzahl?: number) => (
      <Box marginTop={1} gap={1}>
        <Text size="caption" weight="semibold" color="subtle">
          {titel.toUpperCase()}
        </Text>
        {anzahl !== undefined && (
          <Text size="caption" color="subtle" tabular>
            {String(anzahl)}
          </Text>
        )}
      </Box>
    )
    const zeile = (links: any, rechts: string, key: string) => (
      <Box key={key} justifyContent="space-between" gap={1}>
        <Box flexShrink={1}>{links}</Box>
        <Text size="footnote" color="subtle" tabular>
          {rechts}
        </Text>
      </Box>
    )

    if (Svg !== undefined) {
      const tonVon = (f: string): Ton => (f === 'error' ? 'fehler' : f === 'warning' ? 'warn' : f === 'success' ? (aktiv.length > 0 ? 'aktiv' : 'ok') : 'ruhig')
      const bild: TafelBild = {
        projekt: pr.name,
        zustand: { text: lage.text, ton: tonVon(lage.farbe) },
        phase,
        hinweis:
          t.angehalten !== ''
            ? { ton: 'fehler', titel: 'Deine Entscheidung', text: t.angehalten }
            : phase >= 3
              ? { ton: 'ok', titel: 'Kannst du schon durchklicken', text: vorschauLink !== '' ? 'Die Oberfläche steht, es wird nur noch geprüft. Link unten.' : 'Die Oberfläche steht, es wird nur noch geprüft.' }
              : t.fragen > 0
                ? { ton: 'warn', titel: t.fragen === 1 ? '1 offene Frage an dich' : `${t.fragen} offene Fragen an dich`, text: 'Steht in docs/OFFENE_FRAGEN.md' }
                : t.nurSimon > 0
                  ? { ton: 'ruhig', titel: t.nurSimon === 1 ? '1 Punkt nur für dich' : `${t.nurSimon} Punkte nur für dich`, text: '„Nur Simon“ in docs/OFFENE_FRAGEN.md, hält den Lauf nicht an' }
                  : null,
        jetzt: feld('Jetzt'),
        naechstes: feld('Als Nächstes'),
        fertigBis: feld('Geschätzt fertig'),
        fortschritt: fort,
        org: orgDaten,
        test: testText,
      }
      // Breite aus der Fensterbreite: Desktop meldet ~11 px je Spalte (gemessen 02.12.2026: 39 Spalten ≈ 440 px).
      // Ohne Breite zeichnete die App das Bild winzig; mit zu großer Breite schrumpfte sie es und ließ oben Rand.
      const spalten = Number(e.props?.bodyColumns ?? 0)
      // Lieber etwas schmaler als die Fläche: Ist das Bild breiter, verkleinert die App es und unten bleibt ein leerer Rest.
      const px = spalten > 10 ? Math.max(260, Math.min(900, Math.floor(spalten * 10.4))) : e.surface === 'mobile' ? 330 : 400
      // Als normales Bild (nicht „interaktiv“: das zeichnete in einem Unterfenster falscher Größe), Breite und Höhe exakt.
      // Zeichenfläche 300 breit: Inhalt erscheint größer (Simon: „Inhalt ein bisschen klein“)
      const svgText = tafelSvg(bild, 300, px)
      const hoehe = Number(/ height="(\d+)"/.exec(svgText)?.[1] ?? '0') || undefined
      return (
        <Box flexDirection="column">
          <Svg width={px} height={hoehe} source={svgText} alt={`Dev-Team ${pr.name}: ${lage.text}${phase >= 0 ? ', Phase ' + PHASEN[phase] : ''}, ${aktiv.length} Rollen arbeiten`} />
          {vorschauLink !== '' && (
            <Box paddingX={1}>
              <Link href={vorschauLink} label="Vorschau öffnen →" />
            </Box>
          )}
        </Box>
      )
    }

    return (
      <Box flexDirection="column" paddingX={1}>
        {/* Kopf: Titel und Zustand */}
        <Box justifyContent="space-between" alignItems="center">
          <Text size="heading" weight="bold">
            {pr.name !== '' ? `Dev-Team · ${pr.name}` : 'Dev-Team'}
          </Text>
          <Text weight="semibold" color={lage.farbe}>
            {lage.zeichen} {lage.text}
          </Text>
        </Box>
        {t.durchlauf && (
          <Text size="caption" color="subtle">
            Durchlauf aktiv · arbeitet ohne Nachfragen
          </Text>
        )}

        {/* Wo stehen wir: Phasen-Leiste */}
        {phase >= 0 &&
          (Svg !== undefined ? (
            <Box marginTop={1}>
              <Svg source={phasenSvg(phase)} alt={`Phase: ${PHASEN[phase]}`} />
            </Box>
          ) : (
            <Box marginTop={1}>
              <Text size="footnote" wrap="wrap">
                {PHASEN.map((n, i) => (i < phase ? `✓ ${n}` : i === phase ? `▶ ${n.toUpperCase()}` : `○ ${n}`)).join('  ')}
              </Text>
            </Box>
          ))}

        {/* Ab der Schlussprüfung steht die Oberfläche: Simon kann durchklicken */}
        {(phase >= 3 || vorschau !== '') && (
          <Box flexDirection="column" marginTop={1} borderStyle="round" borderColor={phase >= 3 ? 'success' : 'subtle'} paddingX={1}>
            <Text weight="semibold" color={phase >= 3 ? 'success' : undefined}>
              {phase >= 3 ? 'Kannst du schon durchklicken' : 'Vorschau'}
            </Text>
            {phase >= 3 && (
              <Text size="caption" color="subtle" wrap="wrap">
                Die Oberfläche steht, es wird nur noch geprüft.
              </Text>
            )}
            {vorschauLink !== '' ? (
              <Link href={vorschauLink} label="Jetzt ansehen →" />
            ) : vorschau !== '' ? (
              <Text size="footnote" wrap="wrap">
                {vorschau}
              </Text>
            ) : (
              <Text size="caption" color="subtle">
                Noch kein Vorschau-Link im Stand-Kasten
              </Text>
            )}
          </Box>
        )}

        {/* Braucht dich: die wichtigste Nachricht steht immer oben */}
        {(t.angehalten !== '' || t.fragen > 0) && (
          <Box flexDirection="column" marginTop={1} borderStyle="round" borderColor={t.angehalten !== '' ? 'error' : 'warning'} paddingX={1}>
            {t.angehalten !== '' && (
              <Text size="caption" weight="semibold" color="error">
                DEINE ENTSCHEIDUNG
              </Text>
            )}
            {t.angehalten !== '' && (
              <Text weight="semibold" wrap="wrap">
                {t.angehalten}
              </Text>
            )}
            {t.fragen > 0 && (
              <Text color="warning" weight="semibold">
                {t.fragen === 1 ? '1 offene Frage an dich' : `${t.fragen} offene Fragen an dich`}
              </Text>
            )}
            {t.fragen > 0 && (
              <Text size="caption" color="subtle">
                docs/OFFENE_FRAGEN.md
              </Text>
            )}
          </Box>
        )}
        {t.nurSimon > 0 && t.angehalten === '' && t.fragen === 0 && (
          <Box flexDirection="column" marginTop={1} borderStyle="round" borderColor="subtle" paddingX={1}>
            <Text weight="semibold">{t.nurSimon === 1 ? '1 Punkt nur für dich' : `${t.nurSimon} Punkte nur für dich`}</Text>
            <Text size="caption" color="subtle">
              „Nur Simon“ in docs/OFFENE_FRAGEN.md · hält den Lauf nicht an
            </Text>
          </Box>
        )}

        {/* Fortschritt */}
        {fort !== null && abschnitt('Fortschritt')}
        {fort !== null && (
          <Box gap={1} alignItems="center">
            <Text color={t.angehalten !== '' ? 'error' : 'success'}>{balken(fort.anteil, breite)}</Text>
            <Text size="footnote" weight="semibold" tabular>
              {fort.text}
            </Text>
          </Box>
        )}

        {/* Stand-Kasten */}
        {weitere.length > 0 && abschnitt('Stand')}
        {weitere.map(([k, v]) => (
          <Box key={'k-' + k} flexDirection="column">
            <Text size="caption" color="subtle">
              {k}
            </Text>
            <Text wrap="wrap">{v}</Text>
          </Box>
        ))}
        {weitere.length === 0 && t.phase !== '' && (
          <Text wrap="wrap" color="subtle">
            {t.phase}
          </Text>
        )}

        {/* Organigramm: Projektleiter oben, darunter die Bereiche mit ihren Rollen */}
        {abschnitt('Team')}
        {Svg !== undefined ? (
          <Svg source={organigrammSvg(orgDaten)} alt={`Organigramm: ${aktiv.length} Rollen arbeiten gerade`} isInteractive />
        ) : (
          <Box flexDirection="column">
          <Box flexDirection="column" borderStyle="round" borderColor={aktiv.length > 0 || t.durchlauf ? 'claude' : 'subtle'} paddingX={1}>
            <Box justifyContent="space-between" gap={1}>
              <Text weight="bold">
                <Text color={aktiv.length > 0 || t.durchlauf ? 'claude' : 'subtle'}>● </Text>Projektleiter
              </Text>
              <Text size="footnote" color="subtle">
                {aktiv.length > 0 ? `führt ${aktiv.length}` : 'baut selbst'}
              </Text>
            </Box>
            {feld('Jetzt') !== '' && (
              <Text size="footnote" color="subtle" wrap="wrap">
                {feld('Jetzt')}
              </Text>
            )}
          </Box>
          <Text color="subtle"> │</Text>
          {GRUPPEN.map(([gruppe, mitglieder], gi) => {
            const live = (r: string) => aktiv.find(x => x.agent === r)
            const zeigen = mitglieder.filter(r => live(r) || rs[r])
            const ruhig = mitglieder.filter(r => !live(r) && !rs[r])
            const letzte = gi === GRUPPEN.length - 1
            return (
              <Box key={'g-' + gruppe} flexDirection="column">
                <Text>
                  <Text color="subtle">{letzte ? ' └─ ' : ' ├─ '}</Text>
                  <Text size="caption" weight="semibold" color="subtle">
                    {gruppe.toUpperCase()}
                  </Text>
                </Text>
                {zeigen.map(r => {
                  const l = live(r)
                  const st = rs[r]
                  const arbeitet = l !== undefined || st?.zustand === 'arbeitet'
                  const farbe = arbeitet ? 'claude' : st?.ampel === '🔴' ? 'error' : st?.ampel === '🟡' ? 'warning' : 'success'
                  const zeichen = arbeitet ? '●' : st?.ampel === '🔴' ? '✗' : '✓'
                  const seit = l ? jetzt - l.start : st ? jetzt - st.zeit : 0
                  const was = l ? l.beschreibung : st?.text ?? ''
                  return (
                    <Box key={'r-' + r} flexDirection="column" marginLeft={4}>
                      <Box justifyContent="space-between" gap={1}>
                        <Text wrap="truncate-end">
                          <Text color={farbe}>{zeichen} </Text>
                          <Text weight={arbeitet ? 'bold' : 'regular'}>{r}</Text>
                          {l && <Text color="subtle"> · {l.modell}</Text>}
                        </Text>
                        <Text size="footnote" color="subtle" tabular>
                          {arbeitet ? dauer(seit) : `vor ${dauer(seit)}`}
                        </Text>
                      </Box>
                      {was !== '' && (
                        <Text size="footnote" color="subtle" wrap={arbeitet ? 'wrap' : 'truncate-end'}>
                          {'   '}
                          {was}
                        </Text>
                      )}
                    </Box>
                  )
                })}
                {ruhig.length > 0 && (
                  <Text size="footnote" color="subtle" wrap="wrap">
                    {'    ○ '}
                    {ruhig.join(' · ')}
                  </Text>
                )}
              </Box>
            )
          })}
          </Box>
        )}

        {/* Sperren und Warnungen */}
        {t.sperren.length > 0 && (
          <Box flexDirection="column" marginTop={1} borderStyle="round" borderColor="warning" paddingX={1}>
            <Text size="caption" weight="semibold" color="warning">
              SPERREN UND WARNUNGEN
            </Text>
            {t.sperren.map((z, i) => (
              <Text key={'s-' + i} size="footnote" wrap="truncate-end">
                {z}
              </Text>
            ))}
          </Box>
        )}

        {/* Tests */}
        {t.test !== '' && abschnitt('Tests')}
        {t.test !== '' && (
          <Text size="footnote" wrap="truncate-end">
            {t.test}
          </Text>
        )}
      </Box>
    )
  })
}
