// Interne Sätze auf Kundenseiten (Routen-Seite, Brandbook) finden. Kritik c2: „Simon war nicht erreichbar“ stand im
// Kopf der Kundenseite. Was der Kunde sieht, nennt weder Training, Probelauf, Prüfskripte noch Simon als Abwesenden.
// Aufruf als Modul (handy_pruefen.mjs) oder: node intern.mjs <seite.html>  → Exit 1 bei Treffern.
import fs from "node:fs";

export const INTERN = [
  [/\bTraining\b|\bTrainingslauf/i, "„Training“"],
  [/\bProbe(lauf|arbeit)\b/i, "„Probelauf/Probearbeit“"],
  [/\bTestfall\b|\bEval\b/i, "„Testfall/Eval“"],
  [/\bnicht erreichbar\b/i, "„nicht erreichbar“ (neutral: „Name ist ein Platzhalter-Vorschlag“)"],
  [/\bSimon\b/, "Simons Name (Kundenseite spricht den Kunden an, nicht Simon)"],
  [/\b(Claude|Agent|Unteragent|Skill|Prompt)\b/, "Werkzeug-Begriffe (Claude, Agent, Skill, Prompt)"],
  [/\bci-kritiker\b|\bSelbstprüfung\b|\bKritik ausstehend\b/i, "interner Prüfstand (Kritiker/Selbstprüfung)"],
  [/logo_pruefen|mockups\.mjs|handy_pruefen|einbetten\.py|\bP0\b|\bP1\b/, "Prüfskript-Begriffe (P0, logo_pruefen …)"],
  [/\bTODO\b|\bFIXME\b|\bLorem ipsum\b/i, "Bau-Reste (TODO, Lorem ipsum)"],
];

export function sichtbarerText(html) {
  return html
    .replace(/<(script|style|svg|template)[\s\S]*?<\/\1>/gi, " ")
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ");
}

export function interneSaetze(text) {
  const funde = [];
  for (const [re, name] of INTERN) {
    const m = text.match(re);
    if (m) {
      const i = Math.max(0, m.index - 40);
      funde.push(`${name}: „…${text.slice(i, m.index + m[0].length + 40).trim()}…“`);
    }
  }
  return funde;
}

if (process.argv[1]?.endsWith("intern.mjs")) {
  const f = interneSaetze(sichtbarerText(fs.readFileSync(process.argv[2], "utf8")));
  for (const x of f) console.log("FEHLER: interner Satz auf der Kundenseite –", x);
  process.exit(f.length ? 1 : 0);
}
