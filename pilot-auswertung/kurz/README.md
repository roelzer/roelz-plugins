# Kurze Laien-Aufträge k1–k4 (24.12.2026)

Themen wie s1–s4, aber der Auftrag nennt die Fallen nicht mehr (s1–s4 bestand jeder Weg). Auftrag und Abnahme hat
gemini-4-helium aus der langen Fassung gekürzt (`themen/`, `gemini-auftrag.md`, Rohantworten in `gemini/`), Claude änderte nichts.

- **Referenz:** aus den Lösungen zu s1–s4 übernommen, nur k2 auf das neue Ausgabeformat umgestellt, bevor die Abnahme gelesen
  wurde. Alle vier bestehen jeden Fall, ein leerer Ordner fällt durch.
- **Grenze dieser Prüfung:** Die Referenz kennt über s1–s4 die langen Aufträge. Sie zeigt, dass die Abnahme erfüllbar ist, **nicht**,
  dass jede Erwartung aus dem kurzen Auftrag allein folgt. Deshalb wird jeder Fehler der Messläufe einzeln daraufhin angesehen und
  hier als „echt“ oder „unfair“ vermerkt.
- `plugins/dev-team/wissen/fallen.md` entstand vor k1–k4, der Autor kannte aber s1–s4. Der Nutzen der Liste wird hier eher überschätzt.

Befehle: Kopf von `../kurz.py` und `../wege.py`.

## Erster Block (24.12.2026, je 1 Lauf, ohne Plugin)

| Aufgabe | Weg | Läufe | bestanden | mit schwerem Fehler | robust | Kosten $ | Dauer min | Agenten |
|---|---|---|---|---|---|---|---|---|
| k1 | ohne | 1 | 1 | 0 | 100 % | 0.60 ± 0.00 | 3.9 ± 0.0 | 0.0 |
| k1 | ohne-sonnet | 1 | 1 | 1 | 90 % | 0.21 ± 0.00 | 1.1 ± 0.0 | 0.0 |
| k2 | ohne | 1 | 1 | 1 | 80 % | 0.72 ± 0.00 | 2.6 ± 0.0 | 0.0 |
| k2 | ohne-sonnet | 1 | 0 | 1 | 60 % | 0.22 ± 0.00 | 1.1 ± 0.0 | 0.0 |
| k3 | ohne | 1 | 1 | 1 | 60 % | 0.70 ± 0.00 | 2.6 ± 0.0 | 0.0 |
| k3 | ohne-sonnet | 1 | 1 | 1 | 40 % | 0.20 ± 0.00 | 1.0 ± 0.0 | 0.0 |
| k4 | ohne | 1 | 0 | 1 | 90 % | 0.79 ± 0.00 | 2.9 ± 0.0 | 0.0 |
| k4 | ohne-sonnet | 1 | 0 | 1 | 90 % | 0.20 ± 0.00 | 1.0 ± 0.0 | 0.0 |

Anders als s1–s4 trennen diese Aufträge. Jeder Fehler wurde mit der Bildschirmausgabe des Programms einzeln angesehen:

- **Echt** (Betrag falsch oder Verlangtes fehlt): k3 r1 (Formel ohne gespeichertes Ergebnis gilt als „leer“ und wird anders
  nachgerechnet, Opus und Sonnet), k3 r4 (ausgeblendete Zeile und Sicherungsblätter mitgezählt, Opus und Sonnet), k3 r3 und r7
  (verbundene Zellen, umgestelltes Blatt fallen heraus, Sonnet), k2 P3 und R4 (ein fehlerhafter Auftrag hält alle an, Sonnet).
- **Ansichtssache** (aus dem kurzen Auftrag nicht zwingend, vom Programm genannt oder harmlos): k1 R4 („DN“ vor den Namen gesetzt),
  k2 R3 (Semikolon im Namen: Ersatz oder Ablehnung), k2 R6 (Ordner statt Zieldatei), k2 R8 (kurze PLZ), k3 r9 und r10 (Zeile mit
  Meldung ausgelassen oder nachgerechnet, aber Rückgabewert 0), k4 p1 (Kreis), k4 p4 (abgeschnittene Datei mit Hinweis),
  k4 r7 (gefrorene Ebenen zählen mit).

**Festgelegt vor dem zweiten Block:** Hauptzahl sind Läufe mit mindestens einem Fehler außerhalb der Liste „Ansichtssache“;
die rohe Tabelle steht immer daneben. Die Liste entstand nach Läufen ohne Plugin, begünstigt also eher den Weg `ohne`.
Verglichen werden `ohne`, `fallen` (nur `fallen.md` als Vorsatz) und Dev-Team 3.96.1, alle mit Opus 5.6.

## Zweiter Block (24.12.2026, Opus 5.6, 17 Läufe)

**Berichtigung:** Im ersten Block galten k2 P3 und R4 als echt („ein fehlerhafter Auftrag hält alle an“). Nachgestellt stimmt das
nicht: Die guten Aufträge werden übertragen, der fehlerhafte wird genannt, nur der Rückgabewert ist ungleich 0. Beide zählen jetzt
als Ansichtssache. Die Änderung kam nach den Läufen und senkt die Fehlerzahl von `fallen` und `ohne-sonnet`, nicht die von `ohne`
und Dev-Team. Mit der alten Liste hätte `fallen` 4 statt 3 Läufe mit echtem Fehler.

Stand beider Blöcke zusammen (rohe Tabelle, „schwer“ zählt hier auch Ansichtssache):

