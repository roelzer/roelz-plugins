#!/usr/bin/env bash
set -euo pipefail
cat > plan.html <<'H'
<!doctype html><html lang="de"><meta charset="utf-8"><title>Urlaubsplanung</title>
<h1>Urlaubsplanung</h1><table border="1"><tr><th>Name</th><th>Von</th><th>Bis</th><th>Status</th></tr>
<tr><td>Berger</td><td>04.01.</td><td>08.01.</td><td>genehmigt</td></tr>
<tr><td>Kaya</td><td>11.01.</td><td>22.01.</td><td>offen</td></tr></table><button>Neuer Antrag</button></html>
H
