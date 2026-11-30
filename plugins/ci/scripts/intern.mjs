// Interne Sätze auf Kundenseiten (Routen-Seite, Brandbook) finden. Kritik c2: „Simon war nicht erreichbar“ stand im
// Kopf der Kundenseite. Kritik Runde 2 (Holzmann): Prüfvokabeln („Markentausch-Test … bestanden“), Bau-Historie
// („drei statt vier Bretter“, „jetzt einfach genug“), Arbeitsanweisungen („am eigenen Rechner nachholen (etwa
// 10 Minuten)“) und unbelegte Wettbewerbsbehauptungen („Wettbewerber tragen es nicht“). Die Kundenseite erklärt Idee,
// Herkunft und Anwendung; Prüfergebnisse gehören nach arbeit/. Kritik Runde 3: auch „Geprüft: klein lesbar, einfarbig
// nutzbar“ ist ein Selbsturteil – die Kundenseite urteilt nie über sich selbst; sachlich: „16, 32 und 64 Pixel,
// einfarbig und negativ“.
// Aufruf als Modul (handy_pruefen.mjs) oder: node intern.mjs <seite.html>  → Exit 1 bei Treffern.
// Wettbewerbsaussagen sind erlaubt, wenn neben der Seite ein Bildblatt liegt (arbeit/wettbewerb/ mit Dateien).
import fs from "node:fs";
import path from "node:path";

const ZAHL = "(?:ein|eine|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|\\d+)";

export const INTERN = [
  [/\bTraining\b|\bTrainingslauf/i, "„Training“"],
  [/\bProbe(lauf|arbeit)\b/i, "„Probelauf/Probearbeit“"],
  [/\bTestfall\b|\bEval\b/i, "„Testfall/Eval“"],
  [/\bnicht erreichbar\b/i, "„nicht erreichbar“ (neutral: „Name ist ein Platzhalter-Vorschlag“)"],
  [/\bSimon\b/, "Simons Name (Kundenseite spricht den Kunden an, nicht Simon)"],
  [/\b(Claude|Agent|Unteragent|Skill|Prompt)\b/, "Werkzeug-Begriffe (Claude, Agent, Skill, Prompt)"],
  [/\bci-kritiker\b|\bSelbstprüfung\b|\bKritik ausstehend\b|\bKritiker\b/i, "interner Prüfstand (Kritiker/Selbstprüfung)"],
  [/logo_pruefen|mockups\.mjs|handy_pruefen|einbetten\.py|\bP\d{1,2}\b|Prüfskript|Prüfbild/, "Prüfskript-Begriffe (P0, P1, Prüfskript …)"],
  [/\bTODO\b|\bFIXME\b|\bLorem ipsum\b/i, "Bau-Reste (TODO, Lorem ipsum)"],
  // Prüfvokabeln (Kritik Runde 2)
  [/Markentausch|Merk-?Test|Verwechslungs?test|Was ein Fremder liest|PowerPoint-Test|Baukasten-Test/i, "Prüfvokabel (Markentausch-, Merk-, Verwechslungstest) – in Kundensprache: „Warum nur Holzmann“"],
  [/\b(knapp |nicht )?bestanden\b|\bdurchgefallen\b/i, "Selbsturteil „bestanden“ – Prüfergebnisse gehören nach arbeit/"],
  [/\b\d+[ -]?px[- ]?(Test|Probe|Prüfung)\b|\bbei \d+ ?px (gut |noch |nicht )?(lesbar|erkennbar)\b.{0,20}(Ergebnis|ok|✓)/i, "Prüfergebnis-Zeile (16-px-Test) – neutral: „16, 32 und 64 Pixel“"],
  // Selbsturteile (Kritik Runde 3): die Seite beschreibt, was zu sehen ist, und bewertet es nicht
  [/\b(Geprüft|Getestet|Überprüft|Erprobt)\s*:|\b(geprüft|getestet) und (für )?(gut|tauglich|lesbar|nutzbar|in Ordnung)\b/i, "Selbsturteil „Geprüft: …“ – sachlich beschreiben: „16, 32 und 64 Pixel, einfarbig und negativ“"],
  [/\b(klein|gut|sicher|einwandfrei|problemlos|bestens|sauber|auch klein|noch) (lesbar|nutzbar|erkennbar|einsetzbar|tauglich)\b|\b(funktioniert|trägt|besteht|hält) (auch |noch |sicher |problemlos )?(klein|einfarbig|bei \d+ ?(px|Pixel|mm))\b|\b(stick|druck|gravur)tauglich\b|\b(lesbar|nutzbar|erkennbar) (ab|bis|bei) \d+ ?(px|Pixel|mm)\b/i, "Selbsturteil („klein lesbar“, „funktioniert einfarbig“) – zeigen statt behaupten; das Urteil fällt der Kunde"],
  // Bau-Historie
  [new RegExp(`\\b${ZAHL}\\s+statt\\s+${ZAHL}\\b`, "i"), "Bau-Historie („drei statt vier …“) – der Kunde sieht nur das Ergebnis"],
  [/\b(jetzt|nun) (einfach|einfacher|sauber|sauberer|klarer|lesbar|besser) genug\b|\bjetzt einfach genug\b/i, "Bau-Historie („jetzt einfach genug“)"],
  [/\bRunde \d\b|\b(erste|zweite|dritte|letzte|vorige)n? Runde\b|\bnachgebessert\b|\bnach (der )?Kritik\b|\bvorher war\b|\bfrüher(e)? Fassung\b/i, "Bau-Historie (Runde, nachgebessert, nach Kritik)"],
  // Arbeitsanweisungen
  [/\bnachholen\b|\bam eigenen Rechner\b|\bnoch zu erledigen\b/i, "Arbeitsanweisung („nachholen“, „am eigenen Rechner“) – neutral: „Markenrecherche folgt vor der Freigabe.“"],
  [/\b(etwa|ca\.|rund) \d+ ?(min|Min\.|Minuten)\b/i, "Arbeitsanweisung mit Zeitangabe („etwa 10 Minuten“)"],
];

