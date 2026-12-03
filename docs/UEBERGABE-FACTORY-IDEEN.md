# Übergabe: drei Verbesserungen aus dem „Software Factory“-Video (Stand 03.12.2026)

Für die Sitzung, die das baut. Erst ganz lesen, dann `docs/UEBERGABE-SITZUNG.md` (Abschnitt „Simon“) und die Hausregeln in `plugins/dev-team/evals/README.md`.

## Herkunft
Simon hat drei YouTube-Abschriften geschickt: ein Video über „Software Factories / Dark Factories“ (Claude Code auf eigenem Server, GitHub-Issues als Warteschlange, Eingangsprüfung, unabhängige Abnahme, Kennzahlen je Lauf) und zwei Videos mit Alltags-Anwendungen von Claude. Der Abgleich mit dem Dev-Team ergab: Das meiste ist schon da (verdeckte Abnahmetests, unabhängige Prüfer, Lastenheft als Vertrag, Rückfragen mit Antworten, Jack und Cloud-Sitzungen statt Server, Vorschau-Link, ein Grundgesetz für alle Projekte). Simon hat diese drei Lücken zum Bauen ausgewählt:

1. Kennzahlen je Auftrag (dev-team)
2. Pull Request als Abnahmeprotokoll (dev-team)
3. Lern-Playbook aus einem YouTube-Kanal (recherche)

**Bewusst nicht übernommen:** eigener Server/VPS, GitHub-Projects-Board, automatisches Mergen ohne Review, Eingangsprüfung des Lastenhefts (später, nur mit Messfall).

## Allgemein
- Simon liest keinen Code, will kurze deutsche Berichte mit Empfehlung. Merges nach grünen Tests sind an Claude delegiert (immer per Pull Request, nie `git push` auf `main`).
- Je Plugin: Version in `.claude-plugin/plugin.json` hochzählen, Eintrag in `CHANGELOG.md`, Tests grün.
- Prüfen vor dem PR: `python3 -m unittest discover -s plugins/dev-team/tests`, `bash plugins/dev-team/scripts/pruefe-plugin.sh`, `python3 -m unittest discover -s plugins/recherche/tests`.
- Nur Python-Standardbibliothek, keine neuen Abhängigkeiten. Repo ist öffentlich: keine Kunden-, Firmen- oder Zugangsdaten.
- Hausregel: Eine neue *Verhaltensregel* bleibt nur mit Messfall (`evals/`). Die Punkte 1 und 2 sind überwiegend mechanisch (Skript, Vorlage) und brauchen dafür Unit-Tests, keinen Eval. Ein Eval ist bei 2 optional, falls die Vorlage nicht benutzt wird.

---

## 1. Kennzahlen je Auftrag (dev-team, „Factory Stats“)

**Warum:** Heute gibt es nur eine Kennzahl je *Agentenlauf* (`.dev-team/kennzahlen.jsonl`, geschrieben von `scripts/agenten-log.sh`: Ereignisse `start`/`ende` mit `ts`, `agent`, `modell`, `ampel`, `kritisch`, `wichtig`). Es fehlt der Blick je *Auftrag*. Die Übergabe nennt das als offene Baustelle: „Zeitschätzungen bisher kaum gemessen“. Im Video: „Jeder Lauf wird mit Dauer, Schritten und Ergebnis festgehalten … wie lange eine Aufgabe im Schnitt braucht, wie oft die Prüfung Rückfragen hat, wie oft die Abnahme beim ersten Mal besteht“. So lässt sich nach jeder Änderung am Grundgesetz sehen, ob es besser wurde.

**Bauen:**
- Neues Skript `plugins/dev-team/scripts/auftrag_kennzahlen.py`:
  - `--start --titel "<Auftrag>" --geschaetzt "<Uhrzeit>" --groesse werkzeug|app` beim Auftragsbeginn (nach der Kurz-Planung oder Startfreigabe)
  - `--ereignis rueckfrage|rat|fixrunde|blind-gruen|blind-rot|schaetzung-verschoben` unterwegs
  - `--ende --ergebnis main|pr-offen|abgebrochen` am Ende
  - Ablage: eine Zeile JSON je Ereignis in `.dev-team/auftraege.jsonl`, wie `kennzahlen.jsonl`, nicht im Repo
- Auswertung `--bericht` (Ausgabe auf Deutsch, kurz), je Auftrag und als Mittelwert der letzten N:
  - Dauer (Start bis Ende) und Abweichung von der Schätzung in Minuten und Prozent, getrennt nach Werkzeug und App (Grundgesetz „Größe zuerst“, Ziel Werkzeug 30 Min.)
  - Zahl der Rückfragen an Simon und der Rats-Entscheidungen statt Simon
  - Fix-Runden
  - **Verdeckte Abnahme beim ersten blinden Lauf grün?** (ja/nein; Quote über alle Aufträge)
  - Agentenläufe und Agenten-Laufzeit im Auftragszeitraum (aus `kennzahlen.jsonl` über die Zeitstempel zuordnen)
