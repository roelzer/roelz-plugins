// KI- und Vorlagen-Merkmale im gerenderten Bildschirm – eine Quelle für Website-Prüfung (pruefen.mjs, Regel W1) und
// den Design-Skill (scripts/ki_look.mjs, auch für Apps). Quellen der Merkmale: fach/website/wissen/handwerk.md Abschnitt 3.
export async function stilAnalyse(page) {
  await page.evaluate(() => window.scrollTo(0, 0)).catch(() => {});
  return page.evaluate(() => {
    const rgb = (s) => (s.match(/[\d.]+/g) || []).map(Number);
    const hsl = ([r, g, b]) => { r /= 255; g /= 255; b /= 255; const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2; let h = 0, s = 0;
      if (mx !== mn) { const d = mx - mn; s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; } return { h, s, l }; };
    const lum = ([r, g, b]) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
    const alle = [...document.querySelectorAll("body *")].slice(0, 3000);
    // Hintergrundflächen nach Fläche gewichtet
    const flaechen = new Map(); let gesamt = 0;
    for (const e of [document.body, ...alle]) {
      const s = getComputedStyle(e); const c = rgb(s.backgroundColor); if (c.length < 3 || (c.length > 3 && c[3] < 0.9)) continue;
      const r = e.getBoundingClientRect(); const a = Math.min(r.width, innerWidth) * Math.min(r.height, 20000); if (a < 1) continue;
      const k = c.slice(0, 3).map((v) => Math.round(v / 8) * 8).join(","); flaechen.set(k, (flaechen.get(k) || 0) + a); gesamt += a;
    }
    const dunkelAnteil = [...flaechen].filter(([k]) => lum(k.split(",").map(Number)) < 0.03).reduce((s, [, a]) => s + a, 0) / (gesamt || 1);
    const dunkleNeutral = [...flaechen].filter(([k]) => { const c = k.split(",").map(Number); return lum(c) < 0.03 && hsl(c).s < 0.25; }).reduce((s, [, a]) => s + a, 0) / (gesamt || 1);
    // Akzentfarben: kräftige Farben auf Knöpfen, Links, Überschriften-Teilen
    const akzente = new Set();
    for (const e of alle) {
      const s = getComputedStyle(e);
      for (const c of [rgb(s.color), rgb(s.backgroundColor), rgb(s.borderTopColor)]) {
        if (c.length < 3 || (c.length > 3 && c[3] < 0.5)) continue; const x = hsl(c);
        if (x.s > 0.7 && x.l > 0.35 && x.l < 0.8) akzente.add(Math.round(x.h / 10) * 10);
      }
    }
    const neon = [...akzente].some((h) => (h >= 50 && h <= 170) || (h >= 280 && h <= 320));
    const zinnober = [...akzente].some((h) => h <= 25 || h >= 345);
    // Schriften
    const familien = new Map();
    for (const e of alle) { if (!e.textContent.trim()) continue; const f = getComputedStyle(e).fontFamily.split(",")[0].replace(/["']/g, "").trim(); familien.set(f, (familien.get(f) || 0) + 1); }
    const hauptschriften = [...familien].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([f]) => f);
    const ueberschriften = [...document.querySelectorAll("h1,h2")].map((h) => getComputedStyle(h).fontFamily.split(",")[0].replace(/["']/g, "").trim());
    // Typo-Verhältnis
    const groessen = [...document.querySelectorAll("p")].map((p) => parseFloat(getComputedStyle(p).fontSize)).filter(Boolean).sort((a, b) => a - b);
    const fliess = groessen.length ? groessen[Math.floor(groessen.length / 2)] : 16;
    let groesste = 0, laufweite = 0;
    for (const h of document.querySelectorAll("h1,h2,[class*=hero] *,[class*=title]")) { const s = getComputedStyle(h); const g = parseFloat(s.fontSize); if (g > groesste) { groesste = g; laufweite = parseFloat(s.letterSpacing) || 0; } }
    const zeilenlaenge = Math.max(0, ...[...document.querySelectorAll("p")].filter((p) => p.textContent.trim().length > 250).map((p) => { const s = getComputedStyle(p); return p.getBoundingClientRect().width / (parseFloat(s.fontSize) * 0.5); }));
    // Vorlagen-Beiwerk
    const labelsUeberUeberschrift = [...document.querySelectorAll("h2")].filter((h) => { const v = h.previousElementSibling; if (!v) return false; const s = getComputedStyle(v); return s.textTransform === "uppercase" && parseFloat(s.fontSize) <= 14 && parseFloat(s.letterSpacing) > 0.5; }).length;
    const pfeilKnoepfe = [...document.querySelectorAll("a,button")].filter((e) => /[→↗]\s*$/.test(e.textContent.trim())).length;
    const akkordeon = document.querySelectorAll("details").length;
    const glas = alle.filter((e) => /blur\(/.test(getComputedStyle(e).backdropFilter || "")).length;
    // Künstlich kursiv: kursiv gesetzt in einer Webschrift, die keinen Kursivschnitt hat (der Browser verzerrt sie schräg).
    // SFH-Test 19.11.2026: Schrift ausgetauscht, aber an zehn Stellen font-style: italic stehen lassen.
    const schnitte = new Map();
    for (const f of document.fonts) { const fam = f.family.replace(/["']/g, "").trim().toLowerCase(); if (!schnitte.has(fam)) schnitte.set(fam, new Set()); schnitte.get(fam).add(f.style); }
    const kunstKursiv = [...document.querySelectorAll("body *")].filter((e) => {
      if (![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) return false;
      const st = getComputedStyle(e); if (st.fontStyle === "normal") return false;
      const fam = st.fontFamily.split(",")[0].replace(/["']/g, "").trim().toLowerCase();
      const set = schnitte.get(fam); return !!set && ![...set].some((x) => x !== "normal");
    }).map((e) => e.textContent.trim().slice(0, 30));
    // Lange Scroll-Bühnen (feststehender Einstieg): mehr als 3,2 Bildschirmhöhen ist zu lang (SFH: 420vh, nächstes Spiel erst nach 3500 px)
    // seitlich laufende Spuren (Chronik, Galerie) ausgenommen: Ihre Länge folgt aus der Breite der Spur
    const buehnen = [...document.querySelectorAll("body *")].filter((e) => getComputedStyle(e).position === "sticky" && e.parentElement && e.getBoundingClientRect().height > innerHeight * 0.6 && e.scrollWidth < innerWidth * 1.5)
      .map((e) => ({ h: e.parentElement.getBoundingClientRect().height / innerHeight, k: String(e.parentElement.className || e.parentElement.tagName).slice(0, 30) })).filter((b) => b.h > 3.2);
    // Kursive Serife als „edle“ Überschrift oder Einschub (Simon 19.11.2026: „diese kursiv schrift is auch KI typisch“)
    const kursivSerif = [...document.querySelectorAll("h1,h2,h3,h1 *,h2 *,h3 *,[class*=hero] *,[class*=held] *,[class*=title] *")].filter((e) => {
      const st = getComputedStyle(e); if (st.fontStyle !== "italic" || parseFloat(st.fontSize) < 20 || !e.textContent.trim()) return false;
      const f = st.fontFamily.toLowerCase(); return !/sans|grotesk|mono/.test(f) && /serif|garamond|playfair|fraunces|cormorant|baskerville|lora|georgia|times|instrument/.test(f);
    }).map((e) => e.textContent.trim().slice(0, 30));
    const emoji = [...document.querySelectorAll("h1,h2,h3,button")].some((e) => /\p{Extended_Pictographic}/u.test(e.textContent));
    const lilaVerlauf = [document.documentElement, document.body, ...alle].some((e) => { const b = getComputedStyle(e).backgroundImage; if (!/gradient/.test(b)) return false; return (b.match(/rgba?\([^)]+\)/g) || []).some((c) => { const x = hsl(rgb(c)); return x.s > 0.4 && x.h >= 250 && x.h <= 300; }); });
    // Verlaufstext (impeccable gradient-text)
    const verlaufstext = alle.filter((e) => { const st = getComputedStyle(e); return (st.backgroundClip === "text" || st.webkitBackgroundClip === "text") && /gradient/.test(st.backgroundImage) && e.textContent.trim(); }).map((e) => e.textContent.trim().slice(0, 30));
    // Neon-Leuchtrand (impeccable dark-glow): Schatten ohne Versatz, weich (≥ 3 px), farbig (Sättigung > 0,4)
    const leuchten = (wert) => wert && wert !== "none" && wert.split(/,(?![^(]*\))/).some((sch) => {
      const f = sch.match(/rgba?\([^)]*\)/); if (!f) return false;
      const [x, y, unschaerfe = 0] = (sch.replace(f[0], "").match(/-?[\d.]+px/g) || []).map(parseFloat);
      const c = rgb(f[0]); const a = c.length > 3 ? c[3] : 1; const x2 = hsl(c);
      return x === 0 && y === 0 && unschaerfe >= 3 && x2.s > 0.4 && x2.l > 0.2 && a >= 0.1;
    });
    const leuchtrand = alle.filter((e) => { const st = getComputedStyle(e); if (!leuchten(st.boxShadow) && !leuchten(st.textShadow)) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; })
      .map((e) => (e.textContent.trim() || e.tagName.toLowerCase()).slice(0, 24));
    // Creme-Grund (impeccable cream-palette): größte Hintergrundfläche, genau gemessen
    const genau = new Map();
    for (const e of [document.documentElement, document.body, ...alle]) {
      const st = getComputedStyle(e); const c = rgb(st.backgroundColor); if (c.length < 3 || (c.length > 3 && c[3] < 0.9)) continue;
      const r = e.getBoundingClientRect(); const a = Math.min(r.width, innerWidth) * Math.min(r.height, 20000); if (a < 1) continue;
      const k = c.slice(0, 3).map(Math.round).join(","); genau.set(k, (genau.get(k) || 0) + a);
    }
    const grund = ([...genau].sort((a, b) => b[1] - a[1])[0] || ["255,255,255"])[0].split(",").map(Number);
    const creme = Math.min(...grund) >= 209 && grund[0] >= grund[1] && grund[1] >= grund[2] && grund[0] - grund[2] >= 6 && grund[0] - grund[2] <= 48;
    const serifenTitel = [...document.querySelectorAll("h1,h2")].some((h) => { const f = getComputedStyle(h).fontFamily.toLowerCase().replace(/["']/g, ""); const erste = f.split(",")[0];
      return !/sans|grotesk|mono/.test(erste) && (/(^|,)\s*serif\s*(,|$)/.test(f) || /georgia|times|garamond|playfair|fraunces|cormorant|baskerville|lora|caslon|merriweather|serif|crimson|spectral|newsreader/.test(erste)); });
    const terrakotta = alle.some((e) => { const st = getComputedStyle(e); const r = e.getBoundingClientRect(); if (r.width * r.height < 1) return false;
      return [rgb(st.color), rgb(st.backgroundColor), rgb(st.borderTopColor)].some((c) => { if (c.length < 3 || (c.length > 3 && c[3] < 0.5)) return false; const x = hsl(c); return x.h >= 10 && x.h <= 30 && x.s > 0.35 && x.l >= 0.35 && x.l <= 0.75; }); });
    // Pulsierender Punkt (impeccable pulsing-dot): klein, rund, Animation ohne Ende – auch als ::before/::after
    const rund = (st, w, h) => { const br = st.borderTopLeftRadius; return br.endsWith("%") ? parseFloat(br) >= 50 : parseFloat(br) >= Math.min(w, h) / 2 - 0.5; };
    const pulsPunkte = alle.filter((e) => {
      const st = getComputedStyle(e); const r = e.getBoundingClientRect();
      if (st.animationName !== "none" && /infinite/.test(st.animationIterationCount) && r.width > 0 && r.height > 0 && r.width <= 16 && r.height <= 16 && rund(st, r.width, r.height)) return true;
      return ["::before", "::after"].some((p) => { const ps = getComputedStyle(e, p); if (ps.content === "none" || ps.content === "normal" || ps.animationName === "none" || !/infinite/.test(ps.animationIterationCount)) return false;
        const w = parseFloat(ps.width), h = parseFloat(ps.height); return w > 0 && h > 0 && w <= 16 && h <= 16 && rund(ps, w, h); });
    }).length;
    // Icon-Kachel über Überschrift (impeccable icon-tile-stack)
    const kachel = (k, h) => { if (!k || k === h || k.contains(h)) return false; const r = k.getBoundingClientRect(); if (r.width < 12 || r.height < 12 || r.width > 64 || r.height > 64) return false;
      const st = getComputedStyle(k); if (!(parseFloat(st.borderTopLeftRadius) > 0)) return false; const c = rgb(st.backgroundColor); const a = c.length > 3 ? c[3] : c.length === 3 ? 1 : 0; return a >= 0.05 || /gradient/.test(st.backgroundImage); };
    const iconKacheln = [...document.querySelectorAll("h2,h3")].filter((h) => {
      if (kachel(h.previousElementSibling, h)) return true;
      for (let c = h, i = 0; i < 2 && c.parentElement; i++, c = c.parentElement) if (kachel(c.parentElement.firstElementChild, h)) return true;
      return false;
    }).length;
    // Meta-Zeilen „A · B · C“ (Anthropic frontend-design, Hallmark)
    const zweiPunkte = (e) => (e.textContent.match(/·/g) || []).length >= 2 && e.textContent.length < 200;
    const metaZeilen = alle.filter((e) => { if (!zweiPunkte(e) || [...e.children].some(zweiPunkte)) return false; const r = e.getBoundingClientRect(); const st = getComputedStyle(e); return r.width > 0 && r.height > 0 && st.visibility !== "hidden" && parseFloat(st.opacity) > 0.05; }).length;
    // Seitenstreifen an runder Karte (impeccable side-tab): nur links oder nur oben ein Rand von 2–12 px
    const seitenstreifen = alle.filter((e) => {
      const st = getComputedStyle(e); const b = (k) => (st[`border${k}Style`] === "none" ? 0 : parseFloat(st[`border${k}Width`]) || 0);
      const l = b("Left"), t = b("Top"), r = b("Right"), u = b("Bottom");
      const einseitig = (l >= 2 && l <= 12 && !t && !r && !u) || (t >= 2 && t <= 12 && !l && !r && !u);
      if (!einseitig) return false;
      const radius = Math.max(...["TopLeft", "TopRight", "BottomLeft", "BottomRight"].map((k) => parseFloat(st[`border${k}Radius`]) || 0));
      const q = e.getBoundingClientRect(); return radius >= 4 && q.width >= 60 && q.height >= 30;
    }).length;
    const karten = (() => { const m = new Map(); for (const e of alle) { const s = getComputedStyle(e); if (parseFloat(s.borderTopLeftRadius) >= 12 && (s.boxShadow !== "none" || s.borderTopWidth !== "0px")) { const r = e.getBoundingClientRect(); if (r.width > 180 && r.height > 120) { const k = `${Math.round(r.width / 20)}x${Math.round(r.height / 20)}`; m.set(k, (m.get(k) || 0) + 1); } } } return Math.max(0, ...m.values()); })();
    // Echtes Motiv (W2)
    const fotos = [...document.images].filter((i) => i.naturalWidth >= 600 && !/\.svg/i.test(i.currentSrc)).length + document.querySelectorAll("video").length;
    const platzhalterFotos = [...document.querySelectorAll("body *")].filter((e) => { const r = e.getBoundingClientRect(); return r.width >= 150 && r.height >= 100 && /^(ihr |hier )?(foto|bild)( folgt| fehlt| hier)?$|ihr foto|foto folgt|bild folgt|platzhalter[- ]?(foto|bild)/i.test(e.textContent.trim().slice(0, 40)) && e.children.length < 4; }).length;
    // Bewegung aus CSS
    const dauern = [], linear = [];
    for (const sh of document.styleSheets) { let regeln; try { regeln = sh.cssRules; } catch { continue; }
      for (const r of regeln) { const t = r.cssText || ""; for (const m of t.matchAll(/transition[^;]*?([\d.]+)(m?s)/g)) dauern.push(m[2] === "s" ? parseFloat(m[1]) * 1000 : parseFloat(m[1])); if (/transition[^;]*linear/.test(t)) linear.push(1); } }
    const pflicht = { impressum: /impressum/i.test(document.body.innerText) || !!document.querySelector("a[href*=impressum]"), datenschutz: /datenschutz/i.test(document.body.innerText) || !!document.querySelector("a[href*=datenschutz]") };
    const reduzierteBewegung = [...document.styleSheets].some((sh) => { try { return [...sh.cssRules].some((r) => String(r.conditionText || r.media?.mediaText || "").includes("reduced-motion")); } catch { return false; } }) || /prefers-reduced-motion/.test([...document.scripts].map((s) => s.textContent).join(" "));
    return { dunkelAnteil, dunkleNeutral, akzente: [...akzente], neon, zinnober, hauptschriften, ueberschriften: [...new Set(ueberschriften)], fliess, groesste, laufweite,
      zeilenlaenge: Math.round(zeilenlaenge), labelsUeberUeberschrift, pfeilKnoepfe, akkordeon, glas, emoji, lilaVerlauf, karten, fotos, platzhalterFotos,
      kursivSerif: [...new Set(kursivSerif)].slice(0, 3),
      verlaufstext: [...new Set(verlaufstext)].slice(0, 3), leuchtrand: [...new Set(leuchtrand)].slice(0, 3), grund, creme, serifenTitel, terrakotta, pulsPunkte, iconKacheln, metaZeilen, seitenstreifen, kunstKursiv: [...new Set(kunstKursiv)].slice(0, 4), buehnen, laengsteUebergang: Math.max(0, ...dauern), lineareUebergaenge: linear.length, pflicht, reduzierteBewegung };
  }).catch((e) => ({ fehler: String(e) }));
}

export const vorlagenSchrift = (f) => /^(inter( tight| display)?|roboto|arial|helvetica neue|space grotesk|geist|system-ui|-apple-system|poppins|montserrat)$/i.test(f || "");

/** Leitet aus stilAnalyse() die Befunde ab: [{stufe, regel, titel, beleg}]. */
export function kiBefunde(s) {
  const liste = [];
  const befund = (stufe, regel, titel, beleg = "") => liste.push({ stufe, regel, titel, beleg });
  if (s.hauptschriften && vorlagenSchrift(s.hauptschriften[0])) befund("P0", "W1", `Hauptschrift „${s.hauptschriften[0]}“ ist eine KI-Standardschrift`, "Anthropic-Skill frontend-design, Impeccable");
  if (s.dunkelAnteil > 0.45 && s.neon) befund("P0", "W1", "Dunkle Fläche mit Neon-Akzent (Grün/Gelbgrün/Cyan/Magenta)", `dunkel ${Math.round(s.dunkelAnteil * 100)} %, Akzent-Farbtöne ${s.akzente.join(",")}`);
  if (s.dunkleNeutral > 0.3 && s.zinnober && !s.neon) befund("Hinweis", "W1", "Fast schwarz mit einer grellen Zinnober-Akzentfarbe (steht auf Anthropics Liste der KI-Merkmale)", `neutral dunkel ${Math.round(s.dunkleNeutral * 100)} %`);
  if (s.lilaVerlauf) befund("P0", "W1", "Lila-Verlauf", "Anthropic Cookbook");
  if (s.emoji) befund("P0", "W1", "Emoji in Überschriften oder Knöpfen", "Impeccable");
  if (s.kunstKursiv?.length) befund("P0", "W1", "Künstlich kursiv: kursiv gesetzt in einer Schrift ohne Kursivschnitt (wird schräg verzerrt) – beim Schrifttausch alle Regeln prüfen", s.kunstKursiv.join(" · "));
  if (s.kursivSerif?.length) befund("P0", "W1", "Kursive Serife in Überschriften (KI-Merkmal, steht in handwerk.md Abschnitt 3)", s.kursivSerif.join(" · "));
  if (s.verlaufstext?.length) befund("P0", "W1", "Verlaufstext (Farbverlauf in der Schrift)", s.verlaufstext.join(" · ") + " · impeccable gradient-text");
  if (s.leuchtrand?.length) befund("P0", "W1", "Neon-Leuchtrand (farbiger Schatten ohne Versatz)", s.leuchtrand.join(" · ") + " · impeccable dark-glow");
  if (s.creme && s.serifenTitel && s.terrakotta) befund("P0", "W1", "Creme-Grund mit Serifen-Überschrift und Terrakotta-Akzent (Vorlagen-Look „edel“)", `Grund rgb(${s.grund.join(",")}) · impeccable cream-palette`);
  else if (s.creme) befund("Hinweis", "W1", "Creme-Grund – nur, wenn er aus dem Auftraggeber kommt", `rgb(${s.grund.join(",")}) · impeccable cream-palette`);
  const beiwerk = [s.labelsUeberUeberschrift >= 3 && `${s.labelsUeberUeberschrift}× Großbuchstaben-Label über Überschrift`, s.pfeilKnoepfe >= 3 && `${s.pfeilKnoepfe}× „→“ an Knöpfen`,
    s.akkordeon >= 4 && `FAQ-Akkordeon (${s.akkordeon})`, s.glas >= 3 && `${s.glas}× Glas-Effekt`, s.karten >= 4 && `${s.karten} gleich große Karten (Baukasten)`,
    s.pulsPunkte >= 1 && `${s.pulsPunkte}× pulsierender Punkt`, s.iconKacheln >= 3 && `${s.iconKacheln}× Icon-Kachel über Überschrift`,
    s.metaZeilen >= 3 && `${s.metaZeilen}× Meta-Zeile „A · B · C“`, s.seitenstreifen >= 1 && `${s.seitenstreifen}× farbiger Seitenstreifen an runder Karte`].filter(Boolean);
  if (beiwerk.length >= 3) befund("P0", "W1", "Vorlagen-Beiwerk gehäuft", beiwerk.join(" · "));
  else if (beiwerk.length) befund("Hinweis", "W1", "Vorlagen-Beiwerk", beiwerk.join(" · "));
  if (s.groesste && s.fliess && s.groesste / s.fliess < 3) befund("Hinweis", "W1", `Schwache Rangordnung: größte Überschrift nur ${(s.groesste / s.fliess).toFixed(1)}× Fließtext (Preisträger 4–10×)`);
  if (s.groesste > 60 && s.laufweite > 0) befund("Hinweis", "W1", "Große Überschrift ohne negative Laufweite (Preisträger −0,01 bis −0,05 em)");
  if (s.lineareUebergaenge) befund("Hinweis", "W1", "Lineare Übergänge (Profis: abbremsend)");
  return liste;
}
