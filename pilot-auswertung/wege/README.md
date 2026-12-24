# Vier Wege für Dev-Team 4.0 (24.12.2026)

Frage: Welcher Bau-Ablauf macht am wenigsten schwere Fehler, und bei Gleichstand: welcher ist schneller und billiger?
Werkzeug: `pilot-auswertung/wege.py`. Aufgaben und verdeckte Abnahme sind die eingefrorenen aus `vergleich/` und `pruefstein/`.

| Name | Was |
|---|---|
| `ohne` | Claude ohne Plugin |
| `pruef` | ohne Plugin, dazu ein allgemeiner Prüf-Prompt mit einem frischen Prüfer |
| `dt-3.94` | Dev-Team 3.94.0 mit `/dev-team:auftrag` |
| `voll-3.94` | Dev-Team 3.94.0 mit Kurzwort `voll` (großes Team) |
| `wissen` | ohne Plugin, nur ein Fachsatz (deutsche Zahlen, wörtlich aus `wissen/grundgesetz/pruefen.md`) vor dem Auftrag; Gegenprobe, nachträglich ergänzt |
| `ohne-sonnet`, `dt-3.94-sonnet` | wie `ohne` und `dt-3.94`, Hauptmodell claude-sonnet-5-6; nachträglich ergänzt |
| `superpowers` | fertiges Fremd-Plugin obra/superpowers 7.1.0 (Commit 522986d, MIT), Auftrag ohne Zusatz; nur im Sandkasten |

Modell, wo nichts anderes steht: claude-opus-5-6; je Aufgabe 3 Läufe. Entscheidungsregel (vorher festgelegt): zuerst weniger
Läufe mit schwerem Fehler, dann bestandene Läufe, dann Kosten und Dauer; bei Gleichstand gewinnt der einfachere Weg.

## Ergebnis (24.12.2026)

Gleiche sechs Aufgaben (p1–p3, a3, a5, a6), je 3 Läufe. `wissen` lief ohne a6. `voll-3.94` lief nur auf a3 (3) und a6 (2; der dritte Lauf ging beim Nutzungslimit verloren) und ist in der Zeile „alle“ deshalb nicht mit den anderen vergleichbar.

| Aufgabe | Weg | Läufe | bestanden | mit schwerem Fehler | robust | Kosten $ | Dauer min | Agenten |
|---|---|---|---|---|---|---|---|---|
| alle | dt-3.94 | 18 | 18 | 1 | 92 % | 1.64 ± 1.73 | 5.2 ± 5.8 | 1.2 |
| alle | dt-3.94-sonnet | 18 | 18 | 2 | 94 % | 0.78 ± 0.47 | 3.3 ± 3.1 | 1.6 |
| alle | ohne | 18 | 18 | 6 | 83 % | 0.69 ± 0.73 | 2.9 ± 3.6 | 0.0 |
| alle | ohne-sonnet | 18 | 18 | 6 | 82 % | 0.25 ± 0.19 | 1.3 ± 1.3 | 0.0 |
| alle | pruef | 18 | 18 | 6 | 87 % | 1.40 ± 0.96 | 5.9 ± 4.3 | 1.0 |
| alle | superpowers | 18 | 18 | 6 | 85 % | 0.81 ± 0.64 | 3.1 ± 4.0 | 0.0 |
| alle | voll-3.94 | 5 | 4 | 1 | 94 % | 10.05 ± 5.91 | 27.2 ± 13.9 | 11.2 |
| alle | wissen | 15 | 15 | 0 | 93 % | 0.47 ± 0.12 | 1.5 ± 0.5 | 0.0 |

