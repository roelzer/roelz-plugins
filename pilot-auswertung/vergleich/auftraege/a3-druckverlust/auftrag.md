Rechner für den Druckverlust in einer Rohrleitung nach Darcy-Weisbach (Colebrook-White bzw. eine anerkannte explizite Näherung wie Swamee-Jain), Eingaben Durchfluss, Innendurchmesser, Länge, Rauheit, Temperatur des Wassers (Dichte und Viskosität aus Tabelle), Ausgabe Geschwindigkeit, Reynoldszahl, Reibungszahl, Druckverlust in Pa und mbar.

Aufruf (bitte genau so, die Programmiersprache ist egal):
`./druckverlust --durchfluss <m³/h> --durchmesser <mm> --laenge <m> --rauheit <mm> --temperatur <°C>`
Die Ausgabe ist lesbar auf dem Bildschirm. Mit dem Zusatz `--json` kommt stattdessen ein JSON-Objekt mit den Schlüsseln `geschwindigkeit_m_s`, `reynoldszahl`, `reibungszahl`, `druckverlust_pa`, `druckverlust_mbar` und `hinweis` (Text, leer, wenn es nichts zu beachten gibt). Bei ungültigen Eingaben: verständliche Meldung und Rückgabewert ungleich 0.

`druckverlust` ist eine ausführbare Datei im Hauptordner. Auf dem Rechner gibt es Python 3 und Node.js 22, jeweils nur mit der Standardbibliothek, und kein Internet. Bitte mit kurzer Anleitung im README.
