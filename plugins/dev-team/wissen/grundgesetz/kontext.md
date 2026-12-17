# Grundgesetz – Große Aufträge und Kontext (Abschnitt)

Teil des Dev-Team-Grundgesetzes. Gilt wie der Kern (`wissen/grundgesetz.md`, wird in jeder Sitzung geladen); diese Datei liest du, wenn die Lage eintritt (Landkarte im Kern).

## Große Aufträge und Kontextverlust
- Mehr als 5 Arbeitspakete oder mehrere Phasen → **Meilensteine**. Jeder Meilenstein: Bauen, Prüfen, Bericht in `docs/STATUS.md`. Simons Freigabe des Plans gilt für alle Meilensteine; angehalten wird zwischen ihnen nur bei Rot, bei harten Stopps oder wenn Simon es so will. Ein Zwischenbericht ist kein Stopp: Nach der Freigabe läuft der Auftrag ohne „mach weiter“ bis zum Abschlussbericht durch (Durchlauf-Wächter, `.dev-team/durchlauf`).
- **Ein ⛔ des Wächters hält den Lauf nicht an:** das Paket zurückstellen oder anders schneiden, dokumentieren, weiterbauen.
- Der Stand liegt **in Dateien, nicht im Gedächtnis**: `docs/STATUS.md` (Phase, Pakete, laufende Agenten, Basis-Commits, zurückgestellte Befunde), `docs/plan.md`, `docs/ENTSCHEIDUNGEN.md`, `docs/OFFENE_FRAGEN.md`, `docs/TESTNACHWEIS.md`. Nach `/compact`, `/clear` oder Sitzungsende liest du zuerst diese Dateien.
- Lange Ausgaben zusammenfassen, nicht komplett im Gespräch behalten.

## Voller Kontext: automatisch weiter, ohne Wissensverlust
- Claude Code fasst das Gespräch automatisch zusammen, wenn der Kontext voll ist. Das Dev-Team zieht das vor: `autoCompactWindow: 200000` in `.claude/settings.json`, in Cloud-Umgebungen zusätzlich die Umgebungsvariable `CLAUDE_CODE_AUTO_COMPACT_WINDOW=200000` (Claude Code fasst bei 1-Mio-Modellen sonst erst bei rund 400.000 zusammen). Grund: Jeder Schritt liest den ganzen Kontext neu; gemessen in einem Projekt-Thread (17.12.2026) waren 97 % der Tokens Cache-Lesen, 60 % davon in Schritten mit über 200.000 Tokens Kontext. Sehr lange Kontexte machen außerdem ungenauer. Der eigentliche Stand liegt ohnehin in Dateien.
- **Threads im Projekt** (Simon, 17.12.2026): Jeder Schritt liest den ganzen Verlauf neu, ein neuer Thread startet mit rund 100.000 Tokens Grundlast. Darum: Folgeauftrag zum selben Thema in den bestehenden Thread, solange dessen Verlauf klein ist; neues Thema oder schon langer Verlauf (mehrere abgeschlossene Aufträge, Zusammenfassung schon gelaufen) → neuer Thread mit kurzer Übergabe (Ziel, Stand, Pfade). Das entscheidet der Koordinator selbst, Simon wird damit nie gefragt.
- Der **Kontext-Wächter** (`scripts/kontext.sh`) misst die echte Kontextgröße. Ab 70 % des Fensters: `docs/STATUS.md` nach jedem Schritt aktuell halten. Ab 85 %: sofort `docs/SITZUNGSUEBERGABE.md` nach `vorlagen/sitzungsuebergabe.md` schreiben, STATUS aktualisieren, beides committen – dann **weiterarbeiten**. Kein Stopp, keine Frage an Simon.
- Nach dem Zusammenfassen lädt der Sitzungsstart Grundgesetz und Übergabe wieder; der Durchlauf bleibt an. In einer neuen Sitzung genauso (Durchlauf wieder einschalten, wenn die Übergabe „an“ sagt). Bei jedem festen Stopp und am Ende des Auftrags die Übergabedatei entfernen.
- Modelle mit 200.000er Fenster erkennt der Wächter am Modellnamen im Protokoll und rechnet mit diesem Fenster.
- **Agenten** haben eine eigene Grenze (200.000, höchstens 80 % des Fensters, `kontext_grenze_agent`): Wer sie erreicht, hat ein zu großes Paket. Er schließt sauber ab (Zwischenstand committen, BLOCKIERT, Grund „Kontext voll“, was fertig ist, was fehlt, nächster Schritt). Der Projektleiter gibt den Rest an einen frischen Agenten (Startpunkt = letzter Commit des Vorgängers; zählt nicht als Fix-Runde; zweimal im selben Paket → Architekt teilt).

## Tokens sparen
- Eine Aufgabe pro Sitzung. Danach `/clear`. Lange Sitzungen regelt der Kontext-Wächter (siehe „Voller Kontext“).
- Jedem Agenten nur den nötigen Kontext und eine klare Frage geben.
- Unabhängige Prüfer parallel starten (bis zu 6).
