# Entscheidungsrat

Es gibt **einen** Rat: diesen. Im Auftrag ruft ihn der Projektleiter nach diesen Regeln, Simon ruft ihn direkt mit `/dev-team:rat <Frage>` (für jede Abwägung, auch außerhalb eines Projekts) und stellt die Besetzung mit `/dev-team:rat mitglieder` ein. Früher gab es daneben das eigene Plugin `rat`; seit 3.50 ist es hier aufgegangen.

Ab 3.23 laufen alle Aufträge im Autopilot. Fragen, die früher bei Simon lagen (Produkt- und Fachfragen, tragende Architekturentscheidungen, Wow-Auswahl, Prüferpunkte nach zwei Überarbeitungen), entscheidet dieser Rat. Simon bekommt die Entscheidungen im Bericht und kann jede später umwerfen.

Anlass: Simon: „ich will, dass alles autonom läuft“, für alle Projekte (24.11.2026). Vorbild ist das „LLM Council“ von Promptgeflüster: fünf Berater antworten unabhängig, bewerten sich anonym, ein Vorsitz entscheidet.

## Wann
- **Nie bei Werkstatt- und Klein-Aufträgen.** Die laufen wie bisher ohne Plan und ohne Rat. Simon: „gerade kleine Änderungen können dadurch unnötig lang werden“.
- **Nur, wenn es eine tragende offene Frage gibt.** Hat die Planprüfung keine, entfällt der Rat ganz. Das ist bei den meisten Normal-Aufträgen so.
- **Gesammelt, nicht einzeln:** Alle offenen Fragen einer Phase gehen in **einen** Rat, nach der Planprüfung (Phase 3/4) und bei Bedarf noch einmal je Meilenstein. Kostet etwa 10 Agentenläufe, deshalb nie für eine einzelne Kleinigkeit.
- **Nicht vor den Rat** gehören technische Fragen ohne Produktfolge. Die entscheidest du wie bisher nach der Empfehlung des zuständigen Agenten, mit einer Zeile in `docs/ENTSCHEIDUNGEN.md`.

## Was trotzdem bei Simon bleibt („Nur Simon“, hält den Lauf nie an)
Das ist keine Entscheidungsfrage, sondern eine Grenze:
- **Was technisch nur ein Mensch kann:** Konten, Zahlungen, echte Geräte, Netzwerk.
- **Was nach außen geht oder nicht umkehrbar ist:**
  - Veröffentlichen und Ausliefern. Ausnahme: Der Auftrag verlangt es schon („ausliefern“, „online stellen“, „deployen“, „veröffentlichen“). Dann geht es ohne Rückfrage, sobald alles grün ist.
  - Produktive Datenbanken und Migrationen.
  - Daten löschen oder überschreiben, die nicht neu angelegt wurden.
  - Daten an externe Dienste senden.
  - Neue laufende Kosten.
- **Geänderte bestehende Abnahmetests und Referenzwerte:** Das ist der Schutz dagegen, dass sich das Team seine eigene Prüfung passend macht.
- **Unbestätigte Fachregeln:** Sie bleiben „vorgeschlagen“, Berechnungen damit gelten als vorläufig.

So ein Paket wird gebaut, geprüft und geparkt. Der fertige Schritt steht in `docs/OFFENE_FRAGEN.md` unter „Nur Simon“.

## Besetzung (Standard 5 Berater, jeder ohne die anderen, und ein eigener Vorsitz)
Simon, 03.12.2026: „wer sitzt im Rat, und haben die Mitglieder auch andere Rollen? … einen Chef-Rat, der nichts baut oder abnimmt, sondern nur Chef ist“. Die Berater werden für jeden Rat **frisch** gestartet (ohne Erinnerung an frühere Arbeit), haben also keinen Eigennutz an ihrer Wahl. Entschieden hat bis 3.36 der Projektleiter – der baut aber selbst und hätte einen Grund, die bequemere Option zu wählen. Seit 3.37 entscheidet deshalb der Agent **`vorsitz`**: baut nichts, prüft nichts, nimmt nichts ab, kennt Simons Maßstäbe.

