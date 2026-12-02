# Vorschau: Simon klickt durch, ohne etwas herunterzuladen

Simon, 02.12.2026: „In der Schlussprüfung kann ich's ja schon mal anschauen und durchklicken, da ändert sich im Frontend meistens nicht mehr viel. Und wenn es später nur lokal laufen soll, muss ich immer alles herunterladen und neu runterladen, wenn es eine kleine Änderung gab – da hätte ich gern eine Vorschau.“

## Wann Simon Bescheid bekommt
- **Phase im Stand-Kasten** (`docs/STATUS.md`, Zeile `> **Jetzt:** …`): `**Phase:** Entwurf | Bauen | Fertigstellung | Schlussprüfung | Auf main` und `**Vorschau:** <Link>`. Die Team-Tafel zeigt daraus die Phasen-Leiste und den Knopf „Jetzt ansehen“.
- **Schlussprüfung = Oberfläche steht.** Sobald die Prüfer der letzten Runde laufen, bekommt Simon sofort den Vorschau-Link mit einem Satz („Kannst schon durchklicken, es wird nur noch geprüft“) – nicht erst nach dem Merge. Was er dabei findet, ist ein Befund wie jeder andere.

## Web (Cloudflare Workers / Pages)
- Jeder Arbeitszweig hat eine Vorschau-Adresse, die nicht live ist: Workers `npx wrangler versions upload` (gibt eine Vorschau-URL aus, die Deploy-Sperre lässt das durch, weil nichts live geht), bei Git-verbundenen Projekten die Vorschau-Builds des Hosters je Zweig.
- Die Adresse steht im Stand-Kasten und im Pull Request.

## Lokale Programme (laufen nur auf Simons Rechner)
**Am schnellsten: Vorschau im Browser-Fenster der Claude-App.** Läuft die Sitzung auf Simons Laptop (Claude-App oder Claude Code im Projektordner), startet der Projektleiter den Arbeitszweig selbst auf `localhost` (eigener Port, Kopie der Daten, nie der installierte Ordner) und öffnet ihn im eingebauten Browser der Claude-App (`preview_start` mit der localhost-Adresse). Simon klickt direkt neben dem Chat durch, Claude sieht dasselbe und kann mitklicken. Kein ZIP, kein Kopieren. Cloud-Sitzungen können das nicht (ihr localhost liegt im Rechenzentrum, nicht bei Simon) – dort gelten die Punkte unten.

Gehört zum Grundgerüst jedes lokalen Programms, nicht erst „später“:
1. **Selbst-Update beim Start.** Das Startskript prüft vor dem Start, ob auf `main` ein neuerer Stand mit grüner Online-Prüfung liegt. Wenn ja: herunterladen in einen neuen Ordner, alten Stand sichern, umschalten; Daten, Einstellungen und Sicherungen bleiben unberührt. Schlägt etwas fehl, startet der alte Stand. Simon lädt nie mehr von Hand herunter.
2. **Vorschau-Start.** `vorschau` (z. B. `vorschau.bat`) holt den Stand eines offenen Pull Requests (neuester, oder Nummer angeben) in einen eigenen Vorschau-Ordner und startet ihn **mit einer Kopie der Daten** auf einem anderen Port, deutlich als „VORSCHAU“ markiert. Die echten Daten werden nie beschrieben. Schließen = Vorschau weg.
3. **Zugang zu GitHub** über die vorhandene Anmeldung (`gh auth`), nie ein Schlüssel im Programmordner.
4. Tests für beides: Update mit fehlerhaftem Download (alter Stand startet), Vorschau schreibt nicht in die echte Datenbank.

## Reine Oberflächen-Vorschau
Für „wie sieht es aus, wie klickt es sich“ reicht oft eine Vorschau mit Beispieldaten als Seite (Artifact oder Vorschau-Adresse) – sofort, ohne Installation. Echte Daten nie hineinkopieren.
