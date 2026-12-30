# Neues Repo anlegen – auch aus Cloud-Sitzungen

Simon, 16.12.2026: „ich wollte doch aber, dass das geht“ – neue Projekte sollen ihr Repo bekommen, ohne dass Simon klickt.

## Stand 29.12.2026: direkt, ohne Schlüssel
Cloud-Sitzungen dürfen private Repos inzwischen selbst anlegen (`gh api user/repos`), wenn Simon ein neues Repo will. Der frühere Umweg über den Workflow in `roelzer/roelz-plugins` ist nur noch Reserve: Er braucht einen Token, der nie eingetragen wurde, und endet ohne ihn rot samt Fehler-Mail an Simon.

## So geht es (Sitzung)
1. Nur wenn Simon das Repo will (Auftrag oder Ja auf „Eigenes Repo anlegen?“): `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/repo_anlegen.py" <name>`. Name: Kleinbuchstaben mit Bindestrichen. Das Repo ist privat und leer.
2. Exit 0: `add_repo` (owner roelzer, repo `<name>`, access push), dann den ersten Commit als `main` pushen (der erste Zweig wird der Hauptzweig) und weiter mit `neues-projekt`. Meldet `add_repo` fehlenden Zugriff, kommt der Link aus der Meldung auf die „Nur Simon“-Liste. Soll es dauerhaft ins Claude-Projekt: `add_repo` mit `save_to_project: true` – das zeigt Simon eine Karte zum Bestätigen.
3. Exit 4 (gibt es schon): einfach anhängen. Exit 2: Namen korrigieren. Exit 1: nicht blind neu starten, erst mit `add_repo` prüfen, ob es doch entstanden ist. Exit 5: kein Netz oder kein `gh`, später erneut.

## Klappt es nicht (Exit 3)
- „No linked GitHub account“ oder abgelehnte Anmeldung: Simon verbindet GitHub unter https://claude.ai/connect-github – auf die „Nur Simon“-Liste, weiter ohne Halt.
- Die Umgebung sperrt das Anlegen: Sperre nicht umgehen. Reserve ist `--ueber-workflow`, aber **nur, wenn Simon den Token eingetragen hat** (Einrichtung unten); `roelzer/roelz-plugins` muss dafür angehängt sein (`add_repo`, access push). Ohne Token nie starten.

## Grenzen
Nur anlegen, immer **privat**, nur unter `roelzer`. Nie löschen, umbenennen, Einstellungen ändern. Für die Reserve gilt: Der Schlüssel liegt nur als Geheimnis in der GitHub-Umgebung `repo-anlegen`, die nur Läufe vom Zweig `main` bekommen. Der Token dürfte auch Repos löschen oder öffentlich stellen (GitHub kennt kein engeres Recht zum Anlegen); darum ist der direkte Weg ohne Token auch der sicherere. Keine Sitzung ändert `.github/workflows/repo-anlegen.yml` ohne Simons ausdrücklichen Auftrag; jede Änderung daran braucht einen `sicherheitspruefer`.

## Einrichtung der Reserve (normalerweise nicht nötig; einmal, nur Simon, ca. 2 Minuten)
1. **Token anlegen** – Link mit allen Werten vorausgefüllt:
   https://github.com/settings/personal-access-tokens/new?name=Repo+anlegen+(Dev-Team)&description=Nur+neue+private+Repos+anlegen+%C3%BCber+roelz-plugins%2Frepo-anlegen.yml&target_name=roelzer&expires_in=366&administration=write
   Auf der Seite nur **„All repositories“** wählen (lässt sich nicht vorausfüllen), dann **Generate token** und den Token kopieren.
2. **Token hinterlegen:** https://github.com/roelzer/roelz-plugins/settings/environments → Umgebung **repo-anlegen** öffnen (gibt es nach dem ersten Lauf schon, sonst „New environment“ mit diesem Namen) → bei **Deployment branches and tags** „Selected branches and tags“ und `main` eintragen → unter **Environment secrets** „Add secret“, Name `REPO_ANLEGEN_TOKEN`, Token einfügen.
Nach 366 Tagen läuft der Token ab; das Skript meldet es dann (Exit 3), und Schritt 1 und 2 wiederholen sich.
