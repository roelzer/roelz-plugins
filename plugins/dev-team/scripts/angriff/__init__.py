"""Bausteine der Scope-Sperre für den Angreifer (Einstieg und Aufrufe: scripts/angriff_scope.py).

listen            Werkzeuglisten, Optionen und Muster
rechner           Rechner einordnen (localhost, Docker-Netz, privat, Internet)
scope             Scope laden und prüfen, ein Ziel gegen den Scope prüfen
zerlegen          Shell-Befehl in Teile zerlegen
ziele             Ziele (Adressen, URLs) in Befehlen und Dateien finden
werkzeugpruefung  Optionen eines Netzwerkzeugs prüfen (Rate, Parallelität, Nutzlast)
analyse           Befehl vollständig prüfen (Schleifen, Schreibpfade, Unterbefehle)
hook              PreToolUse-Hook
funde             funde.json prüfen, Ende des Dauerangriffs
"""
