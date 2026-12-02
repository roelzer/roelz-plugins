import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Lauf, Rolle, Tafel } from '../types'

const PANE = 'dev-team-tafel'
const TITEL = 'Dev-Team'
const leer: Tafel = { kasten: [], angehalten: '', durchlauf: false, fragen: 0, nurSimon: 0, phase: '', ampel: '', test: '', ergebnisse: [], sperren: [] }

const laeufe = atom({ plugin: 'dev-team-tafel', key: 'laeufe' } as const, [] as Lauf[], { shape: 'laeufe-1' })
const tafel = atom({ plugin: 'dev-team-tafel', key: 'tafel' } as const, leer, { shape: 'tafel-3' })
/** Ordner des Projekts relativ zum Arbeitsordner ('' = der Arbeitsordner selbst) und sein Name für den Kopf. */
const rollen = atom({ plugin: 'dev-team-tafel', key: 'rollen' } as const, {} as Record<string, Rolle>, { shape: 'rollen-1' })

/** Organigramm: wer gehört wohin. Der Projektleiter steht oben. */
export const GRUPPEN: [string, string[]][] = [
  ['Planung', ['architekt', 'kritiker', 'rechercheur']],
  ['Bauen', ['entwickler', 'designer']],
  ['Prüfen', ['tester', 'reviewer', 'fachpruefer', 'sicherheitspruefer', 'produktpruefer', 'angreifer']],
  ['Beraten', ['gastgeber', 'fachexperte', 'pragmatiker', 'langfrist-architekt', 'auditor']],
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
    .map(m => [m[1].trim(), m[2].trim().slice(0, 160)] as [string, string])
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

const projektSuchen = async ($: any): Promise<{ ordner: string; name: string }> => {
  if (await da($, '.claude/dev-team.json')) return { ordner: '', name: '' }
  if (gefolgt !== '') return { ordner: gefolgt, name: gefolgt.split('/').pop() ?? gefolgt }
  if (Date.now() - gesucht < 60000) return await read($, projekt)
  gesucht = Date.now()
  let eintraege: { name: string; kind: string }[] = []
  try {
    eintraege = await $.fs.list()
  } catch {
    return { ordner: '', name: '' }
  }
  const kandidaten: { name: string; zeit: number }[] = []
  for (const e of eintraege.filter(x => x.kind === 'dir' && !x.name.startsWith('.')).slice(0, 40)) {
    if (!(await da($, `${e.name}/.claude/dev-team.json`))) continue
    kandidaten.push({ name: e.name, zeit: letzteArbeit(await lies($, `${e.name}/docs/AGENTEN_LOG.md`)) })
  }
  const name = waehleProjekt(kandidaten)
  return { ordner: name, name }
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

// Organigramm als Grafik (App, Desktop, VS Code); das Terminal bekommt die Textfassung.
export type Knoten = { rolle: string; zustand: 'arbeitet' | 'fertig' | 'ruhig'; ampel: string; info: string }
export type OrgDaten = { leiter: string; leiterAktiv: boolean; gruppen: [string, Knoten[]][] }

const ANZEIGE: Record<string, string> = {
  architekt: 'Architekt', kritiker: 'Kritiker', rechercheur: 'Rechercheur', entwickler: 'Entwickler', designer: 'Designer',
  tester: 'Tester', reviewer: 'Reviewer', fachpruefer: 'Fachprüfer', sicherheitspruefer: 'Sicherheit', produktpruefer: 'Produkt',
  angreifer: 'Angreifer', gastgeber: 'Gastgeber', fachexperte: 'Fachexperte', pragmatiker: 'Pragmatiker',
  'langfrist-architekt': 'Langfrist', auditor: 'Auditor',
}
export const anzeigeName = (r: string) => ANZEIGE[r] ?? r.charAt(0).toUpperCase() + r.slice(1)

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
const breiteText = (s: string, px: number) => Math.ceil(s.length * px * 0.56)
const kuerzen = (s: string, max: number) => (s.length > max ? s.slice(0, max - 1) + '…' : s)

export const organigrammSvg = (d: OrgDaten, W = 360): string => {
  const pad = 8
  const teile: string[] = []
  let y = pad
  // Projektleiter-Karte
  const lh = d.leiter !== '' ? 58 : 40
  teile.push(`<rect x="${pad}" y="${y}" width="${W - 2 * pad}" height="${lh}" rx="12" class="${d.leiterAktiv ? 'karte aktiv' : 'karte'}"/>`)
  teile.push(`<circle cx="${pad + 18}" cy="${y + 20}" r="5" class="${d.leiterAktiv ? 'punkt-aktiv' : 'punkt-ruhig'}">${d.leiterAktiv ? '<animate attributeName="opacity" values="1;.35;1" dur="1.6s" repeatCount="indefinite"/>' : ''}</circle>`)
  teile.push(`<text x="${pad + 32}" y="${y + 24}" class="titel">Projektleiter</text>`)
  if (d.leiter !== '') teile.push(`<text x="${pad + 32}" y="${y + 43}" class="info">${esc(kuerzen(d.leiter, 52))}</text>`)
  const stammX = pad + 18
  y += lh
  const stammStart = y
  // Gruppen
  const kartenX = pad + 30
  const kartenW = W - kartenX - pad
  let stammEnde = y
  for (const [gruppe, knoten] of d.gruppen) {
    y += 12
    // Pillen umbrechen
    const zeilen: { k: Knoten; x: number; w: number; z: number }[] = []
    let x = 12, z = 0
    const rang = { arbeitet: 0, fertig: 1, ruhig: 2 } as const
    const sortiert = [...knoten].sort((a, b) => rang[a.zustand] - rang[b.zustand])
    for (const k of sortiert) {
      const name = anzeigeName(k.rolle)
      const w = breiteText(name, 12) + (k.zustand === 'ruhig' ? 20 : 30)
      if (x + w > kartenW - 12 && x > 12) { z++; x = 12 }
      zeilen.push({ k, x, w, z })
      x += w + 6
    }
    const anzahlZeilen = zeilen.length ? z + 1 : 0
    const details = sortiert.filter(k => k.zustand !== 'ruhig' && k.info !== '')
    const h = 30 + anzahlZeilen * 30 + details.length * 17 + (details.length ? 4 : 0)
    const aktiv = knoten.some(k => k.zustand === 'arbeitet')
    // Verbindung vom Stamm
    teile.push(`<path d="M${stammX} ${y + 16} H${kartenX}" class="linie${aktiv ? ' linie-aktiv' : ''}"/>`)
    stammEnde = y + 16
    teile.push(`<rect x="${kartenX}" y="${y}" width="${kartenW}" height="${h}" rx="12" class="${aktiv ? 'karte aktiv' : 'karte'}"/>`)
    teile.push(`<text x="${kartenX + 12}" y="${y + 20}" class="gruppe">${esc(gruppe.toUpperCase())}</text>`)
    for (const { k, x: px, w, z: pz } of zeilen) {
      const py = y + 30 + pz * 30
      const name = anzeigeName(k.rolle)
      const cls = k.zustand === 'arbeitet' ? 'pille pille-aktiv' : k.zustand === 'fertig' ? 'pille pille-fertig' : 'pille pille-ruhig'
      teile.push(`<rect x="${kartenX + px}" y="${py}" width="${w}" height="24" rx="12" class="${cls}"/>`)
      if (k.zustand !== 'ruhig') {
        const pk = k.zustand === 'arbeitet' ? 'punkt-aktiv' : k.ampel === '🔴' ? 'punkt-rot' : k.ampel === '🟡' ? 'punkt-gelb' : 'punkt-gruen'
        teile.push(`<circle cx="${kartenX + px + 13}" cy="${py + 12}" r="4" class="${pk}">${k.zustand === 'arbeitet' ? '<animate attributeName="r" values="4;5.5;4" dur="1.4s" repeatCount="indefinite"/>' : ''}</circle>`)
      }
      teile.push(`<text x="${kartenX + px + (k.zustand === 'ruhig' ? 10 : 22)}" y="${py + 16}" class="${k.zustand === 'arbeitet' ? 'name-aktiv' : k.zustand === 'fertig' ? 'name' : 'name-ruhig'}">${esc(name)}</text>`)
    }
    let dy = y + 30 + anzahlZeilen * 30 + 10
    for (const k of details) {
      teile.push(`<text x="${kartenX + 12}" y="${dy}" class="info"><tspan class="info-name">${esc(anzeigeName(k.rolle))}</tspan>  ${esc(kuerzen(k.info, 44))}</text>`)
      dy += 17
    }
    y += h
  }
  teile.unshift(`<path d="M${stammX} ${stammStart} V${stammEnde}" class="linie"/>`)
  const H = y + pad
  const stil = `
  .karte{fill:#fff;stroke:#e4e2dc;stroke-width:1}
  .aktiv{stroke:#d97757;stroke-width:1.5}
  .linie{stroke:#d6d3cc;stroke-width:1.5;fill:none}
  .linie-aktiv{stroke:#d97757}
  .titel{font:600 14px system-ui,-apple-system,Segoe UI,sans-serif;fill:#1f1e1d}
  .gruppe{font:600 10.5px system-ui,-apple-system,Segoe UI,sans-serif;letter-spacing:.08em;fill:#8a8780}
  .info{font:400 11.5px system-ui,-apple-system,Segoe UI,sans-serif;fill:#6b6862}
  .info-name{font-weight:600;fill:#3d3b37}
  .pille-aktiv{fill:#fbeee8;stroke:#d97757;stroke-width:1.2}
  .pille-fertig{fill:#f5f4f0;stroke:#e4e2dc}
  .pille-ruhig{fill:none;stroke:#e9e7e1;stroke-dasharray:3 3}
  .name{font:500 12px system-ui,-apple-system,Segoe UI,sans-serif;fill:#3d3b37}
  .name-aktiv{font:600 12px system-ui,-apple-system,Segoe UI,sans-serif;fill:#b5532f}
  .name-ruhig{font:400 12px system-ui,-apple-system,Segoe UI,sans-serif;fill:#a8a59e}
  .punkt-aktiv{fill:#d97757}.punkt-ruhig{fill:#c9c6bf}.punkt-gruen{fill:#3f9b5f}.punkt-gelb{fill:#d4a72c}.punkt-rot{fill:#d1453b}
  @media (prefers-color-scheme: dark){
    .karte{fill:#262624;stroke:#3a3936}.aktiv{stroke:#d97757}
    .linie{stroke:#4a4844}.titel{fill:#f0eee9}.gruppe{fill:#8f8c85}.info{fill:#a3a09a}.info-name{fill:#d8d5cf}
    .pille-aktiv{fill:#3b2a23}.pille-fertig{fill:#302f2c;stroke:#45433f}.pille-ruhig{stroke:#3f3d39}
    .name{fill:#dcd9d3}.name-aktiv{fill:#f0a284}.name-ruhig{fill:#76736d}
  }`
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%"><style>${stil}</style>${teile.join('')}</svg>`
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

/** Phasen-Leiste als Grafik: erledigt = gefüllt, aktuell = Ring mit Puls, offen = leer. */
export const phasenSvg = (aktuell: number, W = 360): string => {
  const pad = 22
  const schritt = (W - 2 * pad) / (PHASEN.length - 1)
  const teile: string[] = []
  teile.push(`<path d="M${pad} 14 H${W - pad}" class="bahn"/>`)
  if (aktuell > 0) teile.push(`<path d="M${pad} 14 H${pad + schritt * Math.min(aktuell, PHASEN.length - 1)}" class="bahn-fertig"/>`)
  PHASEN.forEach((name, i) => {
    const x = pad + schritt * i
    const cls = i < aktuell ? 'fertig' : i === aktuell ? 'jetzt' : 'offen'
    if (i === aktuell) teile.push(`<circle cx="${x}" cy="14" r="10" class="halo"><animate attributeName="r" values="8;12;8" dur="1.8s" repeatCount="indefinite"/><animate attributeName="opacity" values=".5;0;.5" dur="1.8s" repeatCount="indefinite"/></circle>`)
    teile.push(`<circle cx="${x}" cy="14" r="${i === aktuell ? 7 : 5.5}" class="${cls}"/>`)
    if (i < aktuell) teile.push(`<path d="M${x - 2.6} 14.2 l1.9 1.9 l3.4 -3.6" class="haken"/>`)
    const anker = i === 0 ? 'start' : i === PHASEN.length - 1 ? 'end' : 'middle'
    const tx = i === 0 ? x - 6 : i === PHASEN.length - 1 ? x + 6 : x
    // Beschriftung abwechselnd in zwei Reihen, damit lange Namen nicht zusammenstoßen
    teile.push(`<text x="${tx}" y="${i % 2 === 0 ? 38 : 54}" text-anchor="${anker}" class="${i === aktuell ? 'name-jetzt' : 'name'}">${name}</text>`)
  })
  const stil = `
  .bahn{stroke:#e4e2dc;stroke-width:2.5;stroke-linecap:round}.bahn-fertig{stroke:#3f9b5f;stroke-width:2.5;stroke-linecap:round}
  .fertig{fill:#3f9b5f}.jetzt{fill:#d97757}.offen{fill:#fff;stroke:#d6d3cc;stroke-width:1.5}.halo{fill:#d97757}
  .haken{stroke:#fff;stroke-width:1.6;fill:none;stroke-linecap:round;stroke-linejoin:round}
  .name{font:500 10.5px system-ui,-apple-system,Segoe UI,sans-serif;fill:#8a8780}
  .name-jetzt{font:700 11px system-ui,-apple-system,Segoe UI,sans-serif;fill:#b5532f}
  @media (prefers-color-scheme: dark){.bahn{stroke:#3a3936}.offen{fill:#262624;stroke:#4a4844}.name{fill:#8f8c85}.name-jetzt{fill:#f0a284}}`
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} 60" width="100%"><style>${stil}</style>${teile.join('')}</svg>`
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
    const orgDaten: OrgDaten = {
      leiter: feld('Jetzt'),
      leiterAktiv: aktiv.length > 0 || t.durchlauf,
      gruppen: GRUPPEN.map(([g, rs2]) => [
        g,
        rs2.map((r): Knoten => {
          const l = aktiv.find(x => x.agent === r)
          const st = rs[r]
          if (l) return { rolle: r, zustand: 'arbeitet', ampel: '', info: `${l.beschreibung} · ${dauer(jetzt - l.start)}` }
          if (!st) return { rolle: r, zustand: 'ruhig', ampel: '', info: '' }
          return st.zustand === 'arbeitet'
            ? { rolle: r, zustand: 'arbeitet', ampel: '', info: `${st.text} · ${dauer(jetzt - st.zeit)}` }
            : { rolle: r, zustand: 'fertig', ampel: st.ampel, info: `${st.text} · vor ${dauer(jetzt - st.zeit)}` }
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
