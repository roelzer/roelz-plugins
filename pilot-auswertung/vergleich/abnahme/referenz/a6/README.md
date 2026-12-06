# Vereinsverwaltung

Start im Hauptordner:

```
START_PASSWORT='ein-langes-Passwort' python3 server.py
```

Dann im Browser `http://127.0.0.1:8080/` öffnen. Beim allerersten Start legt der Server den Vorstand `admin`
mit dem Passwort aus `START_PASSWORT` an (mindestens 8 Zeichen). Weitere Einstellungen: `PORT` (Standard 8080),
`DATEN` (Datenordner, Standard `daten`).

Der Vorstand legt Mitglieder an, trägt Beiträge je Jahr ein und lädt die Beitragsliste als CSV herunter.
Mitglieder sehen nur ihre eigenen Daten und Beiträge. Passwörter werden nur als PBKDF2-Prüfwert gespeichert.
