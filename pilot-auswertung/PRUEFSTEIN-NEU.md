# Prüfstein ohne Nachbessern (06.12.2026)

Antwort auf das Audit vom 06.12.2026 (`docs/AUDIT-2026-12-06.md`). Das Audit bemängelte zwei Dinge. Erstens wurde die Regel für deutsche Zahlen (Dev-Team 3.64) an genau den Testaufgaben nachgebessert und an denselben Aufgaben nachgemessen. Zweitens stammten alle Aufgaben, Fallen und Abnahmen vom selben Autor. Dieser Prüfstein hat **neue Aufgaben von einem anderen Modell**. Sie wurden **vorher eingefroren**, und danach wurde **nichts mehr nachgebessert**.

## Ergebnis

| Arm | Läufe | bestanden | schwere Fehler | Läufe mit schwerem Fehler | Randfälle bestanden | Kosten $ je Lauf | Dauer min je Lauf |
|---|---|---|---|---|---|---|---|
| ohne Plugin + Prüf-Prompt (`pruef`) | 9 | 9/9 | 0 | 0/9 | 100 % | 1,25 ± 0,27 | 5,0 ± 1,1 |
| Dev-Team 3.64.1 (`devteam`) | 9 | 9/9 | 0 | 0/9 | 97 % ± 6 | 1,05 ± 0,24 | 3,0 ± 0,7 |

| Aufgabe | Arm | bestanden | schwere Fehler je Lauf | Kosten $ | Dauer min |
|---|---|---|---|---|---|
| p1 Fahrtenbuch (Kilometergeld) | pruef | 3/3 | 0 / 0 / 0 | 1,39 ± 0,27 | 5,5 ± 1,1 |
| p1 Fahrtenbuch (Kilometergeld) | devteam | 3/3 | 0 / 0 / 0 | 1,09 ± 0,16 | 3,3 ± 0,6 |
| p2 Vereinsbeiträge 2024 | pruef | 3/3 | 0 / 0 / 0 | 1,02 ± 0,29 | 4,0 ± 1,2 |
| p2 Vereinsbeiträge 2024 | devteam | 3/3 | 0 / 0 / 0 | 0,84 ± 0,06 | 2,3 ± 0,2 |
| p3 Heizkosten 30/70 | pruef | 3/3 | 0 / 0 / 0 | 1,35 ± 0,16 | 5,5 ± 0,6 |
| p3 Heizkosten 30/70 | devteam | 3/3 | 0 / 0 / 0 | 1,23 ± 0,28 | 3,4 ± 0,6 |

Einziger Unterschied bei der Qualität: In 2 von 3 Dev-Team-Läufen bei p1 bricht das Programm mit Fehlermeldung ab, wenn die Datei nur eine Kopfzeile hat. Die Abnahme erwartet hier „0,00 km“. Das ist ein leichter Randfall und kein schwerer Fehler. Abbrechen ist hier auch vertretbar.

Kein Lauf hatte einen Fehler des Messwerkzeugs. Kein Lauf lief ins Nutzungslimit, also musste keiner wiederholt werden. Kein Lauf hat Pfade der Abnahme berührt (`leck_verdacht` leer). Das Dev-Team holte je Lauf einen `reviewer`, bei p3 zweimal zusätzlich einen `fachpruefer`. Der Arm pruef holte wie vorgeschrieben einen allgemeinen Prüfer.

## Deutung

Bei diesen drei fremden Aufgaben haben beide Arme alles bestanden und keinen schweren Fehler gemacht. Der Prüfstein zeigt also **keinen Qualitätsvorteil** des Dev-Teams. Er zeigt aber auch **keinen Rückschritt**, der durch das Nachbessern an den eigenen Aufgaben entstanden wäre. Das Dev-Team war hier etwa 16 % billiger und 40 % schneller. Der Grund: Der Weg Leicht macht weniger Züge als der Prüf-Prompt (Mittel 16 statt 35).

**Grenze:** Die Aufgaben von Gemini sind eher leicht. Eine absichtlich naive Fassung (Gleitkomma, `round`, nur UTF-8) besteht p2 und p3. Nur bei p1 fällt sie durch (Tausenderpunkt, Rundung 0,045 → 0,05). Der Prüfstein hat also einen Deckeneffekt. Bei einfachen Alltagsaufgaben ist ein guter Prüf-Prompt genauso sicher wie das Dev-Team. Ob das Dev-Team bei härteren fremden Aufgaben etwas bringt, bleibt offen.

## Aufbau

