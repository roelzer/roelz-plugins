# KI-lesbar: Projekte für die Firmen-KI auffindbar machen

Gilt für jedes Projekt mit `"ki_lesbar": true` in `.claude/dev-team.json`. Das sind Projekte für eine Firma, die eine eigene KI betreibt (Arbeitgeber, Firmenkunde): Alles, was das Team baut, soll diese KI später finden, lesen und erklären können, und bei Programmen mit Daten auch die Daten abfragen können. Die Prüfung `scripts/ki_lesbar.py --pruefen` steht in `zusatzbefehle`, die Test-Schranke hält den Standard also bei jedem Merge.

## Warum so
Der Regelfall ist ein **eigener KI-Server mit eigenem Modell** im Firmennetz (offenes Modell, Oberfläche wie Open WebUI, Dokumentensuche über eingelesene Dateien). Dafür ist der Standard gebaut; er passt aber genauso zu Copilot, ChatGPT oder Claude im Unternehmen, weil er nur offene Formate nutzt:
- **AGENTS.md**: offener Standard für Anleitungen an KI-Agenten, seit Dezember 2025 bei der Agentic AI Foundation der Linux Foundation, gelesen von den gängigen Programmier-Agenten.
- **llms.txt**: Inhaltsverzeichnis in Markdown für KI-Leser (Überschrift, Ein-Satz-Zusammenfassung, Linklisten).
- **Projektkarte** `docs/ki/projekt.json`: feste Felder, damit eine KI oder ein Sammelverzeichnis jedes Projekt gleich auslesen kann.
- **MCP** (Model Context Protocol, ebenfalls Linux Foundation): Standardweg, über den Firmen-KIs Daten aus Programmen abfragen; Microsoft Copilot Studio unterstützt ihn seit 2025 allgemein, ebenso ChatGPT, Claude und Gemini.

## Eigener KI-Server mit eigenem Modell: worauf es ankommt
- **Dokumentensuche zuerst.** Der Server liest Dateien ein und sucht darin Abschnitte zur Frage. Darum: Markdown, je Datei ein Thema, kurze Abschnitte mit sprechenden Überschriften, Fachbegriffe ausgeschrieben, nichts nur in Bildern, PDFs oder Word. Ein PDF in `dokumente` geht nur mit Markdown-Fassung daneben (prüft die Schranke).
- **Volltext zum Einlesen:** `ki_lesbar.py --volltext` schreibt `llms-full.txt` mit allen Text-Dokumenten des Projekts. Diese eine Datei kommt in die Wissensbasis des Servers. Ist sie im Repo, prüft die Schranke, dass sie aktuell ist.
- **Werkzeuge über OpenAPI oder MCP.** Oberflächen für eigene Modelle (z. B. Open WebUI) binden Lese-Schnittstellen direkt als OpenAPI-Werkzeugserver oder als MCP-Server ein. Stufe 2 ist damit schon nutzbar, Stufe 3 kommt, wenn die IT es so will.
- **Kleinere Modelle, kleineres Gedächtnis:** wenige Werkzeuge mit klaren Namen in der Sprache der Nutzer, kurze Antworten (Seiten, Filter statt alles auf einmal), Fehlermeldungen als Satz.
- **Nur im Firmennetz:** Schnittstellen sind nur intern erreichbar, Anmeldung über das Firmenkonto bzw. einen eigenen Dienstschlüssel des KI-Servers mit Leserechten. Daten verlassen die Firma nicht.

## Stufe 1 – jedes Projekt (Pflicht, prüft die Schranke)
1. `ki_lesbar.py --anlegen` legt `AGENTS.md`, `llms.txt` und `docs/ki/projekt.json` aus `vorlagen/ki-lesbar/` an; nichts wird überschrieben.
2. Platzhalter `<<…>>` ausfüllen: Zweck, Nutzer, Fachgebiet, Status, Stand, **Fachbegriffe** (die Wörter, nach denen Kollegen fragen), **Daten** (was liegt wo, was ist vertraulich), Dokumente.
3. Doku in **Markdown** im Repo (Volltext für den KI-Server: `ki_lesbar.py --volltext`), nicht nur als PDF oder Word. Jede Datei, die die KI lesen soll, steht in `llms.txt` und in `dokumente` der Projektkarte.
4. Bei jeder Änderung am Zweck, an Daten oder Schnittstellen: Projektkarte und `stand` nachziehen (gehört zur Fertigstellung des Auftrags).

## Stufe 2 – Programme mit eigenen Daten
Die KI soll Daten abfragen können, ohne in die Datenbank zu greifen:
- **Lese-Schnittstelle** mit Beschreibung als OpenAPI (`docs/ki/openapi.json`), in der Projektkarte als `{"art": "rest", "beschreibung_datei": "docs/ki/openapi.json", "nur_lesen": true}`; oder ein **Export** (CSV/JSON, `"art": "export"`) für Datenbestände ohne Server.
- Nur lesend. Schreibender Zugriff nur mit `schreiben_begruendung` und eigener Sicherheitsprüfung.
- Anmeldung über das Firmenkonto, die Rechte der Nutzer gelten auch für die KI. Keine Schlüssel im Repo.

## Stufe 3 – direkte Anbindung per MCP (sobald die Firmen-KI es nutzt)
- Ein **MCP-Server nur zum Lesen** je Programm (oder ein gemeinsamer für mehrere), der dieselbe Lese-Schnittstelle nutzt; Werkzeugliste als Datei (`"art": "mcp"`, `beschreibung_datei`).
- Werkzeugnamen und -beschreibungen in den Fachbegriffen der Nutzer, nicht in Code-Namen.
- Stufe 2 und 3 sind Risiko-Auslöser „Anbindung an KI- oder andere externe Dienste“: `sicherheitspruefer` ist Pflicht.

## Sammelverzeichnis
`ki_lesbar.py --katalog <Ordner mit Projekten> --ausgabe PROJEKTE.md` sammelt alle Projektkarten in ein Verzeichnis (Markdown für Menschen und KI, daneben `PROJEKTE.json`). Das ist der eine Einstiegspunkt, den man der Firmen-KI gibt. Es gehört in ein Repo bzw. einen Ablageort der Firma, nie in dieses öffentliche Repo.

## Vertraulich
Projektkarten, Verzeichnis und Doku enthalten Firmenwissen. Sie bleiben in den Firmen-Repos. Ins Dev-Team zurück fließt nur Allgemeines, ohne Firmen-, Produkt- oder Personennamen.
