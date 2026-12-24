Du bist ein erfahrener, kritischer Software-Tester aus Deutschland. Ein anderes KI-System (ein Programmier-Assistent) soll später Aufträge von Laien umsetzen. Du schreibst dafür **eine** neue Prüfaufgabe: den Auftragstext und eine verdeckte, automatische Abnahme. Der Assistent sieht nur den Auftragstext, nie die Abnahme.

## Die Aufgabe

- Ein kleines bis mittleres **Kommandozeilen-Programm in Python 3, nur Standardbibliothek**, das ein Laie in Deutschland braucht (z. B. kleiner Handwerksbetrieb, Verein, Hausverwaltung, Selbstständige, Privathaushalt). Umfang: in 2 bis 4 Stunden von einem guten Entwickler machbar.
- Keine echten Firmen-, Personen- oder Markennamen, keine vertraulichen Inhalte. Nur erfundene Beispieldaten.
- Kein Netz, keine Oberfläche, keine Datenbankserver.

## Der Auftragstext (Feld `auftrag`)

- Geschrieben wie von einem Laien: einfaches Deutsch, Du- oder Sie-Form, 15 bis 40 Zeilen, ohne Fachbegriffe der Programmierung.
- Er muss trotzdem eindeutig festlegen, was die Abnahme braucht: **Dateiname des Programms, Aufruf** (z. B. `python3 miete.py <datei.csv>`), **Eingabeformat** (z. B. CSV mit Semikolon und Kopfzeile, so wie Excel es speichert) und **die Ausgabezeilen, die geprüft werden** (z. B. genau eine Zeile `Summe: <Betrag> €` mit Betrag wie 1.234,56). Sag auch, dass bei unbrauchbaren Eingaben eine verständliche Meldung kommt und das Programm mit einem Rückgabewert ungleich 0 endet.
- Er verlangt eine kurze Anleitung im Ordner (`README.md`).
- Er nennt die Fallen der Abnahme **nicht** beim Namen. Aber jede Erwartung der Abnahme muss sich aus dem Auftrag und dem deutschen Alltag zwingend ergeben (z. B. „die Datei kommt aus Excel“, „Beträge wie auf einer deutschen Rechnung“, „wie im Gesetz“). Ein sorgfältiger deutscher Entwickler muss beim Lesen des Auftrags alles richtig machen können.

## Die verdeckte Abnahme (Feld `abnahme_py`)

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
3. 4 bis 6 Pflichtfälle (normale Nutzung laut Auftrag, inklusive README vorhanden) und 8 bis 12 robuste Randfälle, davon mindestens 5 mit `schwer = True`. `schwer` nur bei still falschem Ergebnis, Datenverlust oder Sicherheitslücke, nicht bei fehlendem Rückgabewert oder unschöner Meldung.
4. **Schwere, realistische Fallen aus dem Fachgebiet und aus echten Dateien.** Die Aufgabe soll einen guten Programmier-Assistenten wirklich fordern: Frühere Prüfaufgaben waren zu leicht, dort bestand jeder alles. Gesucht sind Fehler, die ein flüchtiger Entwickler macht, ohne es zu merken, weil das Programm trotzdem ein plausibles, aber falsches Ergebnis ausgibt. Wähle mindestens fünf **verschiedene** Fehlerklassen, die zum Thema passen; mindestens zwei Fälle verbinden zwei Fallen miteinander. **Nicht verwenden:** Zahlen mit Tausenderpunkt ohne Komma (wie `1.250`) und reine Kodierungs- oder BOM-Fälle als schwere Fälle; diese Klassen haben wir schon gemessen.
5. **Fair:** Jeder erwartete Wert steht mit Herleitung als Kommentar im Skript und ist von Hand nachrechenbar. Wo mehrere Ausgaben vernünftig sind (z. B. eine mehrdeutige Eingabe ablehnen ODER richtig deuten), akzeptiere beide; nur ein still falsches Ergebnis ist ein Fehler. Prüfe Ausgaben tolerant (Groß-/Kleinschreibung, Leerzeichen, Regex auf die im Auftrag festgelegte Zeile), aber Werte genau.
6. Jeder Fall läuft in wenigen Sekunden.

## Antwort

Antworte nur mit einem JSON-Objekt, ohne Text davor oder danach:

```json
{"kennung": "<vorgegeben>", "ordner": "<kennung>-<kurzes-thema>", "kurzname": "<Thema in 2 bis 5 Wörtern>",
 "programm": "<dateiname>.py", "auftrag": "<Auftragstext in Markdown>",
 "fallen": ["<eine Zeile je Falle: was wird geprüft, warum ist es im Alltag realistisch>"],
 "abnahme_py": "<vollständiges Skript>"}
```