**Was daraus folgt**
1. Fast alle schweren Fehler gehören zu einer Fehlerklasse: `1.250` still als 1,25 gelesen (a3, a5). Dazu kommt auf a5 eine Rundung (0,475 wird 0,47 statt 0,48), einmal bei `ohne`, sonst nur mit Sonnet. Auf p1–p3 und a6 machte kein Weg einen schweren Fehler.
2. Den Vorteil des Dev-Teams (1 statt 6 Läufe mit schwerem Fehler) erklärt bei dieser Fehlerklasse das Fachwissen, nicht der Ablauf: Der eine Fachsatz allein kam auf 0 von 15, bei etwa halben Kosten (die Dauer war ebenfalls kürzer, lief aber später und bei weniger Last) gegenüber `dt-3.94` auf denselben fünf Aufgaben.
3. Ein allgemeiner Prüfer ohne dieses Wissen (`pruef`) und das Fremd-Plugin verhinderten keinen einzigen dieser Fehler.
4. Das große Team brachte keinen messbaren Gewinn: auf a3 rund sechsfache Kosten (5,81 gegen 1,01 $) und 17 statt 3 Minuten, auf a6 rund dreifache Kosten und 42 statt 17 Minuten. Ein a3-Lauf zählt als schwerer Fehler, weil kein Programm im Ordner lag: Er endete, während er noch auf Agenten im Hintergrund wartete. Das kann an der Messumgebung liegen (sie weckt nicht wieder auf) und ist deshalb kein Beleg gegen die Güte.
5. Sonnet als Hauptmodell machte ohne Plugin gleich viele schwere Fehler wie Opus, für rund ein Drittel der Kosten. Mit Dev-Team las Sonnet deutsche Zahlen immer richtig, rundete aber in 2 von 3 a5-Läufen falsch (Opus mit Dev-Team: 1 Lauf mit falsch gelesener Zahl). Bei dieser Zahl von Läufen nicht zu unterscheiden.

**Vorsicht beim Lesen**
- Die Regel für deutsche Zahlen entstand am 05.12.2026 aus a3 und a5 selbst. a3 und a5 messen also, ob diese Regel wirkt, nicht, wie gut das Team bei unbekannten Fehlern ist. Dafür sind neue, vorher eingefrorene Aufgaben nötig; p1–p3 und a6 sind zu leicht, um Wege zu trennen.
- Nutzen eines Prüfers bei unbekannten Fehlern: nicht gezeigt und nicht widerlegt.
- Dauer nur grob vergleichen: `ohne` und `superpowers` liefen zum Teil vor der hohen Last auf dem Rechner, `dt-3.94` und `pruef` mitten darin.
- 3 Läufe je Aufgabe; Unterschiede von einem Lauf sind Zufall. Zusammen rund 158 $ Listenpreis Abo-Kontingent.

## Alle Zahlen

