# Design-Vorlagen `foto` und `leitwarte` gegen „ohne Plugin“

30.12.2026. Werkzeug: `../design.py`. Aufgaben vor dem ersten Lauf eingefroren (`aufgaben/EINGEFROREN.sha256`). Beide Seiten bekommen denselben Text und dieselben Fotos (Ausschnitte aus Poly Haven, CC0). Auf beiden Seiten dasselbe Modell, je Zelle ein Lauf, zwei blinde Urteile (Opus / Sonnet, Reihenfolge getauscht), Gesamtnote. Fotografiert nach 7 Sekunden, Laptop und Handy, erster Bildschirm.

| Aufgabe | Vorlage | mit | ohne | Dauer mit / ohne |
|---|---|---|---|---|
| Hausmeister | `foto` | 8,5 · 8 | 7,5 · 7 | 3 / 2 min |
| Gartenbau | `foto` | 8 · 8 | 7 · 7 | 3 / 3 min |
| Bauhof | `foto` | 8 · 8 | 7 · 7 | 3 / 3 min |
| Sanierung | `foto` | 8 · 8 | 7,5 · 7 | 2 / 2 min |
| Denkmalverein | `foto` | 8 · 7 | 7,5 · 8 | 3 / 2 min |
| Kanalkolonne (Gegenprobe) | `foto` | 8 · 8 | 7 · 6 | 3 / 3 min |
| Wasserwerk | `leitwarte` | 8,5 · 8 | 7,5 · 7,5 | 11 / 5 min |
| Freibad | `leitwarte` | 8,7 · 8 | 8,1 · 7 | 12 / 5 min |
| Nahwärme (frisch) | `leitwarte` | 8,5 · 7 | 8 · 8 | 12 / 5 min |
| Kläranlage (frisch) | `leitwarte` | 8,5 · 7,5 | 7,5 · 8 | 12 / 11 min |

**Ergebnis:** `foto` 11 von 12 Urteilen, im Schnitt 8,0 gegen 7,1, gleich schnell, auch an der frischen Aufgabe klar vorn. `leitwarte` 4 von 4 an den Aufgaben, an denen sie entstanden ist, an frischen Aufgaben aber nur Gleichstand (2 zu 2, je 7,9 im Schnitt). Der eine Juror (Opus) sieht dort jedes Mal das Modell vorn, der andere (Sonnet) jedes Mal den gezeichneten Schnitt mit mehr Betriebsdaten.

**Zwischenfassungen, die nicht reichten:** `foto` 1 und 2 (Satz auf dunklem Verlauf über dem Foto, roter Stift): Hausmeister 8 · 7 gegen 7,5 · 8, dann 7 · 6 gegen 8 · 7; Gartenbau 8 · 7 gegen 8,5 · 8; Sanierung 8 · 8 gegen 7 · 7, dann 8,5 · 8 gegen 7,5 · 7. Kritik: „Werbeseite“, „übrige Fotos sind Briefmarken“, krakelige Striche. `foto` 3: Sanierung 8 · 6 gegen 7,5 · 7. `foto` 4 und 5 an neuen Aufgaben: Bauhof 7 · 7 gegen 8 · 8 (Schild am Rand abgeschnitten), Denkmalverein 6,5 · 6 gegen 8 · 8 (zwei Überschriften, Nummern passten nicht zum Schritt). `leitwarte` 1: Wasserwerk 8,4 · 7 gegen 7,9 · 8, Freibad 8 · 7,5 gegen 8,5 · 8 (am Handy zu klein, Normalbereiche fehlten). `leitwarte` 2 an der frischen Nahwärme: 8 · 7 gegen 8,5 · 8 (auskühlende Häuser leuchteten rot, also heiß). `leitwarte` 3 mit Eisblau: Nahwärme 8 · 8 gegen 8,5 · 7, Kläranlage 8,5 · 7 gegen 8 · 8 (am Handy zu stark beschnitten). Die Tabelle zeigt Fassung 4: kleinerer Zoom, die übrigen Stationen als Liste unter dem Bild. Erst danach kam dazu, dass ein zweiter Alarm in dieser Liste rot und zuerst steht; das ändert die gemessenen Bilder nicht.

**Danach geändert:** Nach den Messungen hat ein unabhängiger Prüfer Fehler im Verhalten gefunden (Vorhersage bei fehlenden oder fallenden Werten, „Alles läuft“ trotz verletzter Grenze, Fokus der Tastatur). Die sind behoben, der Aufbau der Bildschirme ist gleich geblieben; im Beispiel von `foto` lautet nur der Satz anders. Nahwärme und Kläranlage sind mit der endgültigen Fassung gemessen, die übrigen Aufgaben danach nicht noch einmal.

**Grenzen:** je ein Lauf, Noten derselben Seite schwanken um etwa einen Punkt. Alle Aufgaben außer den Gegenproben haben die Vorlage mitgeformt. Hausmeister, Gartenbau und Bauhof sind mit der jeweils vorletzten Fassung gemessen. Die Läufe liefen gleichzeitig, die Dauer der Leitwarten (Rechenzeit in Blender) ist dadurch eher zu hoch.
