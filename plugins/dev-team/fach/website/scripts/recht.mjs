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

// Überholte Angaben und vorangekreuzte Einwilligungen (Reel „20 Fragen, bevor deine Website abgemahnt wird“, 28.12.2026)
export const VERALTET = [
  ["§ 5 TMG bzw. Telemediengesetz (heißt seit Mai 2024 DDG)", /§+\s*5\s*(?:Abs\.?\s*\d\s*)?TMG\b|Telemediengesetz/i, /DDG/],
  ["TTDSG (heißt seit Mai 2024 TDDDG)", /\bTTDSG\b/, /TDDDG/],
];
const FREMD = /(?:<(?:script|iframe|img|source|video|audio|embed)\b[^>]*\ssrc(?:set)?\s*=\s*["']?|<link\b(?=[^>]*rel=["'](?:stylesheet|preload|preconnect|icon))[^>]*\shref\s*=\s*["']|@import\s+(?:url\()?["']?|url\(\s*["']?)(?:https?:)?\/\/([a-z0-9.-]+)/gi;
const TRACKER = /(fonts\.(?:googleapis|gstatic)\.com|www\.googletagmanager\.com|www\.google-analytics\.com|maps\.google(?:apis)?\.com|(?:www\.)?youtube(?:-nocookie)?\.com\/(?:embed|iframe_api)|player\.vimeo\.com|connect\.facebook\.net|static\.hotjar\.com)/gi;
const EINWILLIGUNG = /einwillig|einverstanden|zustimm|akzeptier|newsletter|werbung|marketing|tracking|cookies|datenschutz(?:erklärung|hinweis|bestimmung)/i;
// „Früher § 5 TMG, heute DDG“ ist keine veraltete Angabe
function ohneNachfolger(text, muster, neu) {
  const g = new RegExp(muster.source, "gi");
  return [...text.matchAll(g)].some((m) => !neu.test(text.slice(Math.max(0, m.index - 80), m.index + m[0].length + 80)));
}

export const NICHT_PRUEFBAR = "Das sieht kein Skript, der Betreiber bestätigt es: Anbieterangaben richtig und vollständig · alle Dienste in der Datenschutzerklärung genannt (auch die des Servers) · Rechte an jedem Foto, Nennung des Fotografen · Einwilligung der Abgebildeten · Preise sind Endpreise · Ablehnen im Cookie-Banner so leicht wie Annehmen";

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
  // Web-App: Die Rechtstexte stehen im gebauten JavaScript statt in HTML-Dateien
  const code = streng ? skripte(ordner).filter((d) => !d.endsWith(".css")).map((d) => fs.readFileSync(d, "utf8")).join(" ") : "";
  const ds = seitenText(dateien, "datenschutz") ?? (/art\.?\s*(?:6|13|77)\b[\s\S]{0,40}dsgvo|verantwortlich(?:er|e stelle)\b/i.test(code) ? code : null);
  if (ds === null) { if (streng) luecken.push("Keine Datenschutzerklärung gefunden (datenschutz.html oder Abschnitt „Datenschutz“)"); }
  else {
    const fehlt = DATENSCHUTZ_PUNKTE.filter(([, muster]) => !muster.test(ds)).map(([n]) => n);
    if (fehlt.length) luecken.push(`fehlt in der Datenschutzerklärung: ${fehlt.join("; ")}`);
  }
  const im = seitenText(dateien, "impressum") ?? (/(?:angaben (?:gemäß|nach)|§\s*5\s*(?:abs\.?\s*\d\s*)?(?:ddg|tmg))/i.test(code) || /[Ii]mpressum[\s\S]{0,600}\b\d{5}\s+[A-ZÄÖÜ][\s\S]{0,400}\w@\w/.test(code) ? code : null);
  if (im === null) { if (streng) luecken.push("Kein Impressum gefunden (impressum.html oder Abschnitt „Impressum“)"); }
  else {
    const fehlt = IMPRESSUM_PUNKTE.filter(([, muster]) => !muster.test(im)).map(([n]) => n);
    if (fehlt.length) luecken.push(`fehlt im Impressum: ${fehlt.join("; ")}`);
  }
  for (const d of dateien) {
    const html = fs.readFileSync(d, "utf8"), text = sichtbarerText(html), name = path.relative(ordner, d);
    for (const [was, muster, neu] of VERALTET) if (ohneNachfolger(text, muster, neu)) luecken.push(`veraltete Angabe in ${name}: ${was}`);
    if (streng && /ec\.europa\.eu\/consumers\/odr|OS-Plattform/i.test(html)) luecken.push(`EU-Streitbeilegungsplattform in ${name} entfernen (seit 20.07.2025 abgeschaltet)`);
    for (const m of html.matchAll(/<input\b(?:"[^"]*"|'[^']*'|[^'">])*>/gi)) {
      const namen = m[0].replace(/"[^"]*"|'[^']*'/g, '""');   // nur Attribut-Namen, nicht deren Werte (class="checked:…")
      if (!/\stype=["']?checkbox/i.test(m[0]) || !/\schecked\b(?!-)/i.test(namen) || /\sdisabled\b/i.test(namen)) continue;
      const nr = m[0].match(/\sid=["']([^"']+)/)?.[1];
      const schild = nr ? html.match(new RegExp(`<label[^>]*for=["']${nr.replace(/[^\w-]/g, "\\$&")}["'][^>]*>([\\s\\S]*?)</label>`, "i"))?.[1] : "";
      const auf = html.lastIndexOf("<label", m.index), zu = html.lastIndexOf("</label", m.index);
      const davor = auf > zu ? html.slice(auf, m.index) : "";
      const danach = html.slice(m.index + m[0].length).split(/<\/label>|<input\b/i)[0].slice(0, 200);
      const alles = [m[0].replace(/\sclass=("[^"]*"|'[^']*')/i, ""), schild || davor + danach].join(" ");
      if (EINWILLIGUNG.test(alles) && !/notwendig|erforderlich/i.test(alles)) luecken.push(`vorangekreuzte Einwilligung in ${name} (EuGH C-673/17: Häkchen muss der Nutzer selbst setzen)`);
    }
  }
  return luecken;
}

function skripte(ordner, tiefe = 0, liste = []) {
  if (tiefe > 4 || !fs.existsSync(ordner)) return liste;
  for (const e of fs.readdirSync(ordner, { withFileTypes: true })) {
    if (["node_modules", ".git", "arbeit", "vendor"].includes(e.name)) continue;
    const p = path.join(ordner, e.name);
    if (e.isDirectory()) skripte(p, tiefe + 1, liste);
    else if (/\.(m?js|css)$/i.test(e.name) && fs.statSync(p).size < 5e6) liste.push(p);
  }
  return liste;
}

// Punkte, die je nach Seite gelten: Der Bauende bewertet sie einzeln, sie sperren nichts.
export function rechtHinweise(ordner) {
  const dateien = htmlDateien(ordner), hinweise = [], hosts = new Set();
  const html = dateien.map((d) => fs.readFileSync(d, "utf8"));
  const code = skripte(ordner).map((d) => fs.readFileSync(d, "utf8"));
  for (const t of [...html, ...code.filter((c) => /@import|url\(/.test(c))]) for (const m of t.matchAll(FREMD)) hosts.add(m[1].toLowerCase());
  for (const t of [...html, ...code]) for (const m of t.matchAll(TRACKER)) hosts.add(m[1].toLowerCase());
  if (hosts.size) hinweise.push(`lädt von fremden Servern: ${[...hosts].slice(0, 8).join(", ")} – selbst ausliefern oder erst nach Zustimmung laden (recht.md 2)`);
  // Bei Web-Apps stehen die Texte im JavaScript, darum beides durchsuchen.
  const text = [...html.map(sichtbarerText), ...code].join(" "), roh = [...html, ...code].join(" ");
  if (/newsletter/i.test(text) && !/double.?opt|bestätigungs(?:mail|link|-e-mail)|bestätigen sie (?:ihre|die) e-?mail/i.test(text)) hinweise.push("Newsletter: Anmeldung erst nach Klick auf einen Bestätigungslink gültig (Double-Opt-in, Zeitpunkt speichern)");
  if (/kundenbewertung|kundenstimm|"aggregateRating"|sterne von \d|\d,\d (?:von 5|sterne)/i.test(roh) && !/echtheit|überprüf|verifizier|geprüfte? bewertung/i.test(text)) hinweise.push("Bewertungen: direkt daneben sagen, ob und wie die Echtheit geprüft wird, auch wenn nicht geprüft wird (§ 5b Abs. 3 UWG)");
  if (/in den warenkorb|zahlungspflichtig bestellen|kostenpflichtig (?:bestellen|buchen)|jetzt kaufen/i.test(text)) {
    if (!/vertrag widerrufen|widerruf erklären/i.test(text)) hinweise.push("Online-Vertrag mit Verbrauchern: Knopf „Vertrag widerrufen“ fehlt (§ 356a BGB, seit 19.06.2026; entfällt nur ohne Widerrufsrecht)");
    if (!/mwst|mehrwertsteuer|umsatzsteuer|\bust\b/i.test(text)) hinweise.push("Preise: Gesamtpreis mit Hinweis auf MwSt. und Versand (PAngV)");
  }
  return hinweise;
}

if (process.argv[1]?.endsWith("recht.mjs")) {
  const ordner = path.resolve(process.argv[2] || ".");
  const luecken = rechtLuecken(ordner);
  for (const h of rechtHinweise(ordner)) console.log(`HINWEIS: ${h}`);
  console.log(`NICHT PRÜFBAR: ${NICHT_PRUEFBAR}`);
  if (luecken.length) { for (const l of luecken) console.log(`LÜCKE: ${l}`); process.exit(1); }
  console.log("Rechtsseiten: alle Pflichtpunkte gefunden (Schlagwort-Prüfung, keine Rechtsberatung – Inhalt bestätigt der Betreiber).");
}