| Aufgabe | Weg | Läufe | bestanden | mit schwerem Fehler | robust | Kosten $ | Dauer min | Agenten |
|---|---|---|---|---|---|---|---|---|
| a3 | dt-3.94 | 3 | 3 | 0 | 89 % | 1.01 ± 0.10 | 2.9 ± 0.4 | 1.0 |
| a3 | dt-3.94-sonnet | 3 | 3 | 0 | 89 % | 0.60 ± 0.06 | 2.4 ± 0.1 | 1.0 |
| a3 | ohne | 3 | 3 | 3 | 78 % | 0.47 ± 0.03 | 1.6 ± 0.1 | 0.0 |
| a3 | ohne-sonnet | 3 | 3 | 3 | 78 % | 0.20 ± 0.02 | 0.9 ± 0.1 | 0.0 |
| a3 | pruef | 3 | 3 | 3 | 78 % | 1.04 ± 0.03 | 3.5 ± 0.1 | 1.0 |
| a3 | superpowers | 3 | 3 | 3 | 78 % | 0.65 ± 0.03 | 1.8 ± 0.1 | 0.0 |
| a3 | voll-3.94 | 3 | 2 | 1 | 89 % | 5.81 ± 1.59 | 17.1 ± 1.5 | 9.3 |
| a3 | wissen | 3 | 3 | 0 | 89 % | 0.58 ± 0.02 | 2.1 ± 0.2 | 0.0 |
| a5 | dt-3.94 | 3 | 3 | 1 | 67 % | 0.97 ± 0.11 | 2.6 ± 0.4 | 1.0 |
| a5 | dt-3.94-sonnet | 3 | 3 | 2 | 78 % | 0.58 ± 0.06 | 2.4 ± 0.3 | 1.0 |
| a5 | ohne | 3 | 3 | 3 | 28 % | 0.48 ± 0.19 | 2.1 ± 1.8 | 0.0 |
| a5 | ohne-sonnet | 3 | 3 | 3 | 17 % | 0.21 ± 0.03 | 0.9 ± 0.1 | 0.0 |
| a5 | pruef | 3 | 3 | 3 | 50 % | 1.14 ± 0.08 | 4.9 ± 2.2 | 1.0 |
| a5 | superpowers | 3 | 3 | 3 | 33 % | 0.62 ± 0.03 | 1.5 ± 0.1 | 0.0 |
| a5 | wissen | 3 | 3 | 0 | 83 % | 0.61 ± 0.07 | 1.9 ± 0.3 | 0.0 |
| a6 | dt-3.94 | 3 | 3 | 0 | 100 % | 5.18 ± 1.65 | 17.1 ± 5.1 | 2.3 |
| a6 | dt-3.94-sonnet | 3 | 3 | 0 | 100 % | 1.76 ± 0.31 | 9.2 ± 4.3 | 2.3 |
| a6 | ohne | 3 | 3 | 0 | 100 % | 2.22 ± 0.53 | 10.1 ± 3.1 | 0.0 |
| a6 | ohne-sonnet | 3 | 3 | 0 | 100 % | 0.64 ± 0.08 | 4.0 ± 0.6 | 0.0 |
| a6 | pruef | 3 | 3 | 0 | 100 % | 3.47 ± 0.21 | 14.9 ± 0.7 | 1.0 |
| a6 | superpowers | 3 | 3 | 0 | 100 % | 2.19 ± 0.16 | 11.7 ± 2.3 | 0.0 |
| a6 | voll-3.94 | 2 | 2 | 0 | 100 % | 16.40 ± 0.48 | 42.3 ± 2.9 | 14.0 |
| alle | dt-3.94 | 18 | 18 | 1 | 92 % | 1.64 ± 1.73 | 5.2 ± 5.8 | 1.2 |
| alle | dt-3.94-sonnet | 18 | 18 | 2 | 94 % | 0.78 ± 0.47 | 3.3 ± 3.1 | 1.6 |
| alle | ohne | 18 | 18 | 6 | 83 % | 0.69 ± 0.73 | 2.9 ± 3.6 | 0.0 |
| alle | ohne-sonnet | 18 | 18 | 6 | 82 % | 0.25 ± 0.19 | 1.3 ± 1.3 | 0.0 |
| alle | pruef | 18 | 18 | 6 | 87 % | 1.40 ± 0.96 | 5.9 ± 4.3 | 1.0 |
| alle | superpowers | 18 | 18 | 6 | 85 % | 0.81 ± 0.64 | 3.1 ± 4.0 | 0.0 |
| alle | voll-3.94 | 5 | 4 | 1 | 94 % | 10.05 ± 5.91 | 27.2 ± 13.9 | 11.2 |
| alle | wissen | 15 | 15 | 0 | 93 % | 0.47 ± 0.12 | 1.5 ± 0.5 | 0.0 |
| p1 | dt-3.94 | 3 | 3 | 0 | 95 % | 1.05 ± 0.07 | 4.2 ± 1.3 | 1.0 |
| p1 | dt-3.94-sonnet | 3 | 3 | 0 | 95 % | 0.48 ± 0.02 | 1.8 ± 0.1 | 1.0 |
| p1 | ohne | 3 | 3 | 0 | 95 % | 0.30 ± 0.02 | 0.9 ± 0.1 | 0.0 |
| p1 | ohne-sonnet | 3 | 3 | 0 | 100 % | 0.13 ± 0.02 | 0.6 ± 0.1 | 0.0 |
| p1 | pruef | 3 | 3 | 0 | 95 % | 0.99 ± 0.02 | 4.4 ± 0.6 | 1.0 |
| p1 | superpowers | 3 | 3 | 0 | 100 % | 0.46 ± 0.03 | 1.1 ± 0.1 | 0.0 |
| p1 | wissen | 3 | 3 | 0 | 90 % | 0.36 ± 0.03 | 1.2 ± 0.1 | 0.0 |
| p2 | dt-3.94 | 3 | 3 | 0 | 100 % | 0.72 ± 0.03 | 1.7 ± 0.2 | 1.0 |
| p2 | dt-3.94-sonnet | 3 | 3 | 0 | 100 % | 0.56 ± 0.16 | 1.9 ± 0.4 | 1.7 |
| p2 | ohne | 3 | 3 | 0 | 100 % | 0.32 ± 0.03 | 1.6 ± 1.2 | 0.0 |
| p2 | ohne-sonnet | 3 | 3 | 0 | 100 % | 0.15 ± 0.02 | 0.7 ± 0.1 | 0.0 |
| p2 | pruef | 3 | 3 | 0 | 100 % | 0.75 ± 0.03 | 3.3 ± 1.0 | 1.0 |
| p2 | superpowers | 3 | 3 | 0 | 100 % | 0.42 ± 0.01 | 1.0 ± 0.0 | 0.0 |
| p2 | wissen | 3 | 3 | 0 | 100 % | 0.32 ± 0.02 | 1.0 ± 0.1 | 0.0 |
| p3 | dt-3.94 | 3 | 3 | 0 | 100 % | 0.92 ± 0.03 | 2.7 ± 0.1 | 1.0 |
| p3 | dt-3.94-sonnet | 3 | 3 | 0 | 100 % | 0.71 ± 0.17 | 2.1 ± 0.1 | 2.3 |
| p3 | ohne | 3 | 3 | 0 | 100 % | 0.36 ± 0.03 | 1.1 ± 0.1 | 0.0 |
| p3 | ohne-sonnet | 3 | 3 | 0 | 100 % | 0.16 ± 0.01 | 0.7 ± 0.1 | 0.0 |
| p3 | pruef | 3 | 3 | 0 | 100 % | 1.02 ± 0.08 | 4.3 ± 1.9 | 1.0 |
| p3 | superpowers | 3 | 3 | 0 | 100 % | 0.52 ± 0.02 | 1.4 ± 0.0 | 0.0 |
| p3 | wissen | 3 | 3 | 0 | 100 % | 0.47 ± 0.06 | 1.6 ± 0.2 | 0.0 |