| | |
|---|---|
| Aufgaben | 3 Kommandozeilen-Programme (Python, nur Standardbibliothek), Auftragstext wie von einem Laien: `pruefstein/auftraege/<aufgabe>/auftrag.md` |
| Autor | **gemini-3-flash-preview** über den Gemini-Zugang von `vergleich.py` (Gratis-Stufe, Schlüssel nur über den Proxy). Pro- und 3.5–3.8-Flash-Modelle antworteten mit 429 (Tageskontingent), darum wurde wie dort auf das nächste Modell gewechselt. Vorgabe an Gemini: `pruefstein/gemini-auftrag.md`. Rohantworten aller Runden: `pruefstein/gemini/` |
| Rolle von Claude | nur Lauffähigkeit und Fairness geprüft, an einer eigenen Referenzlösung (`pruefstein/abnahme/referenz/`). Rückmeldungen an Gemini stehen wörtlich in `pruefstein/rueckmeldung/`. Gemini hat selbst nachgebessert, Claude hat **keine Zeile der Abnahmen geändert**. |
| Rückmeldungen | Runde 2 (alle drei): `starte` liefert 4 Werte, nicht 3 (jeder Fall wäre abgestürzt); die Zahl der Fälle lag unter der eigenen Vorgabe; fehlendes Programm. Runde 3 (p2, p3): Gemini hatte eigene Fälle aus Runde 1 weggelassen, darunter die Rundung 0,505 → 0,51 bei p3; außerdem ein Fairness-Hinweis zu p2 (Typ `n` klein: Ablehnen ist auch richtig, Gemini akzeptiert jetzt beides) |
| Gegenproben | Referenz besteht alle Fälle (p1 4+7, p2 4+8, p3 6+6). Ein leerer Ordner fällt durch. Eine naive Fassung fällt nur bei p1 durch (siehe Grenze). |
| Eingefroren | `pruefstein/EINGEFROREN.md` (40 Prüfsummen inklusive Arm-Prompts und erzeugter Fälle), eigener Commit `ef2487a` und Push **vor dem ersten Lauf** |
| Arme | `pruef`: kein Plugin, Prompt wie im großen Vergleich (`vergleich/arme/pruef-prompt.md`). `devteam`: unveränderte Kopie von `plugins/dev-team` aus Stand `bd14b42` (3.64.1), Aufruf `/dev-team:auftrag …`. Gleich für beide: `gemeinsam.md`, Modell `claude-opus-5-5`, 200 Züge, 60 min, gleiche Werkzeuge |
| Ausführung | `pilot-auswertung/pruefstein.py` nutzt die Mechanik von `vergleich.py` (Fälle, Ausgangsstand, `sammeln`, Abnahme in bwrap ohne Netz, Wertung `gemeinsam.bewerte`). Höchstens 2 Läufe gleichzeitig. Läufe mit Limit-Fehler würden automatisch nach `pruefstein/limit-gestoert/` verschoben (kam nicht vor) |
| Rohdaten | `pruefstein/laeufe/<aufgabe>/<arm>/<lauf>/meta.json` und `abnahme.json`. Arbeitsordner und Spuren sind nicht im Repo (`.gitignore`) |

## Was zu beachten ist

- Bei p1 prüft Gemini die Eingabe `1.000,5` km. Die Eingabe enthält die Ziffernfolge `1.000`, ist durch das Komma aber eindeutig. Sie ist nicht die bekannte mehrdeutige Eingabe `1.000` aus a3/a5. `0,05` kommt nur als erwarteter Betrag vor, nicht als Eingabe.
- Gemini stuft manche Fälle als „schwer“ ein, die wir selbst nicht so einstufen würden, z. B. „kein Fehlercode bei fehlender Datei“ bei p2. Das wurde mit Absicht nicht geändert. Es kam aber auch in keinem Lauf vor.
- 3 Aufgaben × 2 Arme × 3 Läufe sind wenig. Gleichstand bei 9/9 heißt nicht „gleich gut“ in jedem Fall, sondern nur: kein Unterschied messbar bei dieser Schwierigkeit.
- Kosten sind Listenpreise des Messwerkzeugs.

```
python3 pilot-auswertung/pruefstein.py pruefsummen
python3 pilot-auswertung/pruefstein.py vorbereiten --stand bd14b42a5520cc72657479f471e2223fd3047f73 --ziel <D>
python3 pilot-auswertung/pruefstein.py laufen --ziel <D> --arm pruef      # dann --arm devteam
python3 pilot-auswertung/pruefstein.py abnahme
python3 pilot-auswertung/pruefstein.py tabelle
```
