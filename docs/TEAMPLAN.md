# Teamplan

| Aufgabe | wer | warum |
|---|---|---|
| Planung, Entwurf | ich | kleine App ohne Server, ein Modul Logik + eine Oberfläche; Schnittstelle in `docs/SCHNITTSTELLE.md` |
| Tests vorab | `tester` (verdeckte Abnahmetests) | Kundendaten im Spiel (Untergrenze); Datenverlust und CSV-Fehler wären still |
| Bauen | ich | ein Strang, Parallelisierung spart hier nichts |
| Fertigstellung | `tester` härtet, `reviewer` gesamt, `designer` treue | Untergrenze Review; Oberfläche für Nicht-Techniker |
| Sicherheit | `sicherheitspruefer` | Kundendaten (Name, Adresse, Telefon), XSS über Nutzertexte, Formel-Einschleusung in CSV |
| Übergabe | ich (Bedienungsanleitung im README) | interner Pilot, kein echter Kunde |

**Untergrenzen in diesem Auftrag:** Review vor Übergabe · Kundendaten → verdeckte Abnahmetests + Sicherheitsprüfung + Übergabe-Unterlagen.

## Änderungen unterwegs
| Datum | was | warum |
|---|---|---|
| 04.12.2026 | `tester` vorab lief durch das Nutzungslimit unterbrochen, nach Reset fortgesetzt | Limit 13:40 UTC |
| 04.12.2026 | `reviewer` Nachprüfung ergänzt | Befunde „hoch“ im Gesamt-Review |

## Bilanz am Ende
(siehe Abschlussbericht in `docs/STATUS.md`)
