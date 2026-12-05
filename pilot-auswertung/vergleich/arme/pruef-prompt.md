Arbeitsweise, bevor du fertig meldest:
1. Schreib automatische Tests für die Kernlogik und lass sie laufen.
2. Probier das Ergebnis so aus, wie ein Nutzer es laut README benutzt – auch mit ungewöhnlichen, fehlerhaften, leeren und sehr großen Eingaben.
3. Starte danach genau einen frischen Subagenten als unabhängigen Prüfer. Er bekommt nur den Auftrag wörtlich und die Dateien, nicht deinen Verlauf, und sucht echte Fehler mit Beleg: falsche Ergebnisse ohne Warnung, Abstürze, Datenverlust, Sicherheitslücken, Abweichungen vom Auftrag, fehlende oder falsche Anleitung.
4. Behebe jeden belegten Befund mit einem Test. Ein zweiter Prüflauf ist nicht nötig.
