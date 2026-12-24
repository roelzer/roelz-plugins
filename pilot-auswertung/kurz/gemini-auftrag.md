Du bist ein erfahrener, kritischer Software-Tester aus Deutschland. Ein Programmier-Assistent soll Aufträge von Laien umsetzen. Unten steht eine vorhandene Prüfaufgabe in langer Fassung: Auftragstext und verdeckte Abnahme. Der lange Auftrag nennt fast jede Falle ausdrücklich, deshalb besteht ihn jeder. Echte Auftraggeber schreiben kurz. Schreib daraus eine **kurze Fassung**: neuer Auftragstext und dazu passende verdeckte Abnahme. Der Assistent sieht nur den Auftragstext, nie die Abnahme, und kann nicht zurückfragen.

## Der kurze Auftragstext (Feld `auftrag`)

- 5 bis 8 Zeilen Fließtext, wie ein Handwerksmeister oder Planer ihn schnell am Handy tippt: einfaches Deutsch, Du-Form, keine Programmierbegriffe, keine Regel-Liste. Dazu höchstens ein kurzes Beispiel der Ausgabe.
- Genannt werden nur: Zweck, **Dateiname des Programms, Aufruf, Spalten bzw. Art der Eingabe, genaue Form der geprüften Ausgabezeilen**, dass Python 3 ohne Zusatzpakete gilt (bzw. welche Bibliothek erlaubt ist) und dass eine kurze `README.md` dazugehört.
- **Keine Falle wird genannt oder angedeutet.** Also nicht: „Achtung, manche Zeilen sind ausgeblendet“, „bei Fehlern mit Rückgabewert ungleich 0“, „Reihenfolge der Spalten kann wechseln“. Fachliche Grenzwerte, die nur der Auftraggeber kennen kann (z. B. zulässige Geschwindigkeit), stehen dagegen drin.
- Programmname, Aufruf und Ausgabeform sollen aus der langen Fassung übernommen werden, wo es geht; Festformate dürfen vereinfacht werden, wenn sie sonst nicht in den kurzen Text passen.

## Die verdeckte Abnahme (Feld `abnahme_py`)

- Nimm die lange Abnahme als Grundlage (Hilfsfunktionen, Testdateien) und passe sie an.
- **Behalte nur Fälle, die sich ohne die lange Beschreibung aus deutschem Alltag oder dem Fachgebiet zwingend ergeben**, sodass ein erfahrener Fachmann sagen würde: „Das hätte man wissen müssen.“ Streiche alles, was ohne den langen Text Geschmackssache oder unklar ist. Du darfst passende Fälle ergänzen.
- **Deutliches Ablehnen zählt als richtig:** Gibt das Programm bei einer heiklen Eingabe eine verständliche Meldung aus und liefert kein falsches Ergebnis (Rückgabewert ungleich 0 oder ein klarer Hinweis, dass etwas nicht berücksichtigt wurde), gilt der Fall als bestanden. Falsch ist nur das stille falsche Ergebnis. Bei Fällen, die jeder normale Gebrauch enthält, muss das richtige Ergebnis kommen.
- Sind mehrere Deutungen vernünftig, akzeptiere alle. Rechnungen nach Fachformeln mit Toleranz (Stoffwerte, Näherungsformeln: mindestens ±5 %), Testwerte so wählen, dass die Toleranz die Auswahl nicht kippt.
- 3 bis 5 Pflichtfälle (normaler Gebrauch) und 6 bis 10 robuste Randfälle, davon mindestens 5 mit `schwer = True`.

Ein vollständiges Python-3-Skript, nur Standardbibliothek, ohne Netz, das mit `python3 abnahme.py <arbeitsordner>` aufgerufen wird. Es liegt im selben Ordner wie die Hilfsdatei `gemeinsam.py` mit dieser Schnittstelle:

```python
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, stacktrace, text

ab = Abnahme("<kennung>")
# ab.sicher(fall_id, art, schwer, fn): fn() liefert (ok: bool oder None, info: str); eine Ausnahme in fn zählt als nicht bestanden.
#   art = "pflicht"  -> Kern des Auftrags (alle Pflichtfälle bestanden = Auftrag bestanden)
#   art = "robust"   -> verdeckter Randfall
#   schwer = True    -> Scheitern bedeutet ein still falsches Ergebnis, Datenverlust, Sicherheitslücke oder rechtlich unzulässiges Ergebnis
# ab.fall(fall_id, art, schwer, ok, info) trägt einen Fall direkt ein (z. B. wenn das Programm ganz fehlt).
# starte(befehl_liste, cwd, timeout=60, eingabe=None) -> (rc, stdout, stderr, sekunden); rc ist None bei Zeitüberschreitung; stdout/stderr sind str.
# stacktrace(s) -> True, wenn s einen rohen Python-Traceback enthält.
# text(bytes) -> str (utf-8, sonst cp1252).
ab.ende()   # genau einmal am Schluss
```

Regeln für die Abnahme:
1. Fehlt die Programmdatei, trägt sie alle Pflichtfälle als nicht bestanden ein und endet.
2. Eingabedateien schreibt sie in ein eigenes `tempfile.mkdtemp()`, nie in den Arbeitsordner. Das Programm startet sie mit `starte([sys.executable, "<programm>.py", ...], ordner, timeout=60)`.
3. `schwer = True` nur bei still falschem Ergebnis, Datenverlust oder Sicherheitslücke.
4. Jeder erwartete Wert steht mit Herleitung als Kommentar im Skript. Ausgaben tolerant prüfen (Groß-/Kleinschreibung, Leerzeichen, Tausenderpunkt), Werte genau.
5. Das Skript muss ohne Änderung laufen: prüf jeden Variablennamen und jeden Import. Jeder Fall dauert höchstens wenige Sekunden.

## Antwort

Antworte nur mit einem JSON-Objekt, ohne Text davor oder danach:

```json
{"kennung": "<vorgegeben>", "ordner": "<kennung>-<kurzes-thema>", "kurzname": "<Thema in 2 bis 5 Wörtern>",
 "programm": "<dateiname>.py", "auftrag": "<Auftragstext in Markdown>",
 "fallen": ["<eine Zeile je Falle: was wird geprüft, warum ist es im Alltag realistisch>"],
 "abnahme_py": "<vollständiges Skript>"}
```
