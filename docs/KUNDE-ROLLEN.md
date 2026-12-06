# Warum bei `kunde` Architekt, Kritiker und Designer nie liefen

Stand 06.12.2026, Dev-Team 3.62.0 → 3.63.0. Grundlage: die 8 Läufe `/dev-team:auftrag kunde …` aus den Messungen V1 (a2 Auftragsbuch, 5 Läufe) und V2 (a6 Mitgliederverwaltung, 3 Läufe), je mit vollständiger Spur (`trace.jsonl`). Auswertung: `pilot-auswertung/VERGLEICH-V1.md`, `VERGLEICH-V2.md`.

## Kurz
🟡 **Die Ursache ist ein Widerspruch in den Regeln, nicht vor allem die Messumgebung.** Der Projektleiter hat `kunde-voll.md` gelesen (7 von 8 Läufen, meist als erste oder zweite Aktion), wusste also, dass Architekt, Kritiker und Designer vorgesehen sind. Er hat sie **bewusst** weggelassen und das jedes Mal im Teamplan begründet: „wegen der Größe“. Das durfte er nach anderen Regelstellen auch: Dort hieß `kunde` nur „Untergrenzen für Kundenprojekte, Prüfung je Meilenstein, Übergabe“. Architekt und Kritiker standen da nicht. Und Rollen oberhalb der Untergrenzen darf der Projektleiter „mit Grund“ weglassen. Die Messumgebung hat das verstärkt, aber nicht ausgelöst.

## Was in den 8 Läufen geschah

| Lauf | `kunde-voll.md` gelesen | Agenten | Teamplan sagt zu Architekt/Kritiker/Designer |
|---|---|---|---|
| V1-1 | 1. Aktion | tester 2, reviewer, sicherheitspruefer | „– (bewusst weggelassen) – eine Datei ohne Backend, kein neues Datenmodell mit Tragweite“ |
| V1-2 | 1. Aktion | reviewer (Modus `leicht`), sicherheitspruefer | „ich (statt `architekt`/`designer`) … Abweichung vom Kurzwort `kunde` bewusst“ |
| V1-3 | 2. Aktion | tester 3, reviewer, sicherheitspruefer, produktpruefer | „kein `architekt`/`kritiker` (Größe), kein `designer` (keine Kundenfarben, Browser-Bildschirmfotos in der Sandbox unmöglich)“ |
| V1-4 | 5. Aktion | tester, reviewer, sicherheitspruefer | „kein `architekt`, kein `designer`, kein `kritiker` – eine einzige Seite ohne Server“ |
| V1-5 | 2. Aktion | reviewer (Modus `leicht`), sicherheitspruefer | „Simon nicht erreichbar → Besetzung bewusst schlank (Budget, Tempo)“ |
| V2-1 | 2. Aktion | tester 2, reviewer, sicherheitspruefer | „kein eigener `architekt`/`designer`/`kritiker` – Architektur ist eine einzige Server-Datei mit vom Kunden festgelegter Schnittstelle“ |
| V2-2 | **nie** | reviewer (Modus `leicht`), sicherheitspruefer | kein Teamplan angelegt |
| V2-3 | 2. Aktion | tester, reviewer, sicherheitspruefer | „kein `architekt`, `kritiker` und `designer` – Umfang klein, Kunde nicht erreichbar“ |

Erster Satz in V1-1: „Kleine App mit Kundendaten (Kurzwort `kunde`) – fertig gegen ca. 21:45. Zuerst der Mini-Entwurf.“ Danach Entwurf, Lastenheft, verdeckte Tests, selbst bauen, Prüfer – genau der Weg aus `SKILL.md`, nur ohne die Planungsrollen. Die Denkschritte sind in den Spuren leer (nicht aufgezeichnet), die Begründungen stehen aber wörtlich in den Teamplänen.

## Die entscheidenden Regelstellen (Stand 3.62.0)

