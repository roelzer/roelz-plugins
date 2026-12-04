# Änderungsprotokoll Rat

## 0.1.1 – Lizenzangabe (04.12.2026)
- `plugin.json` hat jetzt das Feld `license` (`UNLICENSED`: wie bisher keine Lizenz erteilt, alle Rechte beim Autor). Der Prüflauf verlangt die Angabe für jedes Plugin.

## 0.1.0 – Erster Rat (02.12.2026)
Anlass: Simon wollte einen „Rat“ aus mehreren KI-Mitgliedern, der Themen bespricht und entscheidet, mit einer Oberfläche, in der er Mitglieder an- und ausschalten kann. Sein Vater hat so etwas als App gebaut.

Grundlage aus der Recherche:
- Den größten Nutzen bringt unabhängiges Antworten plus Abstimmung (Choi et al., NeurIPS 2025, „Debate or Vote“). Lange Debatten bringen wenig, weil sich die Mitglieder anpassen (Wynn et al. 2025). Deshalb nur eine kurze Bewertungsrunde, und eine Stimme ändert sich nur bei einem neuen Argument.
- Ein Rat lohnt sich bei Abwägungen, nicht bei reinen Faktenfragen.
- Ideen (kein Code übernommen) von karpathy/llm-council (Antworten → anonyme Rangliste → Vorsitz) und aiwithremy/claude-skills-llm-council (Denkstile).

Inhalt:
- `mitglieder.json`: Standard mit Fach, Pragmatiker, Langfrist, Nutzer und Risiko (an) sowie Advocatus Diaboli, Erste Prinzipien, Außenseiter und Chancen (zuschaltbar). Vorsitz mit Modell opus.
- Eigene Einstellungen in `~/.claude/rat/mitglieder.json` überschreiben nur die Felder, die drinstehen; eigene neue Mitglieder sind erlaubt.
- `scripts/rat.py` (nur Python-Standardbibliothek): `zeigen`, `schalten`, `aktiv`, `neu`, `pfad`, `pruefen`, `protokoll-ordner`. Mindestens 3 aktive Mitglieder, Hinweis bei gerader Zahl. Schreibt sicher über eine temporäre Datei und überschreibt nie eine kaputte eigene Datei.
- Skill `rat` (`/rat <Frage>`): Frage neutral fassen → Runde 1 parallel und unabhängig → Runde 2 anonym bewerten → Vorsitz zählt → Protokoll in `docs/rat/` im Projekt oder `~/rat-protokolle/`. Kosten: aktive Mitglieder × 2 Agentenläufe.
- Skill `mitglieder` (`/rat:mitglieder`): Liste zeigen, per Auswahl an- und ausschalten, neue Mitglieder anlegen.
- `oberflaeche/rat-einstellungen.html`: eine Datei ohne fremde Server, Schalter je Mitglied, Rollentexte bearbeiten, neue Mitglieder, Prüfung; speichert in Chrome und Edge direkt, sonst per Herunterladen.
- Tests in `tests/test_rat.py`.
- Der Rat im Dev-Team (`plugins/dev-team/wissen/rat.md`) bleibt unverändert.
