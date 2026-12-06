# Ideenliste (Stand 6. Dezember 2026)

Grundsatz seit dem Wochenende: **benutzen statt bauen.** Der Kern bleibt schlank. Etwas aus dieser Liste wird nur umgesetzt, wenn ein echtes Projekt es braucht oder eine Messung es belegt (`plugins/dev-team/evals/README.md`). Der wöchentliche Messlauf passt auf Rückschritte auf.

## Für die nächste Woche (Simons Wünsche)

| Idee | Warum | Wie prüfen |
|---|---|---|
| Video-Skill selbst testen, mit eigener Testumgebung | Simon braucht bald Videos; der Skill ist nie gemessen (die 14 `video-*`-Fälle liefen nie mit HyperFrames) | die `video-*`-Fälle laufen lassen, dann ein echtes Video mit Simon |
| Eigenes kleines Skript `fach/video/scripts/ansehen.py` (Gemini sieht sich das fertige Video an) | statt eines fremden MCP-Servers (`docs` im Notizblock: Risiko, fremder Code) | Gratis-Stufe: Google darf die Daten nutzen, also nur Testvideos ohne Vertrauliches. Veo kostet Geld, nur auf Simons Wort |
| Strengere Selbstprüfung beim Video (Auflösung, Ton, Länge, Untertitel) | Idee aus den skills.sh-Skills | Video-Fälle alt gegen neu |
| Kostenwächter-Grenze für mehrtägige Läufe anheben | heute 4/25/60 Agentenläufe, zu wenig für „drei Tage durchbauen“ | ein langer Testauftrag; prüfen, dass er nach der 5-Stunden-Grenze von selbst weitermacht |
| Simons Namen einstellbar machen, kurze Einrichtungsanleitung | Kollegen und Freunde sollen das Plugin nutzen können | frische Installation in einem leeren Konto ausprobieren |
| Echte Proben mit Simon: eine Website, ein Video, ein mehrtägiger Software-Auftrag | nur echte Aufträge zeigen, was fehlt | Befunde in diese Liste |

## Website

| Idee | Quelle |
|---|---|
| „Gefunden werden“: Bing-Eintrag, `robots.txt`, Texte so schreiben, dass Suchmaschinen und KI-Suchen sie verstehen | skills.sh-Durchsicht |
| Regeln für Kontaktformulare (Spam-Schutz, Datenschutz-Hinweis, Bestätigung) | skills.sh-Durchsicht |

## Rollen und Verschlanken (nur mit Messung, siehe `docs/VERSCHLANKEN.md` Abschnitt 6)

- **Entwickler und Architekt bleiben** (Simons Entscheidung).
- **Kritiker** ist der einzige Kandidat zum Zusammenlegen, weil viele andere Prüfungen dasselbe abdecken. Erst messen (Weg `kunde`, mittelgroßer Auftrag, je 5 Läufe).
- V2 Rat-Berater zusammenlegen, V3 Fachprüfer neu zuschneiden, V4 Tester im Leicht-Weg weglassen, V5 Rechercheur ins Plugin `recherche`, V6 `neues-projekt` + `projekt-aufnehmen`, V8 wenig genutzte Skills prüfen, V9 `ci-blindtest` in `ci-kritiker`, V10 gemeinsame Agenten-Absätze auslagern, V11 doppelte Lektionen aufräumen, V12/V13 Kleinkram.
- Weg `kunde`/`voll`: läuft jetzt mit allen Rollen, kostet aber etwa 4× so viel wie ohne Plugin und brachte bei kleinen und mittleren Aufträgen keinen messbaren Vorteil (`pilot-auswertung/VERGLEICH-V1.md`, `VERGLEICH-V2.md`). Für große Projekte ungemessen.

## Offen aus der Arbeit

| Idee | Stand |
|---|---|
| Werkzeug-Weg (#104) | zurückgestellt: `entwurf-zuerst` war schlechter als auf `main` (3/7 gegen 4/5). Nur neu angehen, wenn ein echtes Projekt es braucht |
| skills.sh als Quelle für `recherche:scout` | nur lesen, nichts installieren |
| Übernahmetest (eine fremde Person übernimmt eine gebaute App) und vollständig nachprüfbare Veröffentlichung der Vergleichsläufe | aus der Kritik von außen; lohnt sich erst, wenn das Plugin weitergegeben wird |
| Schwere Fehler als feste Abnahmebedingung in allen Vergleichen | deutsche Zahlen sind seit 3.64 abgedeckt (offener 🔴 sperrt das Zusammenführen) |