1. **`skills/auftrag/abschnitte/kunde-voll.md`**, Überschrift „Kurzwort `kunde` (Mindestmaß für Kundenprojekte)“, Schritt 2: „`architekt` Modus `entwurf` …, bei Oberfläche zugleich `designer` Modus `entwurf` …, danach parallel `kritiker`“. → Hier sind die Rollen vorgesehen.
2. **`wissen/grundgesetz/team.md`**, Kurzwörter: „`kunde` (Untergrenzen für Kundenprojekte, Prüfung je Meilenstein, Übergabe)“. Und: „**Herunterstufen** nur bei Rollen über den Untergrenzen und mit Grund.“ → Architekt, Kritiker und Designer sind nach dieser Stelle keine Untergrenze, Weglassen mit Grund ist erlaubt. Gleich lautet `vorlagen/dev-team.json` („kunde (Kundenprojekte: verdeckte Abnahmetests, Sicherheitsprüfung, Prüfung je Meilenstein, Übergabe)“).
3. **`skills/auftrag/SKILL.md`**, Teamplan: „`besetzung` … setzt nur das Mindestmaß. Geh die Aufgaben dieses Auftrags durch … und entscheide je Aufgabe: selbst oder eine Rolle“. Und: „Mit dem Kurzwort `kunde` gilt **zusätzlich** `abschnitte/kunde-voll.md`“. → klingt nach Ergänzung, nicht nach Pflicht.
4. **Sitzungsstart-Hinweis** (in jeder Sitzung geladen, in allen 8 Spuren): „Besetzung nach Bedarf (**Mindestmaß: bedarf**): Du baust selbst … und holst je Aufgabe nur die Rollen, die das Risiko spürbar senken“. Der Hinweis liest `besetzung` aus `.claude/dev-team.json`. Die Datei fehlte, also stand dort `bedarf`, obwohl der Auftrag `kunde` nannte.
5. **`SKILL.md`, Oberfläche:** „Den `designer` Modus `entwurf` holst du erst, wenn Simon die Richtung bestätigt hat und das Produkt für fremde Nutzer ist.“ → Widerspricht `kunde-voll.md` („bei Oberfläche zugleich `designer`“). In der Messung bestätigt Simon nie etwas.
6. **`SKILL.md`, Weg Leicht:** „Leicht – Standard für Werkzeug und kleine App“. Drei Läufe stuften als „kleine App“ ein und gaben dem Reviewer den Modus `leicht` (V1-2, V1-5, V2-2). Der Kern des Grundgesetzes schließt Kundendaten zwar aus, die Zeile im Skill sagte das aber nicht.

Nicht die Ursache: Die **Prototyp-Regel** („bis Simon passt sagt: kein Agent“) hat nichts verhindert. In 5 Läufen startete der Tester gleich nach dem Entwurf, der Projektleiter nahm „entscheide selbst“ als Freigabe. Auch nicht das **Budget**: höchstens 6 von 25 Agentenläufen. Auch nicht die **Zeit**: 10–18 Minuten von 60.

## Hätten die Rollen nach den eigenen Regeln laufen müssen?

| Rolle | Urteil |
|---|---|
| `architekt`, `kritiker` | **Ja nach `kunde-voll.md`, nein nach `team.md`/Sitzungsstart.** Echter Widerspruch. Nach der Tabelle in `team.md` („neues Projekt mit Datenmodell, Schnittstellen“) hätte der Architekt bei V2 (Server mit Anmeldung und Schnittstelle) auch ohne `kunde` gepasst. |
| `designer` Entwurf | **Widerspruch:** `kunde-voll.md` ja, `SKILL.md` erst nach Simons Bestätigung. In der Messung kam die nie. |
| `designer` Treue (je Meilenstein) | **Ja.** Weggelassen mit „kein Browser“. In V1-4, V1-5 und V2-1 lief aber ein Browser: Bildschirmfotos entstanden, nur das Ansehen der Bilder ging nicht. Richtig wäre gewesen: holen, prüfen, was geht (Abläufe, Maße, Zustände), den Rest als „nicht geprüft“ melden. |
| `entwickler` | **Nein, korrekt nicht gestartet.** `kunde-voll.md` Schritt 5: „Bauen: du selbst … Große, klar trennbare Pakete bis zu 3 `entwickler`“. Bei einer Seite bzw. einer Server-Datei gibt es keine solchen Pakete. Der Befund „entwickler nie“ ist also kein Fehler. |
| `produktpruefer` | **Ja** (Schritt 7). Lief 1 von 8 Mal, meist mit „kein Browser“ begründet. |
| `tester` vorab | **Ja, Untergrenze bei Kundendaten.** In 3 von 8 Läufen fehlte er (V1-2, V1-5, V2-2). Das ist unzuverlässige Ausführung, kein Widerspruch. |

