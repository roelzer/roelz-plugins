# roelz-plugins

Claude-Code-Marktplatz mit diesen Plugins:

- `plugins/dev-team` – festes Senior-Entwicklungsteam (Version 3.54): Projektleitung, Architekt, Entwickler (auch parallel), unabhängige Prüfer, verdeckte Abnahmetests, Test-Schranke technisch erzwungen, Reverse Engineering (`zerlegen`), Personaler (`einstellen`: neue Agenten, Skills und Plugins mit Profi-Recherche und gemessener Probearbeit) und Agentenbauer (`agentenbauer`: bestehende Agenten nachschulen und verbessern), ein Rat für Abwägungen (`dev-team:rat`: Berater antworten unabhängig, ein Vorsitz entscheidet, Mitglieder zuschaltbar); jede Regeländerung gemessen (`plugins/dev-team/evals/README.md`)
- `plugins/dev-team-tafel` – Tafel neben dem Chat: wer im Dev-Team gerade arbeitet, Ergebnisse, Sperren, Teststand
- `plugins/website` – **in Probearbeit**, der Website-Bauer: Vereins-, Firmen-, Muster- und Projektseiten mit 3D auf Spitzenniveau, nur kostenlose Werkzeuge, kein KI-Look
- `plugins/ci` – **in Probearbeit**, der CI-Bauer: Erscheinungsbild für kleine Unternehmen und Vereine (Routen in Anwendungen, Logo-Satz, Farbe, Schrift, Brandbook, Design-Tokens für den Website-Bauer), nur kostenlose Werkzeuge, keine Bildgeneratoren
- `plugins/spiele` – **in Probearbeit**, der Spiele-Bauer: eigene kleine Browserspiele für Handy und Laptop (2D/3D), Mini-Spiele für Vereins- und Firmenseiten, nur kostenlose Werkzeuge, keine fremden Server
- `plugins/recherche` – Profi-Recherche (wie die Besten arbeiten, GitHub-Suche mit viralen Repos und Kopien-Erkennung), Tool-Scout `recherche:scout` (prüft fertige Skills/Agenten/Plugins vor der Installation, installiert nie selbst), YouTube über die offizielle Schnittstelle mit wörtlicher Mitschrift (Gemini) und der wöchentliche Nachtlauf Rechercheur → Trend-Scout → Agentenbauer
- `plugins/video` – **zurückgestellt bis bessere Hardware**, der Video-Editor: Erklär-, Produkt- und Vorführvideos, Reels, Trailer und Schnitte auf Profi-Niveau, nur mit kostenlosen lokalen Werkzeugen

Keines enthält Firmen- oder Kundenwissen.

**Umzug:** tool-scout ist jetzt `recherche:scout`; tool-scout deinstallieren (`claude plugin uninstall tool-scout@roelz-plugins`), recherche aktualisieren bzw. installieren (`claude plugin install recherche@roelz-plugins`). Ebenso ist rat jetzt `dev-team:rat` (Mitglieder: `/dev-team:rat mitglieder`; eigene Einstellungen in `~/.claude/rat/mitglieder.json` gelten weiter); rat deinstallieren (`claude plugin uninstall rat@roelz-plugins`) und dev-team aktualisieren. Ebenso ist personal jetzt im Dev-Team: `/dev-team:einstellen` (neue Mitarbeiter) und `/dev-team:agentenbauer` (nachschulen, vorher `/personal:nachschulen`); personal deinstallieren (`claude plugin uninstall personal@roelz-plugins`) und dev-team aktualisieren. Der letzte Stand der alten Plugins liegt in der Git-Historie.

Einrichtung und Nutzung: siehe [ANLEITUNG.md](ANLEITUNG.md). Prüfberichte: [3.5.0](docs/AUDIT-3.5.0.md), [Systemaudit 3.4.0](docs/AUDIT-SYSTEM-3.4.0.md), [3.3.0](docs/AUDIT-3.3.0.md), [3.1.0](docs/AUDIT-3.1.0.md), [3.0.0](docs/AUDIT-3.0.0.md), [2.4.0](docs/AUDIT-2.4.0.md). Woher die Agentenregeln stammen: [docs/VORBILDER.md](docs/VORBILDER.md).

**Dieses Repo ist öffentlich.** Darum gilt: keine Passwörter, Schlüssel, Konto-, Kunden- oder Arbeitgeberdaten, keine internen Werte oder Unterlagen, keine Namen von Kunden oder Firmen. Das gilt auch für Lektionen und die Fachwissen-Bibliothek.
