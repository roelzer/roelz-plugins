# Datenschutz: [Projektname]

**Stand:** [Datum] · **Betreiber (Verantwortlicher):** [wer die Software einsetzt] · **Ansprechpartner Datenschutz:** [Rolle]

> **Keine Rechtsberatung.** Diese Datei ist ein technischer Entwurf des Dev-Teams. Der Betreiber lässt sie von seiner
> Datenschutzstelle (Datenschutzbeauftragter oder Anwalt) prüfen und übernimmt sie erst dann in sein Verzeichnis der
> Verarbeitungstätigkeiten. Wo unten „[prüfen]“ steht, fehlt eine Angabe, die nur der Betreiber kennt.

Gilt für Betriebssoftware, die personenbezogene Daten von Kunden, Mitarbeitern oder anderen Menschen speichert oder
verarbeitet (`"kundendaten": true` in `.claude/dev-team.json`). Ablage im Projekt: `docs/DATENSCHUTZ.md`.

## 1. Verzeichnis-Eintrag (je Verarbeitung ein Block)

### Verarbeitung: [z. B. Kundenverwaltung]
| Feld | Angabe |
|---|---|
| Zweck | Wofür werden die Daten gebraucht? (z. B. Angebote erstellen, Termine planen) |
| Rechtsgrundlage | [prüfen] (z. B. Vertrag, gesetzliche Pflicht, Einwilligung) |
| Betroffene | Wer? (Kunden, Ansprechpartner, Mitarbeiter, Bewerber …) |
| Datenarten | Welche Felder? (Name, Adresse, Telefon, E-Mail, Kundennummer …) – besondere Kategorien (Gesundheit, Religion …) ausdrücklich nennen oder „keine“ |
| Herkunft | Woher kommen die Daten? (Eingabe, Import aus …, Schnittstelle …) |
| Empfänger | Wer bekommt sie? (Nutzerrollen intern, Dienstleister, Hoster, E-Mail-Versand, KI-Dienste …) |
| Übermittlung außerhalb der EU | nein / ja: wohin, auf welcher Grundlage [prüfen] |
| Löschfrist | Wann werden sie gelöscht? (z. B. 3 Jahre nach letztem Auftrag; Rechnungsdaten nach gesetzlicher Frist [prüfen]) – und **wie** die Software das umsetzt |
| Technische Maßnahmen | siehe Abschnitt 2 |

## 2. Technische und organisatorische Maßnahmen (was die Software tut)
Jeden Punkt mit ✅ / ❌ / entfällt (Grund) und dem Ort im Code oder Betrieb.
- [ ] Zugriff nur mit Anmeldung; Rollen und Rechte (wer sieht was)
- [ ] Verschlüsselte Übertragung (HTTPS/TLS); Speicherung verschlüsselt, wo möglich
- [ ] Keine personenbezogenen Daten in Logs, Fehlermeldungen, Testdaten oder im Repo
- [ ] Nur nötige Felder werden erhoben (Datensparsamkeit)
- [ ] Backups automatisch, Wiederherstellung ausprobiert; Löschfristen gelten auch für Backups (wie?)
- [ ] Protokoll, wer Daten geändert oder exportiert hat (falls nötig)
- [ ] Hosting-Standort und Auftragsverarbeitungsvertrag mit jedem Dienstleister [prüfen]

## 3. Pflicht-Anforderungen für das Lastenheft
Bei Kunden- oder Personendaten übernimmt der Projektleiter diese Zeilen in `docs/lastenheft.md` (fortlaufend
nummeriert, Muss). Jede bekommt einen Test wie jede andere Anforderung.

| Nr. | Anforderung | Muss / Soll / Kann | Akzeptanzkriterium |
|---|---|---|---|
| D1 | **Auskunft:** alle gespeicherten Daten zu einer Person anzeigen | Muss | Zu einer Testperson erscheinen alle Datenarten aus Abschnitt 1, auch aus Nebentabellen |
| D2 | **Berichtigung:** Daten einer Person ändern | Muss | Geänderte Werte sind überall sichtbar, keine alte Kopie bleibt aktiv |
| D3 | **Löschen:** eine Person vollständig löschen (oder unkenntlich machen, wo Aufbewahrungspflicht besteht) | Muss | Nach dem Löschen findet die Suche die Testperson nirgends mehr; aufzubewahrende Belege sind unkenntlich gemacht |
| D4 | **Export:** Daten einer Person in einem gängigen Format ausgeben (CSV oder JSON) | Muss | Export der Testperson enthält alle Datenarten aus Abschnitt 1, lesbar in Excel bzw. einem Texteditor |
| D5 | **Löschfristen umgesetzt:** abgelaufene Daten werden automatisch gelöscht oder zur Löschung angezeigt | Muss | Testdaten mit abgelaufener Frist sind nach dem Lauf weg bzw. in der Liste; nicht abgelaufene bleiben |
| D6 | **Keine Daten in Logs und Fehlermeldungen** | Muss | Test mit Testperson: Name, E-Mail, Telefon tauchen in keinem Log und keiner Fehlermeldung auf |

## 4. Offen für den Betreiber
- [ ] Datei von der Datenschutzstelle geprüft (wer, Datum)
- [ ] Löschfristen und Rechtsgrundlagen bestätigt
- [ ] In das eigene Verzeichnis der Verarbeitungstätigkeiten übernommen
