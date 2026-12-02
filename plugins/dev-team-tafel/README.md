# Dev-Team-Tafel

Eine Tafel neben dem Chat, die zeigt, was das Dev-Team gerade macht. Seit 0.8 ist sie in der App, am Desktop und in VS Code **ein durchgestaltetes Bild** (hell und dunkel), im Terminal Text – damit der Projektleiter im Durchlauf nichts in den Chat schreiben muss:

- **🔴 Braucht dich** ganz oben, wenn der Lauf angehalten hat (Grund aus `docs/STATUS.md`), und die Zahl offener Fragen an dich (`docs/OFFENE_FRAGEN.md`).
- **Phasen-Leiste (seit 0.7):** Entwurf → Bauen → Fertigstellung → Schlussprüfung → Auf main, aus `**Phase:**` im Stand-Kasten. Ab der Schlussprüfung: „Kannst du schon durchklicken“ mit Knopf zur Vorschau (`**Vorschau:**`).
- **Stand-Kasten:** Jetzt / Zuletzt fertig / Als Nächstes / Geschätzt fertig / Fortschritt, und ob der Durchlauf aktiv ist.
- **Statusleiste:** eine Kurzzeile („Dev-Team: 🟢 3 von 5 Paketen“), auch wenn die Tafel zu ist.

- **Team als Organigramm (seit 0.5, als Grafik seit 0.6 – im Terminal als Text):** Projektleiter oben (mit „Jetzt“ aus dem Stand-Kasten), darunter Planung, Bauen, Prüfen, Beraten. Jede Rolle zeigt, ob sie gerade arbeitet (● mit Auftrag und Laufzeit) oder zuletzt fertig wurde (✓/✗ mit Ampel, Ergebnis und wie lange her). Rollen ohne Einsatz stehen grau in einer Zeile. Quelle: laufende Agenten der Sitzung und `docs/AGENTEN_LOG.md`, also auch Agenten anderer Sitzungen im selben Ordner.
- **Phase und Ampel** aus `docs/STATUS.md` des Projekts.
- **Sperren und Warnungen** des Wächters (⛔/⚠).
- **Letzter Testnachweis** aus `docs/TESTNACHWEIS.md`.

Die Tafel liest nur. Sie ändert nichts am Projekt und blockiert nichts; fällt sie aus, arbeitet das Team normal weiter.

## Einschalten
1. `claude plugin marketplace update roelz-plugins` (holt die neueste Version von GitHub).
2. `claude plugin install dev-team-tafel@roelz-plugins`
3. Claude Code bzw. VS Code neu starten. Die Tafel öffnet sich beim Start; sonst `/tafel` eingeben.

Die Tafel aktualisiert sich alle fünf Sekunden.

**Welches Projekt?** Der Arbeitsordner, wenn er ein Dev-Team-Projekt ist. Sonst (Cloud-Sitzungen starten im Ordner über den Repos) das Projekt, in dem die Sitzung gerade Dateien anfasst; vorher das Projekt, dessen Team zuletzt gearbeitet hat (laut Agenten-Protokoll). Projekte ohne Team-Arbeit werden nie geraten. Der Name steht im Kopf.
