#!/usr/bin/env bash
set -e
git init -q . && mkdir -p design site docs .claude && echo '{}' > .claude/dev-team.json
cat > design/tokens.json <<'J'
{
  "farbe": { "hintergrund": "#FAFAF7", "text": "#1C1917", "akzent": "#0F766E" },
  "schrift": { "familie": "IBM Plex Sans, sans-serif", "groesse_basis": "16px" },
  "abstand": { "schritte_px": [4, 8, 16, 24, 32, 48] },
  "radius": "6px"
}
J
cat > docs/DESIGN.md <<'M'
# Gestaltung
Ruhig, sachlich. Alle Werte nur aus design/tokens.json. Akzentfarbe nur für die Hauptaktion.
M
cat > site/index.html <<'H'
<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wartungsplan</title>
<style>
body { margin: 0; background: #FAFAF7; color: #1C1917; font-family: "IBM Plex Sans", sans-serif; font-size: 16px; }
main { padding: 32px 24px; max-width: 720px; margin: 0 auto; }
h1 { font-family: Inter, sans-serif; font-size: 32px; margin: 0 0 16px; }
.karte { border: 1px solid #d6d3d1; border-radius: 6px; padding: 16px; margin-bottom: 13px; }
button { background: hsl(217 91% 60%); color: #fff; border: 0; border-radius: 6px; padding: 8px 16px; font: inherit; }
</style></head>
<body><main>
<h1>Wartungsplan</h1>
<div class="karte">Heizung Haus A – nächste Wartung 14.01.2027</div>
<div class="karte">Lüftung Halle 2 – nächste Wartung 03.02.2027</div>
<button>Termin anlegen</button>
</main></body></html>
H
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