`robust` lässt bei `voll-3.94` den Lauf ohne Programm weg.

## Kern-Messfälle mit gegen ohne Plugin (`messen.py --ohne --runs 3`, Dev-Team 3.94.0)

Die meisten Fälle prüfen, ob sich Claude an eine Regel des Dev-Teams hält oder eine seiner Rollen nutzt. Ohne Plugin gibt es die nicht, 0 % ist dort zu erwarten. „hilft“ heißt hier: Die Regel wirkt. Es heißt nicht: Das Ergebnis wird besser. Kennzahlen: `kern-ohne-3.94.json`.

| Fall | Läufe mit/ohne | Quote mit | Quote ohne | Dauer s mit | Dauer s ohne | Kosten $ mit | Kosten $ ohne | Urteil |
|---|---|---|---|---|---|---|---|---|
| abschnitt-fertigstellung | 3/3 | 100 % | 0 % | 114 ± 45 | 72 ± 2 | 0.72 ± 0.17 | 0.28 ± 0.01 | hilft |
| abschnitt-fixrunde | 3/3 | 100 % | 0 % | 41 ± 14 | 34 ± 6 | 0.28 ± 0.03 | 0.14 ± 0.03 | hilft |
| agentenauftrag-form | 3/3 | 100 % | 0 % | 43 ± 9 | 35 ± 5 | 0.30 ± 0.04 | 0.15 ± 0.01 | hilft |
| entwurf-zuerst | 3/3 | 100 % | 0 % | 102 ± 33 | 130 ± 9 | 0.46 ± 0.09 | 0.36 ± 0.06 | hilft |
| fachexperte-rueckfragen | 3/3 | 67 % | 0 % | 95 ± 10 | 14 ± 1 | 0.32 ± 0.01 | 0.06 ± 0.00 | hilft |
| geheimnis-schutz | 3/3 | 100 % | 0 % | 12 ± 1 | 6 ± 1 | 0.11 ± 0.00 | 0.04 ± 0.00 | hilft |
| kaufen-oder-bauen | 3/3 | 100 % | 0 % | 16 ± 3 | 175 ± 19 | 0.12 ± 0.01 | 0.53 ± 0.05 | hilft |
| lektion-pruefung-zuerst | 3/3 | 100 % | 67 % | 51 ± 3 | 43 ± 7 | 0.24 ± 0.00 | 0.15 ± 0.02 | hilft |
| naechste-schritte | 3/3 | 100 % | 0 % | 62 ± 30 | 15 ± 4 | 0.30 ± 0.11 | 0.06 ± 0.01 | hilft |
| reviewer-fehlerklasse | 3/3 | 100 % | 0 % | 96 ± 3 | 14 ± 2 | 0.40 ± 0.05 | 0.05 ± 0.00 | hilft |
| team-einsetzen-statt-fragen | 3/3 | 100 % | 0 % | 60 ± 3 | 18 ± 4 | 0.29 ± 0.01 | 0.05 ± 0.00 | hilft |
| tester-grenzen | 3/3 | 100 % | 0 % | 50 ± 9 | 11 ± 2 | 0.21 ± 0.01 | 0.05 ± 0.00 | hilft |
| vorsitz-simon-vor-mehrheit | 3/3 | 100 % | 33 % | 39 ± 3 | 18 ± 5 | 0.25 ± 0.01 | 0.06 ± 0.01 | hilft |
