#!/usr/bin/env node
// Rechtsseiten ohne Browser prüfen (wissen/recht.md, Abschnitte 1 und 3) – keine Rechtsberatung.
// Aufruf: node recht.mjs <ordner mit den HTML-Dateien>   → Lücken auf stdout, Exit 1 bei Lücken.
// Genutzt von pruefen.mjs (P0) und hooks/abschluss.mjs. Ohne Abhängigkeiten, läuft auch ohne Netz und ohne Playwright.
// Anlass: großer Vergleich 05.12.2026 – alle drei Dev-Team-Seiten hatten kein Beschwerderecht in der Datenschutzerklärung.
import fs from "node:fs";
import path from "node:path";

// Pflichtpunkte einer Datenschutzerklärung (Art. 13 DSGVO). Je Punkt: Name und Suchmuster im sichtbaren Text.
export const DATENSCHUTZ_PUNKTE = [
  ["Verantwortlicher", /verantwortlich/i],
  ["Zwecke und Rechtsgrundlagen (Art. 6 DSGVO)", /rechtsgrundlage|art\.?\s*6\b/i],
  ["Empfänger bzw. Hosting", /hosting|hoster|webspace|server|empfänger|auftragsverarbeit/i],
  ["Speicherdauer", /speicherdauer|gespeichert|gelöscht|löschfrist/i],
  ["Betroffenenrechte (Auskunft, Berichtigung, Löschung, Widerspruch …)", /auskunft[\s\S]*(berichtigung|löschung)|(berichtigung|löschung)[\s\S]*auskunft/i],
  ["Beschwerderecht bei einer Datenschutz-Aufsichtsbehörde (Art. 77 DSGVO)", /beschwerde[\s\S]{0,200}aufsicht|aufsicht[\s\S]{0,200}beschwerde|art\.?\s*77\b/i],
  ["Widerruf einer Einwilligung (Art. 7 Abs. 3 DSGVO)", /widerruf/i],
  ["Kontakt per E-Mail, Telefon oder Formular", /e-?mail|kontaktformular|kontaktaufnahme/i],
  ["Cookies und Tracking (auch „keine“)", /cookie/i],
];

export const IMPRESSUM_PUNKTE = [
  ["Anschrift mit Postleitzahl", /\b\d{5}\b|\[(plz|anschrift|adresse)/i],
  ["E-Mail-Adresse", /@|mailto:|\[e-?mail/i],
];

export function sichtbarerText(html) {
  return html.replace(/<(script|style|noscript)[\s\S]*?<\/\1>/gi, " ").replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<a\s[^>]*href=["']mailto:[^"']*["'][^>]*>/gi, " mailto: ").replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/\s+/g, " ");
}

function htmlDateien(ordner, tiefe = 0, liste = []) {
  if (tiefe > 3 || !fs.existsSync(ordner)) return liste;
  for (const e of fs.readdirSync(ordner, { withFileTypes: true })) {
    if (["node_modules", ".git", "arbeit", "vendor"].includes(e.name)) continue;
    const p = path.join(ordner, e.name);
    if (e.isDirectory()) htmlDateien(p, tiefe + 1, liste);
    else if (/\.html?$/i.test(e.name)) liste.push(p);
  }
  return liste;
}

// Findet den Text einer Rechtsseite: eigene Datei (datenschutz.html, impressum.html …) oder ein Abschnitt mit
// passender Überschrift auf einer anderen Seite.
function seitenText(dateien, name) {
  const datei = dateien.find((d) => new RegExp(name, "i").test(path.basename(d)));
  if (datei) return sichtbarerText(fs.readFileSync(datei, "utf8"));
  for (const d of dateien) {
    const html = fs.readFileSync(d, "utf8");
    for (const m of html.matchAll(/<h([1-3])[^>]*>([\s\S]*?)<\/h\1>/gi)) {
      if (!new RegExp(name, "i").test(sichtbarerText(m[2]))) continue;
      // Unterabschnitte haben oft dieselbe Ebene wie der Titel: der Abschnitt reicht bis zur anderen Rechtsseite
      // oder zum Ende der Seite (lieber zu viel Text als falsche Lücken).
      const rest = html.slice(m.index + m[0].length);
      const andere = name === "datenschutz" ? "impressum" : "datenschutz";
      const ende = rest.search(new RegExp(`<h[1-6][^>]*>[^<]*${andere}`, "i"));
      return sichtbarerText(ende >= 0 ? rest.slice(0, ende) : rest);
    }
  }
  return null;
}

// Gibt die Lücken als Texte zurück. Fehlt eine Seite ganz, steht das nur mit `streng` in der Liste
// (die Abschluss-Sperre prüft nur, was da ist; das Prüfskript meldet Fehlendes schon über den Browser).
export function rechtLuecken(ordner, { streng = true } = {}) {
  const dateien = htmlDateien(ordner);
  const luecken = [];
  const ds = seitenText(dateien, "datenschutz");
  if (ds === null) { if (streng) luecken.push("Keine Datenschutzerklärung gefunden (datenschutz.html oder Abschnitt „Datenschutz“)"); }
  else {
    const fehlt = DATENSCHUTZ_PUNKTE.filter(([, muster]) => !muster.test(ds)).map(([n]) => n);
    if (fehlt.length) luecken.push(`fehlt in der Datenschutzerklärung: ${fehlt.join("; ")}`);
  }
  const im = seitenText(dateien, "impressum");
  if (im === null) { if (streng) luecken.push("Kein Impressum gefunden (impressum.html oder Abschnitt „Impressum“)"); }
  else {
    const fehlt = IMPRESSUM_PUNKTE.filter(([, muster]) => !muster.test(im)).map(([n]) => n);
    if (fehlt.length) luecken.push(`fehlt im Impressum: ${fehlt.join("; ")}`);
  }
  return luecken;
}

if (process.argv[1]?.endsWith("recht.mjs")) {
  const ordner = path.resolve(process.argv[2] || ".");
  const luecken = rechtLuecken(ordner);
  if (luecken.length) { for (const l of luecken) console.log(`LÜCKE: ${l}`); process.exit(1); }
  console.log("Rechtsseiten: alle Pflichtpunkte gefunden (Schlagwort-Prüfung, keine Rechtsberatung – Inhalt bestätigt der Betreiber).");
}
