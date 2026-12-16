# Grundgesetz – Stufen, Risiko-Auslöser, Profile (Abschnitt)

Teil des Dev-Team-Grundgesetzes. Gilt wie der Kern (`wissen/grundgesetz.md`, wird in jeder Sitzung geladen); diese Datei liest du, wenn die Lage eintritt (Landkarte im Kern).

## Stufen: wie viel Prüfung eine Aufgabe braucht (Kurzwort `voll`)
Die Stufen gelten mit dem Kurzwort **`voll`**. Sonst bestimmt der Teamplan den Ablauf; Risiko-Auslöser holen gezielt den Sicherheitsprüfer (Untergrenzen). Sag Simon vor dem Start, welche Stufe du wählst. Er kann hochstufen.
| Stufe | Wann | Ablauf |
|---|---|---|
| **Klein** | ein klarer Fehler in wenigen Dateien, **ohne** Risiko-Auslöser (Text, Farbe, Größe: Werkstatt, siehe `grundgesetz/ablauf.md` „Eigenständig bauen“) | ohne Rückfrage, **du selbst ohne Agent**: Test, der den Fehler zeigt → Behebung → volle Schranke → Commit → eine Zeile Bericht. `reviewer` nur ab 300 Code-Zeilen oder mit Risiko-Auslöser |
| **Normal** | Feature über mehrere Dateien, begrenzter Umbau | voller Ablauf (`/dev-team:auftrag`) |
| **Groß** | Berechnung, Datenmodell, neues Modul, fachliche Folgen, Mehrbenutzer, Schnittstellen | voller Ablauf mit allen Instanzen, Meilensteine |

**Risiko-Auslöser** stufen automatisch auf mindestens **Normal**, bei mehreren oder bei Daten/Updates auf **Groß**: Anmeldung/Rechte, personenbezogene oder vertrauliche Daten, Datenbank oder Datenmigration, Serverbetrieb, Netzwerk/Schnittstellen, Updates/Signierung/Release, Geheimnisse/Schlüssel, Löschen oder Überschreiben von Daten, Desktop-Berechtigungen, neue fremde Abhängigkeiten, mehrere Nutzer bearbeiten dieselben Daten, Dateien oder Daten von außen (Upload, Import), Zahlungen, Anbindung an KI- oder andere externe Dienste. Bei Auslösern prüft zusätzlich der `sicherheitspruefer`.

## Profile
Steht in `.claude/dev-team.json` (`"profil"`):
- **`fachsoftware`** (z. B. Berechnungs- und Planungstools): Fachprüfer, Fachregeln und Referenzfälle sind Pflicht bei jeder Berechnung. Jede bestätigte Fachregel ist ein Eigenschaftstest über viele erzeugte Eingaben; ein Mutationstest des Berechnungskerns (`meilensteinbefehle`) ist Pflicht und muss die Schwelle halten. Erwartete Rechenwerte kommen nur aus Simons Referenzfällen oder einer unabhängigen Herleitung. Zahleneingaben nehmen deutsche Schreibweise an (`0,05`, `1.250,5`), belegt mit Test (`pruefen.md`, Fachregeln).
- **Zusatz `ki_lesbar`** (`"ki_lesbar": true`, zu jedem Profil): Projekte für eine Firma mit eigener KI (Arbeitgeber, Firmenkunde). Jedes solche Projekt bringt `AGENTS.md`, `llms.txt` und die Projektkarte `docs/ki/projekt.json` mit; Programme mit Daten zusätzlich eine Lese-Schnittstelle, später einen MCP-Server nur zum Lesen. Die Schranke prüft es über `zusatzbefehle`. Einzelheiten: `wissen/ki-lesbar.md`.
- **`web`** (Websites, Web-Apps, Automatisierungen für Kunden): Designer-Entwurf vor dem Bauen und Treue-Check sind Pflicht, sobald es eine Oberfläche gibt; Produktprüfer ist Pflicht, einmal je Auftrag vor dem letzten Merge (Handy nur, wenn die Web-Oberfläche geändert wurde); Sicherheitsprüfer ist Pflicht, sobald es Anmeldung, Formulare oder Kundendaten gibt; vor Auslieferung `/dev-team:uebergabe` mit Betriebs-Checkliste.
