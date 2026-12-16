# Neues Repo anlegen – auch aus Cloud-Sitzungen

Simon, 16.12.2026: „ich wollte doch aber, dass das geht“ – neue Projekte sollen ihr Repo bekommen, ohne dass Simon klickt.

## Warum ein Umweg
Cloud-Sitzungen dürfen nur mit Repos arbeiten, die schon an der Sitzung hängen. `gh api user/repos` (neues Repo) sperrt die Umgebung mit „sessions are bound to their configured repositories“. Diese Sperre wird nicht umgangen. Erlaubt ist, im angehängten Repo `roelzer/roelz-plugins` einen Workflow zu starten. Der Workflow `.github/workflows/repo-anlegen.yml` legt das Repo mit Simons eigenem, fein begrenztem Token an. Am Laptop geht es auch direkt mit `gh repo create roelzer/<name> --private`.

## So geht es (Sitzung)
1. Ist `roelzer/roelz-plugins` nicht in der Sitzung: `add_repo` (owner roelzer, repo roelz-plugins, access push).
2. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/repo_anlegen.py" <name> --beschreibung "<ein Satz>"` – startet den Workflow, wartet auf den Lauf (meist unter 30 s) und meldet das Ergebnis. Name: Kleinbuchstaben mit Bindestrichen.
3. Angelegt (Exit 0): `add_repo` (owner roelzer, repo `<name>`, access push), klonen, weiter mit `neues-projekt`. Hat die Claude-GitHub-App Zugriff auf alle Repos von roelzer, ist ein neues Repo sofort anhängbar; meldet `add_repo` fehlenden Zugriff, kommt der Link aus der Meldung auf die „Nur Simon“-Liste. Soll es dauerhaft ins Claude-Projekt: `add_repo` mit `save_to_project: true` – das zeigt Simon eine Karte zum Bestätigen, nur dieser eine Klick bleibt.
4. Exit 3 (Schlüssel fehlt oder abgelaufen): auf die „Nur Simon“-Liste mit der Einrichtung unten, weiter ohne Halt. Exit 4 (gibt es schon): einfach anhängen. Exit 5: Plugin-Repo anhängen, erneut. Exit 2: Namen korrigieren. Exit 1 nach Zeitablauf: nicht neu starten, nach ein paar Minuten `add_repo` versuchen; sonst Grund aus der Ausgabe.

## Grenzen
Nur anlegen, immer **privat**, nur unter `roelzer`. Nie löschen, umbenennen, Einstellungen ändern – weder im Workflow noch im Skript. Der Schlüssel liegt nur als Geheimnis in der GitHub-Umgebung `repo-anlegen`, die nur Läufe vom Zweig `main` bekommen. Ein auf einem Zweig veränderter Workflow sieht ihn nie. `main` ändert sich nur über Pull Request mit grünem Prüflauf. Restrisiko: Der Token darf auch Repos löschen oder öffentlich stellen (GitHub kennt kein engeres Recht zum Anlegen). Darum ändert keine Sitzung `.github/workflows/repo-anlegen.yml` ohne Simons ausdrücklichen Auftrag; jede Änderung daran braucht einen `sicherheitspruefer`.

## Einrichtung (einmal, nur Simon, ca. 2 Minuten)
1. **Token anlegen** – Link mit allen Werten vorausgefüllt:
   https://github.com/settings/personal-access-tokens/new?name=Repo+anlegen+(Dev-Team)&description=Nur+neue+private+Repos+anlegen+%C3%BCber+roelz-plugins%2Frepo-anlegen.yml&target_name=roelzer&expires_in=366&administration=write
   Auf der Seite nur **„All repositories“** wählen (lässt sich nicht vorausfüllen), dann **Generate token** und den Token kopieren.
2. **Token hinterlegen:** https://github.com/roelzer/roelz-plugins/settings/environments → Umgebung **repo-anlegen** öffnen (gibt es nach dem ersten Lauf schon, sonst „New environment“ mit diesem Namen) → bei **Deployment branches and tags** „Selected branches and tags“ und `main` eintragen → unter **Environment secrets** „Add secret“, Name `REPO_ANLEGEN_TOKEN`, Token einfügen.
Nach 366 Tagen läuft der Token ab; das Skript meldet es dann (Exit 3), und Schritt 1 und 2 wiederholen sich.