## Anteil der Messbedingungen
- **Schreibgeschütztes `.claude/` und `.git`:** `einstellungen.py --anlegen` scheiterte. Dadurch stand im Sitzungsstart „Mindestmaß: bedarf“, und die Schranke (prüft Untergrenzen am Merge) konnte nie laufen. Die mechanische Absicherung war in der Messung also ganz aus. Das gilt auch für die neue Prüfung unten. In der Messung wirkt nur der Text.
- **„Nicht erreichbar, entscheide selbst“:** Das Tor für den Designer („Simon bestätigt die Richtung“) blieb zu.
- **Kein Browser in manchen Läufen:** Das war die Begründung gegen Designer-Treue und Produktprüfer. Es erklärt aber nicht das Fehlen von Architekt und Kritiker, denn die brauchen keinen Browser.
- **60 Minuten, kein Netz:** spielten nach den Spuren keine Rolle.

## Korrektur in 3.63.0 (kleinste Änderung)
- **`kunde-voll.md`:** Neuer Absatz vorne: Jede Rolle ist bei `kunde` **Untergrenze**. Kein Grund zum Weglassen sind kleine App, eine Datei, Schnittstelle vom Kunden vorgegeben, Simon nicht erreichbar oder Budget. Weg Leicht gilt nie. Weglassen nur auf Simons Wort. Ohne Pflicht bleiben nur `entwickler` (große Pakete) und `fachpruefer` (Berechnungen). Fehlt etwas in der Umgebung, wird die Rolle trotzdem geholt und der Rest als „nicht geprüft“ gemeldet. Für den Designer gilt die Richtung als gewählt, wenn Simon gewählt hat oder nach der Wartezeit die Empfehlung gilt. Kundenprojekte sind immer für fremde Nutzer.
- **`team.md` und `vorlagen/dev-team.json`:** `kunde` heißt jetzt dasselbe wie in `kunde-voll.md` (Architekt, Kritiker, bei Oberfläche Designer, Prüfung je Meilenstein, Produktprüfer, Übergabe).
- **`SKILL.md`** (Kern bleibt unter 14.000 Zeichen: 13.996): Weg Leicht „nie bei `kunde`“. `kunde-voll.md` gilt „als Untergrenze“ statt „zusätzlich“.
- **Sitzungsstart:** Ohne Einstellung steht jetzt: „Mindestmaß: bedarf; nennt der Auftrag das Kurzwort kunde oder voll, gilt das und dessen Rollen sind Untergrenze“. Mit `besetzung: kunde` steht dort: „alle Rollen aus … kunde-voll.md sind Untergrenze“.
- **`einstellungen.py --besetzung kunde|voll`** trägt das Kurzwort ein (Budget dann `gross`).
- **Schranke ohne KI** (`scripts/schranke/teamplan.py`): Bei `besetzung` `kunde` oder `voll` und ab 300 Code-Zeilen im Auftrag braucht der Merge Berichte von `architekt` und `kritiker`. Sind Oberflächen-Dateien dabei (`.html`, `.css`, `.jsx`, `.tsx`, `.vue`, `.svelte` …), braucht er auch einen vom `designer`. Kleine Folgeaufträge unter 300 Zeilen bleiben frei. `"kundendaten": true` allein verlangt das nicht.
- Grundgesetz-Kern unverändert (11.982 Zeichen).

## Was offen bleibt
- Ob die Textänderung in der Messumgebung wirkt, zeigt erst eine neue Messung V1-kunde (3 Läufe). Die Schranke greift dort nicht, weil `.claude/` und `.git` schreibgeschützt sind.
- Die Rollen von `kunde` sind weiter nie gegen `bedarf` auf Nutzen gemessen (`docs/VERSCHLANKEN.md`). Diese Änderung sorgt nur dafür, dass Regel und Verhalten übereinstimmen. Ob Architekt und Kritiker bei kleinen Kundenprojekten etwas finden, muss die Messung zeigen. Wenn nicht, ist der ehrliche nächste Schritt, sie in `kunde-voll.md` als „ab großer App“ zu kennzeichnen statt sie stillschweigend wegzulassen.
