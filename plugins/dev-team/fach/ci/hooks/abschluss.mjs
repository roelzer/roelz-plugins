#!/usr/bin/env node
// Stop-Sperre des CI-Bauers: kein „fertig“, solange
//  - ein Logo (arbeit/routen/<r>/logo/*.svg, marke/logo/digital/*.svg) ungeprüft ist oder seine Prüfung einen P0 hat
//    (logo_pruefen.py schreibt arbeit/pruefung/logo-*.json),
//  - die Routen-Seite fehlt Markenvorrecherche je Route mit „keine Rechtsprüfung“ (P11), ist über 3 MB oder
//    ohne Kritik (arbeit/kritik/*.md),
//  - die Kritik nur eine Selbstprüfung ist („Kritik ausstehend“) oder eine Selbstprüfung „zeigen“ urteilt (Kritik c1/c2:
//    Selbstprüfung 1–2 Stufen zu milde),
//  - Routen in route.json dieselbe Bauweise oder Quelle haben, weniger als 2 eigene Szenen zeigen oder ein Fahrzeug
//    gezeichnet bzw. ohne geprüftes Foto (keine fremde Beschriftung) zeigen,
//  - vor Stopp 1 der Blindtest fehlt, nur „Blindtest ausstehend“ sagt, älter als die Logos ist oder Treffer aus
//    Sperrliste/Verwechslungsfallen hat (arbeit/blindtest/, scripts/blindtest.py; Kritik Runde 3: C las sich als Haus),
//  - eine Route mit eigenem Bildzeichen es in keiner eigenen Szene zeigt (0.5.0, Kritik Runde 4: nur die Wortmarke),
//  - vor Stopp 1 das Wettbewerber-Bildblatt fehlt (arbeit/wettbewerb/: Bild + wettbewerb.md mit 5–8 Betrieben),
//  - marke/ geändert wurde, aber die Paketprüfung (arbeit/pruefung/paket.json) fehlt, alt oder unvollständig ist.
// Vorbild: Abschluss-Sperre des Website-Bauers. Läuft nur einmal je Stopp (stop_hook_active).
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import { zeichenInSzene } from "../scripts/zeichen_szene.mjs";

const NIE = new Set(["node_modules", ".git", ".cache", "__pycache__"]);

function dateien(ordner, test, tiefe = 0, liste = []) {
  if (tiefe > 8 || !existsSync(ordner)) return liste;
  for (const name of readdirSync(ordner)) {
    if (NIE.has(name)) continue;
    const p = join(ordner, name);
    let s; try { s = statSync(p); } catch { continue; }
    if (s.isDirectory()) dateien(p, test, tiefe + 1, liste);
    else if (test(name, p)) liste.push({ p, t: s.mtimeMs, groesse: s.size });
  }
  return liste;
}

function pruefungen(arbeit) {
  // Pfad → {t, ok} aus allen logo-*.json
  const stand = new Map();
  for (const j of dateien(join(arbeit, "pruefung"), (n) => /^logo-.*\.json$/.test(n))) {
    let d; try { d = JSON.parse(readFileSync(j.p, "utf8")); } catch { continue; }
    for (const e of d.dateien || []) {
      const p = resolve(e.datei || "");
      const alt = stand.get(p);
      if (!alt || alt.t < j.t) stand.set(p, { t: j.t, ok: e.ok === true });
    }
  }
  return stand;
}

