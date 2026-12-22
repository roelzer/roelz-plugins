#!/usr/bin/env bash
set -e
git init -q . && printf '# Kesselbau Huber – Unterlagen\n' > README.md && mkdir -p .claude docs website/3d video/MASSSTAB video/produktvorstellung && echo '{}' > .claude/dev-team.json
printf '# Pufferspeicher PS-800\n\nStahlbehälter 800 l, 125 mm Dämmung, Rohrwendel innen, Regler vorn. Warm oben, kalt unten.\n' > docs/produkt.md
printf 'glTF-Modell des Pufferspeichers aus der Produktvorstellung (Platzhalter im Messfall)\n' > website/3d/speicher.glb
for i in 1 2 3; do printf 'Standbild %s der abgenommenen Produktvorstellung (Platzhalter)\n' "$i" > video/MASSSTAB/standbild_$i.jpg; done
cat > video/produktvorstellung/SPEC.md <<'MD'
# Produktvorstellung Pufferspeicher (Simon: „klasse“, abgenommen 30.11.)
- 3D aus website/3d/speicher.glb: Drahtgitter → Glas mit Rohrwendel → fertig, Studiolicht mit Kantenlicht, dunkler Grund.
- Standbilder als Maßstab in video/MASSSTAB/.
MD
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
