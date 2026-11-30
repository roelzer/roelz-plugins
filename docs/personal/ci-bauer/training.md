# Training CI-Bauer

Nicht committet. Je Testfall ein Abschnitt: was hakte, was am Plugin geändert wurde.

## c2 – IT-Beratung für Arztpraxen („mach einfach“), 30.11.2026
Arbeitsordner: `scratchpad/ci-test/it-beratung/ci/halbacht/` (außerhalb des Repos). Name „halbacht“ = Platzhalter-Vorschlag. Bis Stopp 1: Routen-Seite 0,77 MB, Handy-Prüfung ok. Dauer nach der Uhr der Umgebung etwa 15 min (die Uhr wirkt gestaucht; gefühlt eher 45–60 min Arbeit).

**Nachbesserungen am Plugin**
1. `scripts/logo_pruefen.py` – P8 wertet `routen.md` jetzt nur im eigenen Abschnitt `## Route <R>` aus (neue Funktion `route_abschnitt`). Vorher bekamen alle drei Routen „Schutzschild“ angekreidet, weil das Wort im Branchenstandard-Absatz und in Route C stand. Test `test_klischee_nur_im_eigenen_routen_abschnitt`.
2. `scripts/mockups.mjs` – neue Szene `aufkleber` (Geräteaufkleber auf einem betreuten Gerät, Text über `aufkleber` in route.json). Für IT/Wartung fehlte eine Branchen-Anwendung. (Website-Navigation über `nav` hatte der c4-Agent schon eingebaut – vorher stand dort fest „Werkstatt“.)
3. `skills/bauen/SKILL.md` –
   - Abschnitt 1: kein Name und niemand erreichbar → Platzhalter-Vorschlag, markiert; Route mit Namensbezug braucht Risiko + Rückfallroute.
   - Abschnitt 3: Brand New hinter Bezahlschranke (nur erstes Logobild) → „teilweise gesehen“, nicht mitzählen; Studio-Seiten bevorzugen.
   - Abschnitt 4.3: P1 misst Fläche, nicht Lesbarkeit (Ziffern im Zeichen bestehen P1 trotzdem); P8 nur im eigenen Abschnitt; in `logo/` nur Logo-Fassungen (weißes Hilfszeichen für die Seite nach `routen/<r>/seite/`).
   - Abschnitt 4.6: Szene `aufkleber` und Feld `nav` in der Szenenliste.

**Beobachtungen, nicht behoben**
- P1 erkennt nicht, dass „7.30“ im Zeichen bei 16 px unlesbar ist (Flächenerhalt 0,997). Eine Prüfung „Innenräume/Gegenformen laufen zu“ wäre nötig; die Doku nennt das als Hinweis, gemeldet wurde nichts.
- Prüfbild-Namen werden lang (`logo-arbeit-routen-a-logo.png`), wenn man aus `ci/<name>/` heraus aufruft. Kosmetisch.
- Kein Agent-Werkzeug in der Sitzung → Kritik als Selbstprüfung (Skill deckt das ab).
- DPMAregister liefert aus dem Container nur eine Weiterleitung → Vorrecherche „offen“ (wie im Schreinerei-Probelauf).
- Klischee-Falle: keine Route nutzt Kreuz, Schaltkreis, Schutzschild oder Zahnrad. Route C (Türschild) löst das Stichwort „Schild“ aus und ist mit „Klischee: … – Wendung: …“ begründet.
- Schwachstelle beim Zeichnen: Route A (gestaffelte Karteireiter) landet nah am Ordner-Symbol – Markentausch-Test nur teilweise; Selbstprüfung „nachbessern“. Der erste Entwurf der Booleans (Schatten durch Verschieben) hinterließ Splitter; explizite Aussparungs-Rechtecke waren sauber.
