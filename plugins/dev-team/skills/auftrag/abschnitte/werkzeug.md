# Skill `auftrag` – Weg Werkzeug: kleinstes Werkzeug ohne Agent (Abschnitt)

Teil des Skills `auftrag` (Kern: `skills/auftrag/SKILL.md`). Gilt wie der Kern; du liest diese Datei, wenn du an die Stelle kommst (Landkarte im Kern). `${CLAUDE_PLUGIN_ROOT}` steht hier für den Plugin-Ordner – den echten Pfad nennt der Kern. Wo eine andere Phase gemeint ist: 1–4 `planung.md`, 5–6 `freigabe.md`, 7 `bauen.md`, 8–9 `pruefen-bericht.md`, Phase B `fertigstellung.md`, Kurzwörter `kunde-voll.md` (alle in diesem Ordner).

## Weg Werkzeug (3.60)
**Wann:** nur bei einem **neuen Auftrag** für ein Werkzeug ohne Oberfläche – ein Skript mit einem Zweck, ohne Fremddaten aus dem Netz, ohne Geld oder Fachwerte, die jemand verbindlich nutzt, ohne Kunden- oder Personendaten, ohne Risiko-Auslöser (Passwörter, Anmeldung, Schlüssel, Zahlungen), unter 300 Code-Zeilen. Eine Fix-Runde nach einem Prüfbericht ist **nie** Weg Werkzeug: Für sie gilt immer `bauen.md` (Fix-Schleife). Hat das Werkzeug eine Oberfläche oder fällt einer der Punkte weg, gilt Weg Leicht (Kern) mit `reviewer`.

**Ablauf:** „Kleines Werkzeug – fertig gegen <Uhrzeit>.“, höchstens eine Rückfrage (währenddessen bauen), kein Entwurf, kein Lastenheft, kein Teamplan, **kein Agent** (Simon, 05.12.2026: bei kleinen Tools baut es nur Claude Code; Benchmark: gleich gut, 0,07 $ statt 0,39 $). Selbst bauen mit Tests für die Kernlogik, Schnellprüfung, Commit, Zweig mit PR und zusammenführen, Aufruf zeigen, Bericht mit Verbrauch (Dauer, Agentenläufe: 0), nächste Schritte. Ziel 30 Minuten.

**Selbstprüf-Liste** (statt Reviewer; liest das Werkzeug Dateien oder Eingaben, je zutreffendem Punkt ein grüner Test, im Bericht genannt):
- Zeichenkodierung: Excel-CSV in Windows-1252, UTF-8 mit BOM – Umlaute müssen lesbar ankommen.
- Leere, kaputte und extreme Eingaben (leere Datei, fehlende Spalte, sehr große Werte).
- Deutsche Zahlenschreibweise: `1.250,5` ist 1250,5.
- Zeit, Zeitzone und Sommerzeit, wenn Datum oder Uhrzeit vorkommen.

**Schranke:** `--rolle projektleiter` lässt den Weg Werkzeug nur ohne Oberfläche, Netz, Geld, Fachwerte und Risiko-Auslöser und mit eigenen Tests gelten, bei Datei- oder Eingabe-Werkzeugen mit einem Test zur Zeichenkodierung; sonst verlangt sie den `reviewer` (Weg Leicht).
