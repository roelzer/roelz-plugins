# roelz-plugins

Claude-Code-Marktplatz mit diesen Plugins:

- `plugins/dev-team` – festes Senior-Entwicklungsteam (Version 3.55): Projektleitung, Architekt, Entwickler (auch parallel), unabhängige Prüfer, verdeckte Abnahmetests, Test-Schranke technisch erzwungen, Reverse Engineering (`zerlegen`), Agentenbauer, ein Rat für Abwägungen (`dev-team:rat`: Berater antworten unabhängig, ein Vorsitz entscheidet, Mitglieder zuschaltbar), Fach-Skills mit eigenem Prüfer, die direkt laufen statt über das volle Team (`dev-team:website` Website-Bauer, `dev-team:ci` CI-Bauer, `dev-team:spiel` Spiele-Bauer – alle drei in Probearbeit –, `dev-team:video` Video-Editor, bei schwacher Hardware zurückgestellt), eine Veröffentlichen-Sperre für alles (grüne Prüfung + Simons Satz); jede Regeländerung gemessen (`plugins/dev-team/evals/README.md`)
- `plugins/dev-team-tafel` – Tafel neben dem Chat: wer im Dev-Team gerade arbeitet, Ergebnisse, Sperren, Teststand
- `plugins/recherche` – Profi-Recherche (wie die Besten arbeiten, GitHub-Suche mit viralen Repos und Kopien-Erkennung), Tool-Scout `recherche:scout` (prüft fertige Skills/Agenten/Plugins vor der Installation, installiert nie selbst), YouTube über die offizielle Schnittstelle mit wörtlicher Mitschrift (Gemini) und der wöchentliche Nachtlauf Rechercheur → Trend-Scout → Agentenbauer
- `plugins/personal` – der Personaler: stellt neue Agenten, Skills und Plugins ein (Profi-Recherche, Stellenausschreibung, gemessene Probearbeit) und schult bestehende nach

Keines enthält Firmen- oder Kundenwissen.

**Umzug:** tool-scout ist jetzt `recherche:scout`; tool-scout deinstallieren (`claude plugin uninstall tool-scout@roelz-plugins`), recherche aktualisieren bzw. installieren (`claude plugin install recherche@roelz-plugins`). Ebenso ist rat jetzt `dev-team:rat` (Mitglieder: `/dev-team:rat mitglieder`; eigene Einstellungen in `~/.claude/rat/mitglieder.json` gelten weiter); rat deinstallieren (`claude plugin uninstall rat@roelz-plugins`) und dev-team aktualisieren. Seit Dev-Team 3.55 sind auch website, ci, spiele und video Skills im Dev-Team (`/dev-team:website`, `/dev-team:ci`, `/dev-team:spiel`, `/dev-team:video`); die vier Plugins deinstallieren (`claude plugin uninstall website@roelz-plugins` usw.) und dev-team aktualisieren. Der letzte Stand der alten Plugins liegt in der Git-Historie.

Einrichtung und Nutzung: siehe [ANLEITUNG.md](ANLEITUNG.md). Prüfberichte: [3.5.0](docs/AUDIT-3.5.0.md), [Systemaudit 3.4.0](docs/AUDIT-SYSTEM-3.4.0.md), [3.3.0](docs/AUDIT-3.3.0.md), [3.1.0](docs/AUDIT-3.1.0.md), [3.0.0](docs/AUDIT-3.0.0.md), [2.4.0](docs/AUDIT-2.4.0.md). Woher die Agentenregeln stammen: [docs/VORBILDER.md](docs/VORBILDER.md).

**Dieses Repo ist öffentlich.** Darum gilt: keine Passwörter, Schlüssel, Konto-, Kunden- oder Arbeitgeberdaten, keine internen Werte oder Unterlagen, keine Namen von Kunden oder Firmen. Das gilt auch für Lektionen und die Fachwissen-Bibliothek.
