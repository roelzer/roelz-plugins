# Gestaltung – Auftragsbuch

Stand 04.12.2026, nach der ersten Treue-Prüfung (Designer). Einen Entwurf vor dem Bau gab es nicht (Autopilot, siehe E7 in `docs/ENTSCHEIDUNGEN.md`). Diese Datei hält fest, was ab jetzt gilt. Der Prüfbericht dazu: `docs/pruefberichte/designer-treue.md`.

## Richtung (gilt weiter, wird geschärft)
„Werkstatt“ nach E7: ruhiges Grau, **ein** Kupfer-Akzent, Hell und Dunkel. Bildschirmart: **Arbeiten** – schneller Überblick und gewohnte Bedienung gehen vor Ausdruck. Das Erkennungsmerkmal gehört in die Details (Auftragsnummer, Statuskante, Abrechnungsmoment), nicht ins Layout.

## Sperrliste (Standardlösungen, die gebaut wurden und ab jetzt nicht mehr vorkommen)
- Links im Browser-Standardblau mit Unterstrich (Kundenliste).
- Browser-Standard-Löschkreuz im Suchfeld (blaues „x“).
- Einblend-Animation bei jedem Neuzeichnen der ganzen Liste (flackert beim Tippen und bei jeder Statusänderung).
- Pillenform für Statusauswahl und Toasts als einzige Ausnahme vom Radius 8–10 px.
- Systemschrift ohne Begründung (`ui-sans-serif, system-ui …`).
- Warmes Off-White mit Tailwind-Orange (#f6f5f3 + #c2410c) ohne eigenes Merkmal – kommt dem KI-Muster „Creme mit Terrakotta“ nahe.
- Dialogknöpfe „Abbrechen“ / „Löschen“ ohne Gegenstand.
- Zustand nur über Farbe (überschrittener Termin nur rot).

## Feste Regeln aus der Prüfung
- Grautexte mindestens 4,5:1 (heller Modus `--text-3` nicht heller als #6f685f).
- Feldrahmen, Fokusring, Symbole mindestens 3:1 zum Hintergrund.
- Text auf Gefahr- und Akzentflächen mindestens 4,5:1 in **beiden** Modi.
- Am Handy jede Bedienfläche mindestens 44 px hoch (auch die Statusauswahl).
- Animiert wird nur, was sich geändert hat (neue Zeile, entfernte Zeile, geänderter Status) – nie die ganze Liste.
- Nichts verschiebt sich beim Tippen (Zähler „x von y“ hat festen Platz).