- Automatisch statt von Hand, wo es geht: `scripts/verdeckt_blind.py` schreibt `blind-gruen`/`blind-rot` selbst (es kennt das Ergebnis schon, siehe Ausgaben „GRÜN“/„ROT“). Der Rest kommt als Aufruf in den Ablauf (siehe unten). Robust: ohne laufenden Auftrag still nichts schreiben, nie den Ablauf stören.
- Einbinden:
  - `skills/auftrag/SKILL.md`: Start, Rückfrage, Rat, Fix-Runde und Ende je ein kurzer Aufruf; der Bericht kommt als eine Zeile in den Abschlussbericht („Dauer 2 h 10, geschätzt 1 h 45 (+24 %), 1 Rückfrage, Abnahme beim ersten Mal grün“)
  - `wissen/grundgesetz.md`: dort, wo `kennzahlen.jsonl` erwähnt wird (Abschnitt Protokoll, ca. Zeile 170), einen Satz ergänzen
  - Simon-Befehl: entweder neuer Skill `/dev-team:kennzahlen` oder ein Abschnitt in einem bestehenden Skill; „Kennzahlen“ oder „wie gut läuft das Team“ zeigt den Bericht
- Optional: `gehirn.py projekt` übernimmt die Kurzzeile, damit der Verlauf über Projekte hinweg erhalten bleibt.

**Tests** (`tests/`, Stil wie `test_durchlauf.py`): Start, Ereignisse, Ende, Bericht mit zwei Aufträgen; fehlende Datei; Ende ohne Start; Schätzung als Uhrzeit über Mitternacht; `verdeckt_blind.py` schreibt das Ereignis nur bei laufendem Auftrag.

**Fertig, wenn:** Ein Probeauftrag in einem Testordner liefert einen richtigen Bericht. Der Abschlussbericht im Skill `auftrag` enthält die Kennzahl-Zeile. Tests sind grün.

---

## 2. Pull Request als Abnahmeprotokoll (dev-team)

**Warum:** Heute steht nur „Beschreibung = Abschlussbericht“ (`skills/auftrag/SKILL.md`, Phase 9, Punkt 11), ohne feste Form. Im Video enthält der PR: was umgesetzt wurde, **jedes Akzeptanzkriterium mit Ergebnis**, die Annahmen der Factory, die Ergebnisse der automatischen Prüfung, Bildschirmfotos und ganz unten „wo du genauer hinschauen solltest“. Simon liest keinen Code. Der PR ist die Stelle, an der er abnimmt.

**Bauen:**
- Neue Vorlage `plugins/dev-team/vorlagen/pr-abnahme.md` mit diesen Abschnitten:
  1. **In einem Satz:** was jetzt anders ist
  2. **Vorschau:** Link (`wissen/vorschau.md`) bzw. wie man es startet
  3. **Abnahme je Anforderung:** Tabelle `A-Nr. | Anforderung (Simons Worte, aus docs/lastenheft.md) | Ergebnis ✅/⚠️/❌ | Beleg` (Testname, verdeckter Test grün, Bildschirmfoto, Prüfbericht). Jede Muss-Anforderung des Auftrags muss vorkommen.
  4. **Annahmen:** was ohne Simon entschieden wurde, inklusive „Vom Rat entschieden – bitte prüfen“ aus `docs/ENTSCHEIDUNGEN.md`
  5. **Automatische Prüfung:** Schranke (Zeile aus `docs/TESTNACHWEIS.md`), verdeckte Tests, Sicherheit, Abhängigkeiten, verwendete Freigaben
  6. **Bildschirmfotos** (bei Oberfläche)
  7. **Kennzahlen:** die Zeile aus Punkt 1
  8. **Hier genauer hinschauen:** höchstens 3 Stellen mit Grund (unsicher, knapp entschieden, schwer zu testen)
- Kleines Prüfskript `scripts/pr_abnahme_pruefen.py` (ohne KI): liest den PR-Text (Datei oder Standardeingabe) und `docs/lastenheft.md` und meldet rot, wenn eine Muss-Anforderung (A-Nummer) in der Tabelle fehlt oder ohne Beleg ist. Vor dem Merge im Skill `auftrag` aufrufen. So gelingt kein Merge, ohne dass jede Anforderung belegt ist.
- `skills/auftrag/SKILL.md` Phase 9, Punkt 11: „Beschreibung = Abschlussbericht“ ersetzen durch „Beschreibung nach `vorlagen/pr-abnahme.md`, geprüft mit `pr_abnahme_pruefen.py`“. Den Abschlussbericht im Chat kurz halten und auf den PR verweisen.
- Für kleine Werkzeuge (Grundgesetz „Größe zuerst“) gilt die Kurzform: nur die Abschnitte 1, 2, 5 und 8. Kein Lastenheft, also keine Tabellenprüfung.
- Prüfen, ob `skills/uebergabe/SKILL.md` (Kunden-Übergabe) dieselbe Tabelle wiederverwenden kann, statt sie doppelt zu beschreiben.