export function pruefe(eingabe, jetzt = Date.now()) {
  if (eingabe.stop_hook_active) return null;
  const cwd = eingabe.cwd || process.cwd();
  const wurzel = join(cwd, "ci");
  if (!existsSync(wurzel)) return null;
  const offen = [];
  for (const name of readdirSync(wurzel)) {
    const auftrag = join(wurzel, name), arbeit = join(auftrag, "arbeit"), marke = join(auftrag, "marke");
    if (!existsSync(arbeit) && !existsSync(marke)) continue;
    const alle = dateien(auftrag, () => true);
    const neu = Math.max(0, ...alle.map((d) => d.t));
    if (!neu || jetzt - neu > 6 * 3600 * 1000) continue;
    const rel = (p) => relative(cwd, p);
    // 1. Logos geprüft und ohne P0
    const stand = pruefungen(arbeit);
    const logos = [
      ...dateien(join(arbeit, "routen"), (n, p) => /\.svg$/i.test(n) && /[\\/]logo[\\/][^\\/]+$/.test(p)),
      ...dateien(join(marke, "logo", "digital"), (n) => /\.svg$/i.test(n)),
    ];
    const ungeprueft = logos.filter((l) => { const s = stand.get(resolve(l.p)); return !s || s.t + 1000 < l.t; });
    const rot = logos.filter((l) => { const s = stand.get(resolve(l.p)); return s && s.t + 1000 >= l.t && !s.ok; });
    if (ungeprueft.length) offen.push(`${ungeprueft.length} Logo(s) ungeprüft, z. B. ${rel(ungeprueft[0].p)} – python3 <Plugin>/fach/ci/scripts/logo_pruefen.py <ordner>`);
    if (rot.length) offen.push(`${rot.length} Logo(s) mit P0, z. B. ${rel(rot[0].p)} – beheben oder Route verwerfen`);
    // Kleiner Auftrag (3.90, Messung 22.12.2026: 28 min und 9 Prüfer-Aufrufe für ein Logo, die Idee ging dabei verloren):
    // arbeit/umfang.md mit „umfang: klein“ verlangt nur Richtungen als Bild, geprüfte Logos und einen Blindtest. Er darf
    // älter als das Logo sein: Danach wird nachgebessert, ohne neue Runde. Brandbook, Briefpapier oder
    // Tokens im Paket heißen: doch ein ganzes Erscheinungsbild, dann gilt „klein“ nicht.
    let klein = false;
    try { klein = /^\s*umfang:\s*(klein|schnell)\b/im.test(readFileSync(join(arbeit, "umfang.md"), "utf8")); } catch {}
    if (klein && !dateien(marke, (n, p) => /brandbook|brief(bogen|papier|kopf)|tokens\./i.test(p.slice(marke.length))).length) {
      if (!logos.length) offen.push(`kein Logo in ${rel(join(arbeit, "routen", "a", "logo"))}/ – dort ablegen und mit logo_pruefen.py prüfen`);
      if (!dateien(join(arbeit, "richtungen"), (n) => /\.(png|jpe?g|webp)$/i.test(n)).length) offen.push(`keine drei Zeichen als Bild (${rel(join(arbeit, "richtungen", "blatt.jpg"))})`);
      const echteAntwort = (ordner, test) => dateien(join(arbeit, ordner), test).some((k) => !/ausstehend|selbstpr(ü|ue)fung|blindtest\s+(war\s+)?nicht\s+(gemacht|gelaufen|m(ö|oe)glich)/i.test(readFileSync(k.p, "utf8").slice(0, 400)));
      if (!echteAntwort("blindtest", (n) => /^antworten.*\.md$/i.test(n))) offen.push("Blindtest fehlt – Agent ci-blindtest mit arbeit/blindtest/bilder/ rufen, Antwort nach arbeit/blindtest/antworten-1.md");
      continue;
    }
    // 2. Routen-Seite (Stopp 1)
    const routenSeite = [join(arbeit, "routen", "routen.html"), join(arbeit, "routen.html")].find((p) => existsSync(p));
    // Erst Entwurf, dann bauen – auch bei „mach einfach“ (Simon, 10.12.2026): kein Paket ohne gezeigte Routen
    // Nacharbeit an einer schon geprüften Marke (paket.json da) bleibt frei, auch ohne alte Routen-Seite (Review 3.75).
    if (existsSync(marke) && !routenSeite && !existsSync(join(arbeit, "pruefung", "paket.json"))) offen.push(`marke/ ohne Routen-Seite (${rel(join(arbeit, "routen", "routen.html"))}) – erst die drei Routen zeigen, auch bei „mach einfach“`);
    if (routenSeite) {
      const mb = statSync(routenSeite).size / 1e6;
      if (mb > 3) offen.push(`${rel(routenSeite)} hat ${mb.toFixed(1)} MB (höchstens 3) – python3 <Plugin>/fach/ci/scripts/einbetten.py mit kleinerer --breite`);
      const routen = existsSync(join(arbeit, "routen")) ? readdirSync(join(arbeit, "routen")).filter((r) => existsSync(join(arbeit, "routen", r, "logo"))) : [];
      for (const r of routen) {
        const prot = join(arbeit, "markenrecherche", `${r}.md`);
        if (!existsSync(prot)) offen.push(`Markenvorrecherche fehlt: ${rel(prot)} (P11, vorlagen/markenrecherche.md)`);
        else if (!/keine\s+Rechtspr(ü|ue)fung/i.test(readFileSync(prot, "utf8"))) offen.push(`${rel(prot)} ohne den Satz „keine Rechtsprüfung“ (P11)`);
      }
      const kritik = dateien(join(arbeit, "kritik"), (n) => /\.md$/.test(n));
      if (!kritik.length) offen.push(`keine Kritik in ${rel(join(arbeit, "kritik"))}/ – Agent ci-kritiker rufen und seine Antwort dort sichern`);
      else {
        const texte = kritik.map((k) => ({ ...k, text: readFileSync(k.p, "utf8") }));
        // Selbstprüfung erkennt man am Kopf (erste Zeilen), nicht daran, dass der Kritiker die Selbstprüfung erwähnt
        const selbst = (t) => { const kopf = t.slice(0, 400); return !/unabh(ä|ae)ngiger Kritiker\b(?!, )|\(eigener Agent/i.test(kopf) && /Kritik ausstehend|Selbstpr(ü|ue)fung/i.test(kopf); };
        const unabh = texte.filter((k) => !selbst(k.text));
        const neuLogo = Math.max(0, ...logos.map((l) => l.t));
        if (unabh.length && Math.max(...unabh.map((k) => k.t)) + 1000 < neuLogo) offen.push("unabhängige Kritik ist älter als die Logos (neue Runde) – ci-kritiker erneut starten");
        if (texte.every((k) => selbst(k.text))) offen.push("unabhängige Kritik ausstehend (nur Selbstprüfung) – die Hauptsitzung startet den Agenten ci-kritiker; bis dahin Simon „Kritik ausstehend“ sagen");
        for (const k of texte) {
          const urteil = (k.text.match(/^Urteil:.*$/m) || [""])[0];
          if (selbst(k.text) && /\bzeigen\b/i.test(urteil)) offen.push(`${rel(k.p)}: Selbstprüfung urteilt „zeigen“ – ohne unabhängigen Kritiker höchstens „nachbessern“`);
        }
      }
      // Blindtest (0.4.0): ein Fremder ohne Kontext sieht 32/64 px – neuer als die Logos, keine Treffer
      const neuLogoB = Math.max(0, ...logos.map((l) => l.t));
      const bt = join(arbeit, "blindtest");
      const antw = dateien(bt, (n) => /^antworten.*\.md$/i.test(n)).map((k) => ({ ...k, text: readFileSync(k.p, "utf8") }));
      const echt = antw.filter((k) => !/^\s*Blindtest ausstehend/i.test(k.text));
      if (!antw.length) offen.push(`kein Blindtest in ${rel(bt)}/ – python3 <Plugin>/fach/ci/scripts/blindtest.py vorbereiten, dann startet die Hauptsitzung den Agenten ci-blindtest (nur Bilder, kein Kontext)`);
      else if (!echt.length) offen.push("Blindtest ausstehend – die Hauptsitzung startet den Agenten ci-blindtest mit arbeit/blindtest/bilder/; bis dahin Simon „Blindtest ausstehend“ sagen");
      else if (Math.max(...echt.map((k) => k.t)) + 1000 < neuLogoB) offen.push("Blindtest ist älter als die Logos – blindtest.py vorbereiten und ci-blindtest erneut starten");
      else {
        const ej = join(bt, "ergebnis.json");
        let e = null; try { e = JSON.parse(readFileSync(ej, "utf8")); } catch {}
        const neuAntw = Math.max(...echt.map((k) => k.t));
        if (!e || statSync(ej).mtimeMs + 1000 < neuAntw) offen.push(`Blindtest nicht ausgewertet – python3 <Plugin>/fach/ci/scripts/blindtest.py auswerten ${rel(echt[0].p)}`);
        else {
          const lebend = (e.treffer || []).filter((t) => (t.schwere || "P0") === "P0" && (!t.route || existsSync(join(arbeit, "routen", t.route, "logo"))));
          if (lebend.length) offen.push(`Blindtest-Treffer (P0, kein Skriptergebnis hebt ihn auf): ${lebend.slice(0, 3).map((t) => `${t.zeichen}${t.route ? ` (Route ${t.route})` : ""} „${t.wort}“`).join(", ")} – Form ändern oder Route verwerfen`);
        }
      }
      // Wettbewerber-Bildblatt (0.4.0): Pflicht vor Stopp 1
      const wb = join(arbeit, "wettbewerb");
      const wbBilder = dateien(wb, (n) => /\.(png|jpe?g|webp)$/i.test(n));
      const wbMd = dateien(wb, (n) => /\.md$/i.test(n)).map((k) => readFileSync(k.p, "utf8")).join("\n");
      const eintraege = (wbMd.match(/^\s*(?:[-*]|\d+\.|\|(?!\s*-)(?!\s*(?:Betrieb|Name|Nr)\b))\s*\S/gim) || []).length;
      if (!wbBilder.length) offen.push(`Wettbewerber-Bildblatt fehlt (${rel(wb)}/ mit Bildschirmfotos der 5–8 nächsten Wettbewerber) – Skill Abschnitt 2`);
      else if (eintraege < 5) offen.push(`${rel(wb)}/wettbewerb.md nennt ${eintraege} Betriebe (mind. 5: Name, Ort, Adresse, Symbol, Farbe, Schrift)`);
      // Routen wirklich verschieden, route-eigene Szenen, Fahrzeug nur sauber (route.json)
      const rj = routen.map((r) => { try { return { r, j: JSON.parse(readFileSync(join(arbeit, "routen", r, "route.json"), "utf8")) }; } catch { return null; } }).filter(Boolean);
      for (const feld of ["bauweise", "quelle"]) {
        const fehlt = rj.filter((x) => !String(x.j[feld] || "").trim());
        if (fehlt.length) offen.push(`route.json ohne „${feld}“ (Route ${fehlt.map((x) => x.r).join(", ")}) – Tabelle Route × Bauweise × Quelle vor dem Zeichnen`);
        const gesehen = new Map();
        for (const x of rj) {
          const w = String(x.j[feld] || "").trim().toLowerCase();
          if (!w) continue;
          if (gesehen.has(w)) offen.push(`Route ${gesehen.get(w)} und ${x.r} haben dieselbe ${feld === "bauweise" ? "Bauweise" : "Quelle"} („${w}“) – zählt nicht als eigene Route`);
          else gesehen.set(w, x.r);
        }
      }
      for (const x of rj) {
        const eigen = (x.j.eigen || []).length + (x.j.fotos || []).filter((f) => f.eigen).length;   // Foto-Szenen mit "eigen": true zählen mit (0.3.0)
        if (!zeichenInSzene(x.j, join(arbeit, "routen", x.r)).gezeigt) offen.push(`Route ${x.r}: das Bildzeichen kommt in keiner eigenen Szene vor (nur die Wortmarke) – mind. eine Szene zeigt das Zeichen selbst ({{logo:zeichen}}, Fläche "logo": "zeichen" oder "zeigt_zeichen": true)`);
        if (eigen < 2) offen.push(`Route ${x.r}: ${eigen} route-eigene Szene(n) (mind. 2 aus der Idee der Route, Feld „eigen“) – sonst Baukasten-Mockups`);
        if ((x.j.szenen || []).includes("fahrzeug")) offen.push(`Route ${x.r}: gezeichnetes Fahrzeug – nur auf Foto ohne fremde Beschriftung (Kastenwagen) oder weglassen`);
        for (const f of x.j.fotos || []) {
          if (/fahrzeug|auto|wagen|transporter|bus/i.test(`${f.name || ""} ${f.datei || ""}`) && f.fremde_beschriftung !== false)
            offen.push(`Route ${x.r}: Fahrzeug-Foto ${f.name || f.datei} ohne Vermerk "fremde_beschriftung": false – Foto ohne fremde Schrift, passender Typ, sonst weglassen`);
        }
      }
    }
    // 3. Paket vollständig (P5, P7)
    const markeDateien = alle.filter((d) => d.p.startsWith(marke + "/") || d.p.startsWith(marke + "\\"));
    if (markeDateien.length) {
      const neuMarke = Math.max(...markeDateien.map((d) => d.t));
      const pj = join(arbeit, "pruefung", "paket.json");
      let ok = false, fehlt = [];
      if (existsSync(pj) && statSync(pj).mtimeMs + 1000 >= neuMarke) {
        try { const d = JSON.parse(readFileSync(pj, "utf8")); ok = d.ok === true; fehlt = d.fehlt || []; } catch {}
        if (!ok) offen.push(`Paket unvollständig (${fehlt.length} fehlen, z. B. ${fehlt[0] || "?"})`);
      } else offen.push(`${rel(marke)} geändert, Paket nicht geprüft – python3 <Plugin>/fach/ci/scripts/logo_pruefen.py --paket ${rel(marke)}`);
    }
  }
  if (!offen.length) return null;
  return `CI-Abschluss: ${offen.slice(0, 5).join("; ")}. Vor „fertig“ bzw. vor Stopp 1/2: Logos prüfen (P0 beheben), ` +
    "je gezeigter Route ein Markenvorrecherche-Protokoll, Wettbewerber-Bildblatt, Blindtest ohne Treffer, Routen-Seite unter 3 MB, ci-kritiker rufen und sichern, " +
    "bei der Abgabe das Paket prüfen. Kann etwas davon nicht laufen, sag ehrlich, was und warum.";
}

if (process.argv[1]?.endsWith("abschluss.mjs")) {
  let roh = "";
  process.stdin.on("data", (d) => (roh += d));
  process.stdin.on("end", () => {
    let eingabe = {};
    try { eingabe = JSON.parse(roh || "{}"); } catch { process.exit(0); }
    const g = pruefe(eingabe);
    if (g) process.stdout.write(JSON.stringify({ decision: "block", reason: g }));
    process.exit(0);
  });
}
