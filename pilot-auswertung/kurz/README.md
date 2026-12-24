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
