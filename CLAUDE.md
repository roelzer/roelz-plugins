# roelz-plugins – Regeln für Claude

Öffentliches Repo mit Simons Claude-Code-Plugins: **dev-team**, **recherche**, **dev-team-tafel**. Früher eigene Plugins sind jetzt Skills im Dev-Team: `dev-team:design`, `dev-team:website`, `dev-team:ci`, `dev-team:spiel`, `dev-team:video`, `dev-team:rat`, `dev-team:einstellen` (Agenten nachschulen: `dev-team:agentenbauer`); tool-scout ist `recherche:scout`. Deutsch, einfach; Simon liest keinen Code.

- **Nie direkt auf `main` pushen.** Arbeit auf einem Zweig `claude/<thema>`, dann Pull Request über `gh api repos/roelzer/roelz-plugins/pulls` und zusammenführen (`gh api -X PUT …/pulls/<n>/merge -f merge_method=merge`).
- Bei jedem Pull Request läuft `.github/workflows/pruefen.yml`; zusammenführen erst, wenn er grün ist.
- **Vor dem Zusammenführen:** Tests (`python3 -m pytest -q plugins/<plugin>/tests`), `claude plugin validate plugins/<plugin>`, bei dev-team zusätzlich `bash plugins/dev-team/scripts/pruefe-plugin.sh` und die Kern-Messung `python3 plugins/dev-team/scripts/messen.py` (kein Rückschritt). Version und CHANGELOG des Plugins anpassen.
- **Öffentlich:** keine Kunden-, Firmen- oder Arbeitgebernamen, keine persönlichen Daten von Simon, keine Schlüssel – auch nicht in Suchanfragen.
- Änderungen an Regeln nur mit Messung (`plugins/dev-team/evals/README.md`, Skill `dev-team:agentenbauer`).