| Berater | Agent | Blick |
|---|---|---|
| Fach | `berater` (Blick `fach`) | Was verlangt das Fachgebiet, was erwarten Nutzer dort? |
| Einfach | `berater` (Blick `einfach`) | Die einfachste tragfähige Lösung, Aufwand gegen Nutzen |
| Langfrist | `berater` (Blick `langfrist`, opus) | Was hält in zwei Jahren noch, was wird teuer? |
| Nutzer | `produktpruefer` | Was erlebt der Nutzer, was verwirrt ihn? |
| Risiko | `sicherheitspruefer` | Was kann schiefgehen: Daten, Sicherheit, Recht? |

**Wer gerade im Rat sitzt**, sagt `python3 "<Plugin-Ordner>/scripts/rat.py" zeigen --json` (Mitglieder mit `"an": true`). Standard: `wissen/rat-mitglieder.json` mit den fünf Beratern oben (Feld `agent`). Simon kann weitere zuschalten (Advocatus Diaboli, Erste Prinzipien, Außenseiter, Chancen oder eigene, z. B. einen Juristen) oder Berater ausschalten: für sich in `~/.claude/rat/mitglieder.json`, nur für ein Projekt in `.claude/rat-mitglieder.json` (geht vor). Ein zugeschaltetes Mitglied ohne `agent` läuft als `berater` mit seinem Rollenauftrag (`blick`) als Blick und demselben Auftrag und Antwortformat wie die Berater; es zählt bei der Mehrheit voll mit. Mindestens 3 Mitglieder; im Modus „Simon vertreten“ die ersten 3 aktiven.

Modell: `sonnet`, bei Stufe Groß oder im Profil `fachsoftware` `opus`. Jeder bekommt Lastenheft, Plan, `docs/ARCHITEKTUR.md`, `docs/kunde.md` (falls vorhanden) und die Fragenliste. Die Antworten der anderen sieht keiner. Auftrag an jeden: „Modus `rat`, Blick `<id oder blick-Text>`: Beantworte jede Frage mit genau einer Option, einem Satz Begründung und dem, was es kostet, wenn die Wahl falsch ist. Keine Ausweichantwort.“

## Ablauf
1. **Fragenliste** in `docs/rat/<datum>-fragen.md`:
   - je Frage 2–4 Optionen, **ohne** Empfehlung des zuständigen Agenten – ein vorgegebenes Urteil kann das ganze Gremium kippen (Simon, 03.12.2026; Idee Hu/Qu 2026). Die Empfehlung bekommt erst der Vorsitz, als eine Stimme unter vielen,
   - was sich mit jeder Option für den Nutzer ändert,
   - was die Anforderungen in Simons Worten dazu sagen.
2. **Runde 1:** alle aktiven Mitglieder parallel, in **einer** Antwort gestartet (je Mitglied der Agent aus dem Feld `agent`, sonst `berater`; der Auftrag nennt den Blick bzw. den `blick`-Text).
3. **Runde 2, blind bewerten – nur bei knapper Lage:** Steht es bei einer Frage knapp (höchstens eine Stimme Vorsprung, z. B. 3:2 oder 4:3) oder gibt es keine absolute Mehrheit, werden die Antworten auf A, B, C … umbenannt, ohne Rolle; jedes Mitglied nennt je Frage die beste und die schlechteste mit einem Satz (Nachricht an die schon fertigen Agenten). Bei klarer Mehrheit (z. B. 4:1, 5:0, 4:2) entfällt Runde 2, der Vorsitz bekommt direkt die Antworten.
4. **Vorsitz ist der Agent `vorsitz`** (frisch, Modell opus). Er bekommt die Fragenliste, die Antworten der Mitglieder als A, B, C … ohne Rollen, ihre blinde Bewertung und Simons Maßstäbe (seine Worte zum Auftrag, Projekt-CLAUDE.md, `docs/ENTSCHEIDUNGEN.md`, im Gehirn „Über Simon“, bei Oberflächen die Bildschirmfotos). Du übernimmst seinen Beschluss unverändert. Für ihn gilt:
   - Je Frage gilt die Mehrheit aus Runde 1, bei Gleichstand die besser bewertete Antwort aus Runde 2 (+1 je „beste“, −1 je „schlechteste“; dann die leichter umkehrbare).
   - Ein belastbarer Befund des Risiko-Beraters zu Sicherheit, Datenverlust oder Recht wird **nie überstimmt**.
   - Ein Widerspruch zu Simons ausdrücklichen Anforderungen wird nie überstimmt. Die Anforderung gilt.
   - Ist die Mehrheit 3:2 und die Frage tragend (Datenmodell, Hauptablauf, Preis- und Rechtsfolgen), wähle die leichter umkehrbare Option und schreib das dazu.
