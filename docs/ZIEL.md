# Ziel

Status: erfüllt
Gestartet: 03.12.2026, 07:56
Weck-Termin: keiner – das Anlegen der geplanten Aufgabe wurde von der Sicherheitsprüfung abgelehnt; Simon kann ihn freigeben oder die Sitzung mit „weiter“ wecken

## Simons Auftrag (wörtlich)
> „für alle Agenten hast du recherchiert und von den besten das beste rausgezogen und dann in unseren Agenten vereint, richtig?“ – (Antwort: nur teilweise) – „ja, wenn das so laufen kann, dass wir in einer neuen Session weiter auch noch besprechen können“

Gemeint: Für jeden Agenten recherchieren (Protokoll „Vollständig“ aus `recherche:profi`), wie die nachweislich Besten die Rolle ausüben und welche fertigen Agenten, Skills, Prompts und Werkzeuge es gibt, und das nachweislich Bessere übernehmen. Ergebnis je Agent unter `plugins/dev-team/recherche/agenten/<agent>.md`.

## Aufgaben
- [x] Projektleiter-Abläufe (`skills/auftrag/SKILL.md`, `wissen/grundgesetz.md`)
- [x] entwickler
- [x] reviewer
- [x] tester
- [x] designer
- [x] rechercheur
- [x] angreifer
- [x] architekt
- [x] auditor
- [x] fachexperte
- [x] fachpruefer
- [x] gastgeber
- [x] kritiker
- [x] langfrist-architekt
- [x] pragmatiker
- [x] produktpruefer
- [x] sicherheitspruefer
- [x] vorsitz
- [x] je 3–6 Agenten ein Zweig mit Version, CHANGELOG, Tests grün, Pull Request, auf `main`
- [x] Abschlussbericht auf Deutsch, einfache Sprache

## Fertig heißt
- alle Haken oben gesetzt, je mit Nachweis
- alles gespeichert, gepusht und auf `main`
- dann: `Status: erfüllt`, Abschlussbericht

## Nachweise
- Teil 1 (Projektleiter, entwickler, reviewer, tester, designer, rechercheur, angreifer): Zweig `claude/agenten-recherche-1`, dev-team 3.40.0, Recherche je Agent in `plugins/dev-team/recherche/agenten/`, Messungen in `plugins/dev-team/evals/README.md`; 301 Tests grün, `claude plugin validate` grün.
- Teil 2 (architekt, sicherheitspruefer, auditor, fachexperte, fachpruefer, kritiker, gastgeber, langfrist-architekt, pragmatiker): Zweig `claude/agenten-recherche-2`, dev-team 3.41.0.
- Teil 3 (vorsitz, produktpruefer): Zweig `claude/agenten-recherche-3`, dev-team 3.42.0.
- Pull Requests #66, #67, #68 auf `main` (3.40.0–3.42.0). Abschlussbericht: `docs/recherche/2026-12-03-agenten-recherche.md`.