**Tests:** Prüfskript mit vollständiger Tabelle (grün), fehlender A-Nummer (rot, Nummer genannt), Anforderung ohne Beleg (rot), Soll/Idee fehlen (grün), Lastenheft fehlt (Hinweis, nicht rot).

**Fertig, wenn:** Vorlage, Prüfskript, Einbindung in `auftrag` und Tests sind grün; der CHANGELOG nennt die Herkunft (Factory-Video).

---

## 3. Lern-Playbook aus einem YouTube-Kanal (recherche)

**Warum:** Beispiel aus einem der Videos: Eine Entwicklerin hat 83 Folgen (rund 40 Stunden) eines Tech-Podcasts von Claude auswerten lassen. Heraus kam, was laut den Gästen *wiederholt* funktioniert hat, als Playbook in 30 Minuten lesbar. Das Prinzip „wenn viele Gäste dasselbe sagen, ist was dran“ passt zum Recherche-Plugin. Der Skill `recherche:youtube` kann heute einen Kanal überblicken (`scripts/yt.py kanal …`), liest aber höchstens drei Transkripte, die Simon kopiert. Für ein Playbook reicht das nicht.

**Bauen (im Plugin `plugins/recherche`):**
- Neuer Modus im Skill `youtube` (oder eigener Skill `playbook`), Auslöser etwa „mach mir ein Playbook aus dem Kanal …“ oder „was sagen die Gäste von … immer wieder zu …“:
  1. Thema und Kanal festlegen, mit `yt.py kanal --filter …` die passenden Folgen auswählen (Auswahl begründen, Zahl nennen)
  2. Material je Folge: Beschreibung, Kapitel, angepinnte Kommentare, Begleit-Blog bzw. Shownotes (heute schon möglich). Transkripte nur über erlaubte Wege: Kapitel und Beschreibung, verlinkte Abschriften auf der Website des Kanals, oder von Simon kopiert. Kein Herunterladen von Untertiteln an der offiziellen API vorbei, ohne vorher zu klären, ob das erlaubt ist (`captions.download` braucht laut YouTube-Doku die Rechte des Kanalinhabers). Das ehrlich im Ergebnis nennen.
  3. Aussagen je Folge als kurze Zitate mit Fundstelle (Folge, Zeitmarke) in einer Arbeitsdatei sammeln
  4. Verdichten: Muster nach **Häufigkeit** (in wie vielen Folgen, von wie vielen verschiedenen Gästen), Gegenstimmen ausdrücklich behalten, Einzelmeinungen als solche kennzeichnen
  5. Ergebnis: Playbook in einfacher Sprache, oben die 5–10 stärksten Regeln (je mit „in X von Y Folgen“ und zwei Belegstellen), darunter Gegenstimmen, Lücken und „So habe ich gesucht“ (wie im Skill `profi`)
- Belastbarkeit wie im Skill `profi`: Gesponserte Folgen und Eigenwerbung des Gastes kennzeichnen. Die Videos selbst zeigen, wie viel Hype es gibt (ein virales Claude-Video war komplett KI-erzeugt).
- API-Kontingent beachten: `kanal` kostet etwa 1 Einheit je 50 Videos, `suche` 100 Einheiten. Im Modus keine `suche` ohne Not.
- Optional ein kleines Hilfsskript (z. B. `scripts/playbook.py`), das die Arbeitsdatei mit Zitaten zählt und nach Häufigkeit und Gast sortiert, damit die Zählung nicht geschätzt wird.

**Tests:** Hilfsskript zählt Aussagen je Folge und Gast richtig, behandelt doppelte Gäste und leere Folgen; vorhandene `test_yt.py` bleiben grün.

**Fertig, wenn:** Ein Probelauf an einem kleinen öffentlichen Kanal (5–10 Folgen) liefert ein Playbook mit Häufigkeiten und Belegstellen. Version, CHANGELOG und Tests sind grün.

---

## Reihenfolge und Abschluss
1 → 2 (die Kennzahl-Zeile aus 1 wird in 2 gebraucht) → 3 (unabhängig, kann parallel in eigenem Zweig).
Je Plugin ein Zweig und ein Pull Request, nach grünen Tests zusammenführen. Danach einen kurzen Bericht an Simon: was neu ist, wie er es aufruft, was offen bleibt. Danach diese Datei auf „erledigt“ setzen oder löschen.
