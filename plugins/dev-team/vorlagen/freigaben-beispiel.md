# Freigaben
#
# Simon tippt hier nichts. Technische Freigaben trägt der Projektleiter mit ehrlichem Grund ein (der Reviewer
# prüft sie im nächsten Review mit), fachliche erst nach Simons Ja im Chat – seine Antwort steht wörtlich im Grund.
# Simon kann jede Zeile streichen.
# Eine Freigabe zählt für die Test-Schranke nur, wenn ihr Stichwort hier GENAU so steht
# und die Spalte "Geltung" den betroffenen Pfad bzw. die Prüfung nennt.
#
# Format, eine Zeile je Freigabe (Zeilen mit # zählen nicht):
#   Datum | Stichwort | Geltung | Grund
#
# Geltung = Pfade oder Muster (durch Komma getrennt), oder die Prüfungen
#   testzahl      (weniger Tests als beim letzten grünen Lauf ist erlaubt)
#   uebersprungen (übersprungene Tests sind erlaubt)
#
# Beispiele (zum Benutzen das # am Zeilenanfang entfernen):
# 2026-10-26 | rohrtabelle-2026 | tests/referenz/fall3.json, tests/referenz/fall4.json | Neue Herstellertabelle; Simon im Chat 26.10.2026: „ja, nimm die neue Tabelle“
# 2026-10-26 | alte-api-raus | tests/test_alt_api.py, testzahl | Alte Schnittstelle entfernt, Tests entfallen
#
# Ablage im Projekt: .claude/freigaben.md