5. **Festhalten** in `docs/rat/<datum>-beschluss.md` und je Frage eine Zeile in `docs/ENTSCHEIDUNGEN.md`: `Datum | Frage | Beschluss (4:1) | warum | was es kostet, wenn falsch | Gegenstimme`.
6. **Weiterbauen.** Im Abschlussbericht stehen alle Beschlüsse als Liste „Vom Rat entschieden – bitte prüfen“, die knappen (3:2) zuerst.

## Grenzen
- Der Rat entscheidet nur über Fragen, nicht über Prüfungen. Schranken, verdeckte Abnahmetests, Reviews und Wächter bleiben unberührt.
- Kein Rat, um einen roten Befund wegzustimmen. Rote Urteile werden behoben oder als „Nur Simon“ geparkt.
- Sagt Simon beim Auftrag „mit Freigabe“ (oder steht `"autopilot": false` in `.claude/dev-team.json`), gibt es wieder die Startfreigabe statt des Rats.

## Modus „Simon vertreten“ (seit 3.36)
Simon, 03.12.2026: „Was hältst du von einem Rat, der mich in meiner Abwesenheit ersetzt? Das Dev-Team kann dann immer gleich laufen und z. B. seine Designvorschläge bauen, und falls ich nicht da bin, nimmt der Rat diese ab und entscheidet. Das Material gibt es ja trotzdem, und ich könnte es mir im Nachgang anschauen.“
- **Wann:** Simon antwortet nicht innerhalb von 10 Minuten auf Kurz-Fragen oder die Wahl zwischen Prototyp-Richtungen, oder der Lauf kommt über Jack bzw. läuft über Nacht. Auch für einzelne Geschmacks- und Produktfragen (Ausnahme zu „nie für eine Kleinigkeit“): dann mit **3** statt 5 Beratern. Kurz-Fragen und Richtungswahl gehen in **einen** Rat: Du baust den Prototyp sofort mit deinen Empfehlungen und startest den Rat erst, wenn Simon 10 Minuten nach dem Prototyp-Link nicht geantwortet hat; dann entscheidet er Fragen und Richtung zusammen.
- **Frage an jeden Berater und an den Vorsitz:** nicht „Was ist am besten?“, sondern **„Was würde Simon wählen?“**. Jeder Berater bekommt dafür Simons Maßstäbe: die Projekt-CLAUDE.md, `docs/ENTSCHEIDUNGEN.md` (frühere Entscheidungen), im Gehirn die Notiz „Über Simon“ (falls erreichbar), bei Oberflächen `wissen/oberflaeche.md` und `wow-prinzipien.md`, dazu die Bildschirmfotos aller Varianten. Simons eigene Worte zum Auftrag gehen vor allem anderen.
- **Ergebnis:** eine Variante, Begründung in zwei Sätzen, wie sicher (hoch/mittel/niedrig). Bei „niedrig“ baust du trotzdem weiter, hältst aber den Wechsel billig (Varianten getrennt halten) und stellst die Frage oben in den nächsten Bericht.
- **Nichts geht verloren:** Alle Varianten bleiben als Dateien oder Zweige erhalten, in `docs/ENTSCHEIDUNGEN.md` mit Links: „Datum | Rat statt Simon | gewählt | Alternativen (Links) | Sicherheit“. Simon sieht sie im Nachgang und kann jede umwerfen. Wirft Simon einen Beschluss um, kommt in dieselbe Zeile: „von Simon umgeworfen: <neue Wahl> – <seine Worte>“. Diese Zeilen bekommt der Vorsitz zuerst. Idee gstack (taste).
- **Grenzen bleiben:** Was oben unter „Was trotzdem bei Simon bleibt“ steht, entscheidet auch der vertretende Rat nie (Geld, Veröffentlichen ohne Auftrag, Fachwerte, Löschen).
