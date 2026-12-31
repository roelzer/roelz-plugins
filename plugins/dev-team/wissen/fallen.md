# Fallen, die Laien-Aufträge nicht nennen

Vor dem Bauen lesen. Ein kurzer Auftrag schweigt über das, was für den Auftraggeber selbstverständlich ist. Geh die passenden Zeilen durch, nimm die **drei bis fünf, die hier wirklich zutreffen**, und schreib je einen Test. Der Rest ist kein Zusatzauftrag. Ausnahme: Hat das Programm eine Anmeldung, läuft es am Handy oder steht es öffentlich im Netz, gelten **alle passenden Punkte** dieser Zeilen.

**Oberste Regel:** Lieber deutlich ablehnen als still falsch. Was das Programm nicht sicher deuten kann, meldet es mit Zeile und Wert; ein weggelassener Posten steht sichtbar in der Ausgabe. Eine getroffene Annahme steht im Bericht und in der Anleitung.

**Immer, wenn Zahlen eingelesen werden** (zählt nicht zu den drei bis fünf): je Eingabeweg (Kommandozeile, Datei, Formular) ein Test mit `1.000` und `1.250,5`.

| Wo | Was schiefgeht |
|---|---|
| Zahlen aus Eingabe oder Datei | Deutsche Schreibweise: `0,05`, `1.250,5`, **`1.000` = tausend**; auch `€`, `%`, Leerzeichen, Minus. Wirklich Mehrdeutiges (`1,250`) mit Meldung abbrechen. |
| Geld | Mit Dezimalzahlen rechnen, kaufmännisch runden (0,475 wird 0,48), erst je Posten, dann summieren; die Summe muss zu den gezeigten Zeilen passen. Netto oder brutto klären. |
| Einheiten und Fachformeln | Faktoren 10, 1000, 3,6, 60; hin und zurück oder einfach; Geltungsbereich der Formel. Stoffwerte und Konstanten mit Quelle, außerhalb der Tabelle ablehnen. Größenordnung von Hand gegenrechnen. |
| Auswahl nach Grenzwert | Ungerundet vergleichen, genau auf der Grenze testen, alle Grenzen zugleich erfüllen; passt nichts, das sagen statt das Nächstbeste zu nehmen. Listen nicht als sortiert annehmen. |
| Dateien aus Excel | Windows-1252 und UTF-8 mit BOM, Semikolon, leere Zeilen, andere Spaltenfolge, Zusatzspalten, führende Nullen (PLZ, Artikelnummer). |
| Handgepflegte Mappen | Ausgeblendete Zeilen, Spalten und Blätter sowie Sicherungs-, Alt- und Vorlageblätter **nicht mitzählen, aber mit Namen und Betrag nennen**. Zwischensummen nicht doppelt zählen; Formeln ohne gespeicherten Wert **nie als leer oder 0 lesen**: nachrechnen, sonst die Zeile melden; verbundene Zellen gelten für alle ihre Zeilen; Datum als Text, Tippvarianten desselben Namens. |
| Zeichnungen, Pläne, fremde Formate | Einheit der Datei, eingefügte Bauteile, abgeschaltete Ebenen, Bögen. Unbekannte Elemente nennen statt übergehen. |
| Datum und Zeit | Unmögliche Tage, Monats- und Jahreswechsel, Schaltjahr, Sommerzeit, über Mitternacht; „bis“ mit oder ohne letzten Tag. |
| Läuft öfter | Zweimal starten darf nichts doppelt buchen; Abbruch mittendrin darf nichts Halbes hinterlassen (erst vollständig in eine neue Datei, dann umbenennen, Merker zuletzt). |
| Mehrere Dateien zusammenführen | Fehlender Partner, doppelter Schlüssel, Widerspruch: den Fall ganz zurückhalten und nennen, die übrigen weiter verarbeiten. |
| Bestehende Dateien | Nie ungefragt überschreiben oder löschen; Original unverändert lassen. |
| Anmeldung und Konto | Passwort nur aus Leerzeichen ablehnen, aber nie still kürzen; Name mit Emoji, Umlaut, Arabisch; E-Mail in Groß- und Kleinschreibung ist ein Konto; Einrichtung abgebrochen (nirgends „null“); Konto gelöscht und neu angelegt: keine alten Daten, alte Sitzung ungültig; auf zwei Geräten angemeldet; „Mit Apple anmelden“ mit versteckter E-Mail. |
| Am Handy | Drehen mitten in der Eingabe, riesige Systemschrift, Falt-Handy, sehr langsames oder abreißendes Netz, Zurück-Taste, zweimal tippen, Berechtigung (Kamera, Standort) abgelehnt: Eingaben bleiben erhalten, der Weg geht weiter. |
| Bedienen: Formular, Knopf, Menü, Preis (zählt nicht zu den drei bis fünf) | Ohne Rückmeldung wirkt es tot. Was davon vorkommt, von selbst einbauen: falsches Feld schüttelt einmal kurz, dazu die Meldung am Feld (auch für Vorlesegeräte); „Senden“ wird am selben Platz weich zu „Gesendet“, erst wenn es wirklich durch ist; das Menü wächst aus seinem Knopf; ändert sich Preis oder Ergebnis, wechseln die geänderten Ziffern nacheinander. 150–400 ms, nur `transform` und `opacity`, bei `prefers-reduced-motion` ohne Bewegung. Kein Schmuck: keine kippenden Karten, keine zerfließenden Knöpfe, Konfetti nur beim seltenen Erfolg. |
| Öffentlich im Netz | Impressum und Datenschutz auf jeder Seite, nichts von fremden Servern vor der Zustimmung, keine vorangekreuzten Häkchen; am Ende `fach/website/scripts/recht.mjs <Build-Ordner>`, Einzelheiten `fach/website/wissen/recht.md`. |
| Ende des Programms | Verständliche deutsche Meldung, Rückgabewert ungleich 0 bei Fehler, nie eine rohe Fehlerausgabe. |
