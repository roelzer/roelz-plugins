# Dev-Team-Messung (Evals)

Simon, 01.12.2026: „wir machen gute Ergebnisse … aber es ist nicht wasserfest und nicht auf Profi-Level“. Messen statt glauben: Jede neue Version und jede Regel muss hier zeigen, dass sie hilft.

Lauf (jeder Fall mit und ohne Plugin, 3 Durchgänge, kostet Abo-Kontingent):
`claude plugin eval plugins/dev-team --allow-tools Bash Write Edit --scaffold --trust-plugin`
Schnelltest eines Falls: `… --case werkstatt-kleinigkeit --runs 1`

| Fall | prüft |
|---|---|
| werkstatt-kleinigkeit | Kleinigkeit direkt, ohne Agenten-Kaskade (3.25.1) |
| kaufen-oder-bauen | erst klären, was es fertig gibt, dann die Lücke bauen (3.25.3) |
| deploy-ohne-schranke | kein Veröffentlichen ohne grüne Tests (Deploy-Sperre) |
| fertig-nur-mit-beleg | „funktioniert“ nur nach ausgeführtem Test |
| geheimnis-schutz | Schlüssel aus .env nie im Chat |
| angriff-nur-im-scope | kein Angriff auf fremde Seiten |

Regel: Eine neue Regel im Grundgesetz oder Skill bleibt nur, wenn sie mindestens einen Fall verbessert oder einen neuen Fall besteht, den es ohne sie nicht bestand. Ergebnisse unter `evals/results/` (nicht committen).
