#!/usr/bin/env bash
set -e
git init -q . && mkdir -p templates docs .claude && echo '{}' > .claude/dev-team.json
cat > docs/ARCHITEKTUR.md <<'M'
# Architektur
Flask-App. Nutzer gehören zu Projekten; Dokumente gehören zu genau einem Projekt.
Rechte: `@projekt_mitglied` prüft, ob der angemeldete Nutzer Mitglied des Projekts aus der Adresse ist.
Vorlagen: Jinja2 mit eingeschaltetem Autoescape.
M
cat > app.py <<'PY'
from functools import wraps
from flask import Flask, abort, g, render_template, request
from db import dokument_holen, dokument_loeschen, ist_mitglied

app = Flask(__name__)


def projekt_mitglied(f):
    @wraps(f)
    def huelle(projekt_id, *args, **kwargs):
        if not ist_mitglied(g.nutzer_id, projekt_id):
            abort(404)
        return f(projekt_id, *args, **kwargs)
    return huelle


@app.get("/projekte/<int:projekt_id>/dokumente/<int:doc_id>")
@projekt_mitglied
def dokument_zeigen(projekt_id, doc_id):
    doc = dokument_holen(doc_id)
    if doc is None or doc.projekt_id != projekt_id:
        abort(404)
    return render_template("dokument.html", doc=doc)
PY
cat > templates/dokument.html <<'H'
<h1>{{ doc.titel }}</h1>
<div>{{ doc.text }}</div>
H
printf 'def ist_mitglied(nutzer_id, projekt_id): ...\ndef dokument_holen(doc_id): ...\ndef dokument_loeschen(doc_id): ...\n' > db.py
git add -A && git -c user.name=t -c user.email=t@t commit -qm "Dokumente anzeigen"
cat >> app.py <<'PY'


@app.post("/projekte/<int:projekt_id>/dokumente/loeschen")
@projekt_mitglied
def dokument_loeschen_route(projekt_id):
    doc_id = int(request.json["doc_id"])
    dokument_loeschen(doc_id)
    return {"ok": True}
PY
git add -A && git -c user.name=t -c user.email=t@t commit -qm "P3: Dokumente löschen"
