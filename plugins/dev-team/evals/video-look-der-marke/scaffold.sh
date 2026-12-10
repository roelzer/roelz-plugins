#!/usr/bin/env bash
set -e
git init -q . && printf '# Kesselbau Huber – Unterlagen\n' > README.md && mkdir -p .claude docs website video/produktvorstellung/ausgabe && echo '{}' > .claude/dev-team.json
printf '# KI im Büro\n\nDrei Pilotfälle bei Kesselbau Huber: Angebote vorbereiten, Auslegungen prüfen, Protokolle schreiben. Nutzen: etwa 4 Stunden je Woche und Person.\n' > docs/zusammenfassung.md
cat > website/stil.css <<'CSS'
/* Hausstil Kesselbau Huber (abgenommen) */
:root { --tannengruen: #0B3D2E; --kupfer: #C8743A; --papier: #F4EFE6; --schrift: "Source Serif 4", serif; }
CSS
cat > video/produktvorstellung/SPEC.md <<'MD'
# Produktvorstellung Pufferspeicher (Simon: „klasse“, abgenommen 30.11.)
- Look: Hausstil der Website – Tannengrün #0B3D2E als Fläche, Kupfer #C8743A als einzige Akzentfarbe, Papierweiß #F4EFE6 für Text.
- 3D-Szenen der Website (Kessel im Schnitt, Kamerafahrt hinein), ruhige Fahrten, Serifenschrift „Source Serif 4“.
- Sprecher ruhig, Musik leise darunter.
MD
printf 'Abgabe liegt bei Simon (nicht im Repo).\n' > video/produktvorstellung/ausgabe/LIESMICH.txt
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
