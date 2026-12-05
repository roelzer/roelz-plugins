// W20 Drehbuch (handwerk.md 1c, Skill 2d): liest arbeit/drehbuch.md und prüft, ob die Bewegung zum Zweck passt.
// Über der Tabelle steht eine Zeile `Zweck: website` oder `Zweck: erlebnis`.
//   erlebnis (Kampagne, Produktstart, Showroom): das Wow zieht sich durch – jedes Drittel laut, Motiv dreimal, eigene Übergänge.
//   website (Firma, Praxis, Verein, Handwerk; auch wenn die Zeile fehlt): höchstens 2 laute Momente, der Rest ruhig
//   (Simon, 30.11.2026: „für eine normale Website wahrscheinlich zu viel animiert“).
// Spalten: Abschnitt | laut/leise | Baustein | Übergang hinein | Rolle des Motivs | Grundfarbe | Text-Bewegung | Abgang
// Rückgabe: Liste [schwere, code, text, beleg]. Eigenes Modul, damit es ohne Browser testbar ist.
export function drehbuchZweck(text) {
  const m = (text || "").match(/^\s*[*_]*zweck[*_]*\s*:\s*[*_]*\s*(website|erlebnis)/im);
  return m ? m[1].toLowerCase() : null;
}

export function drehbuchBefunde(text) {
  const raus = [];
  if (text == null) return [["Hinweis", "W20", "arbeit/drehbuch.md fehlt – Zweck (website/erlebnis) und je Abschnitt laut/leise, Baustein, Übergang, Motiv-Rolle festlegen (handwerk.md 1c, Skill 2d)", ""]];
  const zeilen = text.split("\n").filter((z) => /^\s*\|/.test(z) && !/^\s*\|[\s:|-]+\|\s*$/.test(z))
    .map((z) => z.trim().replace(/^\||\|$/g, "").split("|").map((x) => x.trim()));
  const daten = zeilen.filter((z) => !/^abschnitt$/i.test(z[0] || ""));
  if (daten.length < 3) return [["Hinweis", "W20", "arbeit/drehbuch.md hat weniger als 3 Abschnitte – Tabelle nach handwerk.md 1c", ""]];
  const istLaut = (z) => /^laut/i.test(z[1] || "");
  let zweck = drehbuchZweck(text);
  if (!zweck) {
    raus.push(["Hinweis", "W20", "Drehbuch ohne Zeile „Zweck: website“ oder „Zweck: erlebnis“ – geprüft als normale Website (Skill 2d)", "Skill 2d"]);
    zweck = "website";
  }
  const n = daten.length;

  if (zweck === "website") {
    const laut = daten.filter(istLaut).length;
    if (laut > 2) raus.push(["P0", "W20", `Drehbuch: ${laut} laute Momente für eine normale Website – höchstens 2, der Rest ruhig und normal scrollend (Simon, 30.11.2026: „zu viel animiert … eher Video“). Lange Geschichten als Erklärvideo, oder „Zweck: erlebnis“, wenn es wirklich eine Erlebnisseite ist`, "Skill 2d"]);
    if (laut === 0) raus.push(["Hinweis", "W20", "Drehbuch: kein lauter Moment – auch eine normale Website braucht einen Moment, den man sich merkt (meist der Einstieg)", "handwerk.md 1b"]);
    if (daten[0].length >= 8) {
      const weg = daten.filter((z) => istLaut(z) && /^\s*(aus|ausblenden|fade|verschwindet|schrumpft)\b/i.test(z[7] || "")).length;
      if (weg) raus.push(["Hinweis", "W20", `Drehbuch: ${weg} laute Momente gehen nur durch Ausblenden – das Verschwinden ist auch ein Moment (Simon: „hat billig gewirkt“)`, "handwerk.md 1c Punkt 9"]);
    }
    return raus;
  }

  const drittel = [0, 1, 2].map((k) => daten.slice(Math.floor((k * n) / 3), Math.floor(((k + 1) * n) / 3)));
  const ohne = drittel.map((d, k) => (d.some(istLaut) ? null : ["oberen", "mittleren", "unteren"][k])).filter(Boolean);
  if (ohne.length) raus.push(["P0", "W20", `Drehbuch (Erlebnisseite): im ${ohne.join(" und im ")} Drittel kein lauter Moment – das Wow muss sich durchziehen (Simon, 24.11.2026)`, "handwerk.md 1c Punkt 3"]);
  const motiv = daten.filter((z) => (z[4] || "").replace(/[-–—]/g, "").trim()).length;
  if (motiv < 4) raus.push(["Hinweis", "W20", `Drehbuch: das Motiv kommt nur in ${motiv} Abschnitten vor (Einstieg plus mindestens drei)`, "handwerk.md 1c Punkt 1"]);
  const blass = daten.filter((z) => /^\s*(von unten )?(einblenden|fade|erscheint)\b|^\s*$/i.test(z[3] || "")).length;
  if (blass > 1) raus.push(["Hinweis", "W20", `Drehbuch: ${blass} Abschnitte ohne eigenen Übergang (nur einblenden)`, "handwerk.md 1c Punkt 2"]);
  if (daten[0].length >= 8) {
    const weg = daten.filter((z) => /^\s*(aus|ausblenden|fade|verschwindet|schrumpft)\b/i.test(z[7] || "")).length;
    if (weg) raus.push(["Hinweis", "W20", `Drehbuch: ${weg} Abschnitte gehen nur durch Ausblenden – das Verschwinden ist auch ein Moment (Simon: „hat billig gewirkt“)`, "handwerk.md 1c Punkt 9"]);
  }
  return raus;
}
