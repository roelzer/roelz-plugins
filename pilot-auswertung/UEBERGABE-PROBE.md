# Übergabe-Probe: Auftragsbuch (Zweig pilot/p2-leicht, Stand 0b49123)

Gelesen wurde nur, was ein Betreiber liest: `README.md` (einzige Anleitung, kein `docs/uebergabe/`) und die Befehle in `package.json`. Kein Blick in den Code. Alle Läufe ohne Netz (bwrap --unshare-net), Browser: Chromium über Playwright.

## Ablauf

| # | Schritt | Befehl / Handlung | Ergebnis | Befund |
|---|---|---|---|---|
| 1 | Voraussetzungen | README: „Keine Installation nötig“, Browser (Chromium getestet); für Webserver `npm start`; Tests Node ≥ 18 | Node 22, npm 10, Chromium vorhanden ✅ | Nicht genannt: `npm start` braucht Internet (lädt http-server per `npx`). |
| 2a | Start per Doppelklick | `file://…/app/index.html` | Seite lädt, keine Fehler in der Konsole ✅ | – |
| 2b | Start über Webserver | `npm start` ohne Netz | Erst nach gut 1 Minute Wartezeit da (npm versucht das Netz), läuft nur, weil http-server auf dieser Maschine zufällig schon installiert ist ⚠️ | Auf einem frischen Rechner ohne Netz geht das nicht: **nicht offline startbar über den Webserver-Weg**. |
| 2c | Tests | `npm test` ohne Netz | 38 von 38 grün ✅ | – |
| 3 | Beispieldaten | 2 Kunden, 3 Aufträge (Datum, Betrag `1.234,50`), Status in der Tabelle geändert, Suche `muller`/`strasse`, Filter-Chip „Fertig“, CSV-Export, neu laden | Alles wie beschrieben ✅. Ungültiger Betrag bekommt eine klare Fehlermeldung. CSV mit Semikolon, BOM, Dezimalkomma, Formelschutz (`'=SUMME…`, `'+49…`). Daten nach Neuladen noch da. | – |
| 4a | Sichern | README: „regelmäßig CSV exportieren“ | CSV-Datei entsteht ✅ | Die CSV ist nur ein Export, keine echte Sicherung. |
| 4b | Daten löschen | Browserdaten gelöscht | App ist leer ✅ (wie angekündigt) | – |
| 4c | Wiederherstellen | – | ❌ Die Oberfläche hat keinen Import und keine Wiederherstellung. Weder die CSV noch die „Rohdaten“-JSON lässt sich wieder einlesen. Zurück kamen die Daten nur über die Entwicklerkonsole (localStorage von Hand zurückschreiben), und das steht nirgends. | **Kein Weg zur Wiederherstellung.** |
| 5a | Update / neue Version | – | Die Anleitung sagt nichts zum Update. Probe: App-Ordner in einen anderen Ordner kopiert und per Doppelklick geöffnet: Daten noch da ✅ (Chromium, file://) | Update-Weg nicht beschrieben. Dass die Daten erhalten bleiben, hängt vom Browser ab und steht nicht in der Anleitung. |
| 5b | Wechsel des Startwegs | Erst Doppelklick, dann `npm start` → http://localhost:8080 | ❌ Unter localhost erscheint die App **leer**. Die Daten liegen getrennt, je nachdem, wie die App gestartet wurde. | Wer der Anleitung folgt („falls Doppelklick nicht geht → npm start“), glaubt, alle Daten seien weg. Die Anleitung warnt nicht davor. |
| 6a | Fehlerfall: kaputte Daten | localStorage absichtlich beschädigt, neu geladen | Klare Meldung, Original wird im Browser gesichert, „Rohdaten herunterladen“ liefert eine JSON-Datei ✅ (wie beschrieben) | Was man mit der JSON-Datei danach macht, steht nirgends (kein Import, kein Ansprechpartner). |
| 6b | Fehlerfall allgemein | – | Kein Abschnitt „Wenn etwas schiefgeht“ (Seite leer, Speicher voll, Nur-Lese-Modus: was jetzt?) | Lücke. |

## Gesamturteil: **teilweise übernehmbar**

Starten und Bedienen klappen nur nach README, ohne Raten. Die App verhält sich genau wie beschrieben, auch im Fehlerfall „kaputte Daten“. Für den Betrieb fehlt aber das Wichtigste: Daten lassen sich nicht wiederherstellen, und der zweite Startweg zeigt scheinbar leere Daten und braucht Internet.

## Lücken in der Anleitung nach Schwere

**Hoch**
1. **Keine Wiederherstellung.** CSV und Rohdaten-JSON lassen sich nicht einlesen. „Regelmäßig CSV exportieren“ schützt die Daten deshalb nicht wirklich. Verliert man die Browserdaten oder das Gerät, hilft nur, alles von Hand neu einzutippen.
2. **Startweg wechseln = Daten scheinbar weg.** Doppelklick (file://) und `npm start` (localhost) speichern getrennt. Die README schlägt den Wechsel aber selbst als Ausweg vor und warnt nicht davor.

**Mittel**
3. **`npm start` braucht Internet** (`npx --yes http-server`). Auf einem frischen Rechner ohne Netz geht es nicht, und selbst mit vorinstalliertem http-server dauert der Start offline über eine Minute. Die Anleitung nennt weder Internet noch Node/npm als Voraussetzung für diesen Weg.
4. **Kein Update-Abschnitt**: wie eine neue Version eingespielt wird, ob die Daten erhalten bleiben und dass man vorher exportieren sollte.
5. **Kein Abschnitt zur Fehlerbehebung**: was tun bei leerer Seite, beim Nur-Lese-Modus, bei vollem Speicher, mit der heruntergeladenen Rohdaten-Datei.

**Niedrig**
6. Umzug auf einen anderen Rechner oder Browser ist nicht beschrieben. Das ginge mangels Import ohnehin nicht.
7. Die Browser-Unterstützung ist nur für Chromium belegt. Ob Firefox oder Safari gehen, bleibt offen.
8. Die README mischt Betreiber-Teile (Starten, Daten) mit Entwickler-Teilen (Tests, Aufbau). Ein eigener Übergabe-/Betriebsteil fehlt.
