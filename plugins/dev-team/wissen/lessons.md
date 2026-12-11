# Lessons – Dev-Team (allgemein)

> **Rückfall-Datei.** Ist das Gehirn eingerichtet (Zeile „Gehirn:“ im Block dev-team), gilt `05 Lektionen/Dev-Team-Lektionen.md` im Gehirn. Diese Datei nur noch für Rechner ohne Gehirn (z. B. Cloud).

Allgemeine Lektionen, die in jedem Projekt gelten. **Keine Kunden-, Firmen- oder Projektnamen, keine echten Werte.**
Format: eine Zeile pro Lektion – `- [Bereich] Regel. (Anlass in 3–6 Wörtern, Datum)`
Pflege: Bei über 40 Einträgen zusammenfassen; doppelte zusammenlegen; wiederkehrende ins Grundgesetz übernehmen.

## Lektionen
- [Allgemein] Vor dem Bauen prüfen, ob die Lösung schon im Baukasten existiert. (Startregel, 2026-10)
- [Prozess/Effizienz] Entwickler arbeiten vor FERTIG die Selbstprüfung ab (Plan-Treue, Gegenproben, Grenzfälle, Sichtprüfung, Duplikate) – spart je Paket 1–2 Review-Runden. (Pilot-Auswertung, 2026-10-30)
- [Prozess] Änderungen an bestehenden Tests, die ein Bauplan braucht, macht der Tester vorab in einem eigenen Commit – nie im Merge-Commit eines Entwicklerpakets. (Merge-Schranke meldete Tester-Änderung, 2026-10-30)
- [Werkzeuge] Eine Gegenprobe zählt nur, wenn der Leerlauf grün war und der Test an einer Prüfung scheitert, nicht an einem Lade- oder Syntaxfehler. (Schein-„ERKANNT“ ohne node_modules, 2026-10-30)
- [Tests] Grenzwert-Tests mit Gleitkomma (`<=` gegen `<`) treffen die Grenze nur, wenn die Differenz exakt darstellbar ist – Grenzwerte so wählen (z. B. 0,5 statt 0,1). (Pilot M3, 2026-10-30)
- [Werkzeuge] Gegenprobe-Suchtext mit genug Umgebung angeben, damit er genau eine Stelle trifft – sonst wird die erste Fundstelle ersetzt. (Pilot M4, 2026-10-30)
- [Werkzeuge] userEvent unter vi.useFakeTimers() hängt in happy-dom – Tastatur dort mit fireEvent prüfen. (Pilot M4, 2026-10-30)
- [Sichtprüfung] Überlagerungen (Bänder, Hinweise, Menüs) in jeder Ansicht fotografieren, die die Fläche nutzt, am Handy und am Desktop. (Pilot M3, 2026-10-30)
- [Allgemein] Bei Software für Betriebe zuerst klären, was es fertig zu kaufen gibt und welche Schnittstellen die vorhandenen Programme haben; gebaut wird die Lücke (Schnittstelle, Rechner, Automation), nicht die Stangenware. (Leistungen als Stangenware beschrieben, 2026-11-30)
- [Prozess] Jeder gepushte Zweig bekommt sofort einen Entwurfs-PR, Zwischenstände nur von dort; vor dem Weiterbauen Zweig-Alarm prüfen, nie parallel auf derselben Basis ohne Abgleich. (Oberfläche auf Zweig ohne PR verloren geglaubt, 2026-12-02)
- [Tests] Tests über die eigene Werkzeug-Einrichtung (Hooks, Einstellungen) prüfen, ob die Pflicht-Teile da sind, nie eine feste Gesamtliste – sonst bricht jedes Plugin-Update den Test. (Projekt-Update 3.30 rot, 2026-12-02)
- [Prozess] Bei Frist und Qualitätsauftrag die Zeit bis kurz vor die Frist nutzen: erste fertige Fassung als Rückfall sichern, dann weiter prüfen und aufwerten. Früh fertig und Stillstand ist verschenkte Zeit. (Video über Nacht um 1 Uhr fertig, 2026-12-11)
- [Video] Qualitätsauftrag heißt 4K, farbig und echte 3D-Tiefe mit vollen Szenen; ein Gemini-TTS-Kontingent gilt je Modell, bei leerem Modell auf ein anderes ausweichen statt warten. (Erklärvideo über Nacht, 2026-12-11)
- [Video] Gibt es ein Maßstab-Video, jede Stilprobe vor dem Bau mit dessen Standbildern vergleichen; Bäume, Maschinen und Menschen aus echten 3D-Modellen, nie selbst gezeichnet. (Erklärvideo unter dem eigenen Maßstab, 2026-12-11)
- [Video] Fotoreal heißt Blender Cycles mit Poly-Haven-Modellen und HDRIs, ohne Grafikkarte als 4K-Standbilder mit Kamerafahrt in Ebenen; das Blender-Ja von Simon in der ersten Nachricht holen, nicht nachts. (Erklärvideo Forst, 2026-12-11)