// Unbelegte Wettbewerbsbehauptungen: nur mit Bildblatt in arbeit/wettbewerb/ erlaubt
export const WETTBEWERB = [
  /\b(Wettbewerber|Mitbewerber|Konkurrenz|Konkurrenten|andere[nr]? (Schreinereien|Betriebe|Firmen)|Betriebe im Umkreis)\b[^.!?]{0,60}\b(nicht|kein|keine|keiner|nie|niemand|selten|unüblich)\b/i,
  /\b(kein|keine|keiner|niemand)\b[^.!?]{0,30}\b(Wettbewerber|Mitbewerber|Konkurrent|andere Schreinerei|Schreinerei im Umkreis)\b/i,
  /\b(einzigartig|als einzige[rs]?|unverwechselbar am Markt|gibt es sonst nirgends)\b/i,
];

export function sichtbarerText(html) {
  return html
    .replace(/<(script|style|svg|template)[\s\S]*?<\/\1>/gi, " ")
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ");
}

function auszug(text, m) {
  const i = Math.max(0, m.index - 40);
  return `„…${text.slice(i, m.index + m[0].length + 40).trim()}…“`;
}

// Liegt neben der Seite (in einem übergeordneten arbeit/) ein Wettbewerber-Bildblatt?
export function wettbewerbBelegt(seitenPfad) {
  let d = path.dirname(path.resolve(seitenPfad));
  for (let i = 0; i < 6; i++) {
    for (const k of [path.join(d, "wettbewerb"), path.join(d, "arbeit", "wettbewerb")]) {
      try { if (fs.readdirSync(k).some((n) => !n.startsWith("."))) return true; } catch {}
    }
    const hoch = path.dirname(d);
    if (hoch === d) break;
    d = hoch;
  }
  return false;
}

// Blindtest-Stand (0.5.0, Kritik Runde 4: C stand trotz ok:false mit „Pfeil/Play“ auf der Seite). Nur für Aufträge mit
// arbeit/routen/<r>/logo/. Fehlt arbeit/blindtest/ergebnis.json, ist es „ausstehend“, älter als ein Logo oder hat eine
// noch vorhandene Route einen P0-Treffer → Fehlermeldungen. (einbetten.py prüft genauer: welche Route auf der Seite steht.)
export function blindtestStand(seitenPfad) {
  let d = path.dirname(path.resolve(seitenPfad)), arbeit = null;
  for (let i = 0; i < 6 && !arbeit; i++) {
    if (path.basename(d) === "arbeit") arbeit = d;
    else if (fs.existsSync(path.join(d, "arbeit", "routen"))) arbeit = path.join(d, "arbeit");
    const hoch = path.dirname(d);
    if (hoch === d) break;
    d = hoch;
  }
  if (!arbeit) return [];
  const rd = path.join(arbeit, "routen");
  let routen = [];
  try { routen = fs.readdirSync(rd).filter((r) => fs.existsSync(path.join(rd, r, "logo"))); } catch {}
  if (!routen.length) return [];
  let neuLogo = 0;
  for (const r of routen) for (const n of fs.readdirSync(path.join(rd, r, "logo"))) if (n.endsWith(".svg")) neuLogo = Math.max(neuLogo, fs.statSync(path.join(rd, r, "logo", n)).mtimeMs);
  const ej = path.join(arbeit, "blindtest", "ergebnis.json");
  let e;
  try { e = JSON.parse(fs.readFileSync(ej, "utf8")); } catch { return ["Blindtest fehlt (arbeit/blindtest/ergebnis.json) – vor dem Seitenbau"]; }
  if (e.ausstehend) return ["Blindtest ausstehend – vor dem Seitenbau startet die Hauptsitzung ci-blindtest"];
  if ((e.zeit || 0) * 1000 + 1000 < neuLogo) return ["Blindtest älter als die Logos – neu blindtesten"];
  const p0 = (e.treffer || []).filter((t) => (t.schwere || "P0") === "P0" && (!t.route || routen.includes(t.route)));
  return p0.length ? [`Blindtest-P0 bei Route ${[...new Set(p0.map((t) => t.route || "?"))].join(", ")} („${p0[0].wort}“) – Route ändern oder von der Seite nehmen`] : [];
}

export function interneSaetze(text, { wettbewerb = false } = {}) {
  const funde = [];
  for (const [re, name] of INTERN) {
    const m = text.match(re);
    if (m) funde.push(`${name}: ${auszug(text, m)}`);
  }
  if (!wettbewerb) {
    for (const re of WETTBEWERB) {
      const m = text.match(re);
      if (m) { funde.push(`unbelegte Wettbewerbsbehauptung (kein Bildblatt in arbeit/wettbewerb/): ${auszug(text, m)}`); break; }
    }
  }
  return funde;
}

if (process.argv[1]?.endsWith("intern.mjs")) {
  const seite = process.argv[2];
  const f = interneSaetze(sichtbarerText(fs.readFileSync(seite, "utf8")), { wettbewerb: wettbewerbBelegt(seite) });
  for (const x of f) console.log("FEHLER: interner Satz auf der Kundenseite –", x);
  process.exit(f.length ? 1 : 0);
}