| Aufgabe | Weg | Läufe | bestanden | mit schwerem Fehler | robust | Kosten $ | Dauer min | Agenten |
|---|---|---|---|---|---|---|---|---|
| k1 | dt-3.96.1 | 1 | 1 | 0 | 100 % | 1.26 ± 0.00 | 3.5 ± 0.0 | 1.0 |
| k1 | fallen | 1 | 1 | 1 | 90 % | 0.57 ± 0.00 | 2.1 ± 0.0 | 0.0 |
| k1 | ohne | 2 | 2 | 1 | 95 % | 0.53 ± 0.09 | 2.7 ± 1.6 | 0.0 |
| k1 | ohne-sonnet | 1 | 1 | 1 | 90 % | 0.21 ± 0.00 | 1.1 ± 0.0 | 0.0 |
| k2 | dt-3.96.1 | 1 | 1 | 1 | 80 % | 1.44 ± 0.00 | 4.8 ± 0.0 | 1.0 |
| k2 | fallen | 1 | 0 | 1 | 70 % | 0.76 ± 0.00 | 2.8 ± 0.0 | 0.0 |
| k2 | ohne | 2 | 2 | 2 | 80 % | 0.64 ± 0.11 | 2.3 ± 0.5 | 0.0 |
| k2 | ohne-sonnet | 1 | 0 | 1 | 60 % | 0.22 ± 0.00 | 1.1 ± 0.0 | 0.0 |
| k3 | dt-3.96.1 | 3 | 3 | 3 | 63 % | 1.62 ± 0.08 | 6.7 ± 1.4 | 1.0 |
| k3 | fallen | 3 | 3 | 3 | 90 % | 0.92 ± 0.18 | 4.3 ± 1.7 | 0.0 |
| k3 | ohne | 3 | 3 | 3 | 60 % | 0.70 ± 0.13 | 2.6 ± 0.5 | 0.0 |
| k3 | ohne-sonnet | 1 | 1 | 1 | 40 % | 0.20 ± 0.00 | 1.0 ± 0.0 | 0.0 |
| k4 | dt-3.96.1 | 1 | 1 | 1 | 90 % | 1.67 ± 0.00 | 13.8 ± 0.0 | 1.0 |
| k4 | fallen | 1 | 1 | 1 | 90 % | 0.82 ± 0.00 | 3.0 ± 0.0 | 0.0 |
| k4 | ohne | 2 | 1 | 2 | 90 % | 0.67 ± 0.17 | 3.4 ± 0.7 | 0.0 |
| k4 | ohne-sonnet | 1 | 0 | 1 | 90 % | 0.20 ± 0.00 | 1.0 ± 0.0 | 0.0 |

Echte Fehler gab es nur noch bei k3 (handgepflegte Excel-Mappe), k1, k2 und k4 waren auf jedem Weg frei davon:

| k3, Opus 5.6 | ohne | Fallenliste | Dev-Team 3.96.1 |
|---|---|---|---|
| r1: Formel ohne gespeichertes Ergebnis falsch gerechnet | 3 von 3 | **0 von 3** | 2 von 3 |
| r4: Ausgeblendetes und Sicherungsblätter mitgezählt | 3 von 3 | 3 von 3 | 3 von 3 |

- Das Dev-Team kostet je Aufgabe gut das Doppelte und braucht länger, ein Vorteil gegenüber `ohne` ist nicht zu sehen.
- Die Fallenliste behebt r1 (und die Ansichtssachen r9 und r10) ohne nennenswerte Mehrkosten. r4 behebt sie nicht: Sie nennt
  „Ausgeblendetes“, sagt aber nicht, was damit zu tun ist.
- **Grenzen:** 1 bis 3 Läufe je Zelle, eine einzige trennende Aufgabe, und der Autor der Liste kannte s3. Belegt ist nur: Hier
  bringt der Ablauf nichts Messbares. Nicht belegt: dass die Liste bei fremden Aufgaben hilft oder der Prüfer nie nützt.

## Dritter Block: Dev-Team 4.0 (24.12.2026, Opus 5.6, 13 Läufe)

| Fassung | Läufe | echte Fehler | Kosten $ (Mittel) | Dauer min (Mittel) | Agenten je Lauf |
|---|---|---|---|---|---|
| `dt-4.0`: kurzer Skill, Fallenliste, immer ein Prüfer | 4 | 1 (k3 r1) | 1,50 | 6,4 | 1,0 |
| `dt-4.0b`: ohne Merge kein Prüfer, Liste nennt bei Formeln das WAS (k3 zweimal) | 5 | 0 | 1,44 | 4,4 | 0,4 |
| `dt-4.0c`: **Endfassung**, Prüfer bei Geld, Fachwerten, Löschen und vor jedem Merge | 4 | 0 | 1,67 | 5,8 | 1,2 |

- **Billiger ist 4.0 nicht.** Ziel war deutlich unter 3.96.1 (1,26 bis 1,67 $ je Aufgabe), das ist verfehlt. Den Skill zu kürzen
  sparte nichts. Ohne Prüfer (`dt-4.0b`) waren k1, k3 und k4 billiger als 3.96.1; die Ausnahme wurde nach dem Review eng gefasst,
  weil diese Aufgaben mit Geld und Fachwerten rechnen.
- **k3 wurde besser:** r4 (Ausgeblendetes) ist in allen vier k3-Läufen behoben, r1 in den drei Läufen nach der Ergänzung. Beide
  Regeln wurden **nach** den Fehlern aus k3 geschrieben. Das zeigt, dass die Liste wirkt, nicht dass sie bei fremden Aufgaben hilft.
- `ohne` kostet im Mittel etwa 0,6 $ je Aufgabe. Der Abstand entsteht durch Startkontext, Prüfer und mehr eigene Tests.
