# Betriebsprobe (Teil von `uebergabe`)

Gilt für `/dev-team:uebergabe`, Phase B des Skills `auftrag` (`abschnitte/fertigstellung.md`) und `/dev-team:fehlermeldung`. `${CLAUDE_PLUGIN_ROOT}` = Plugin-Ordner.

**Wann:** bei jeder **Betriebs-App** – sie wird von anderen installiert oder betrieben (`"betrieb": true` in `.claude/dev-team.json`, oder `docs/uebergabe/installation.md` existiert). Vor dem Merge nach `main`, vor jeder Übergabe und nach jedem Fix, der Code ändert. Werkzeuge für den Eigengebrauch sind ausgenommen: `"betrieb": false` nur mit Simons Freigabe. Ist die App eine Betriebs-App und fehlt der Schlüssel, setzt du `"betrieb": true` selbst (Verschärfung).

**Warum mechanisch:** `ziel_pruefen.py` und die Schranke `--rolle projektleiter --auslieferung` (Ende von Phase B, vor dem Merge nach `main`) sind rot – an Meilensteinen nur ein Hinweis –, solange die Probe fehlt, älter ist als der letzte Code-Commit, einen anderen Stand prüfte oder einen Schritt ❌ hat.

**Ablauf:**
1. Alles committet. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/betriebsprobe.py" vorlage` (schreibt `docs/uebergabe/BETRIEBSPROBE.md` mit Datum und Stand = HEAD). **Die Datei legst du an, bevor der Tester startet** – scheitert das Skript, mit Write (Kopf `Probe-Datum: JJJJ-MM-TT HH:MM`, `Stand: <Commit>`, Tabelle mit den sechs Schritten).
2. Frische Kopie: `git clone <Projektordner> <leerer Ordner außerhalb des Projekts>`; bei Update-Probe zusätzlich die Vorversion (letzter Tag) in einen zweiten Ordner. Geht keine Kopie (schreibgeschützt), probt der Tester im Projektordner – Daten nur in einem eigenen Probe-Ordner – und vermerkt das unter „Kopie“.
3. Einen frischen `tester` starten – Auftrag nur: Pfad der Kopie, „arbeite ausschließlich nach `docs/uebergabe/`, lies keinen Code, rate nichts; wo die Anleitung nicht reicht, ist das ein Befund“. Schritte, je mit Befehl und Beleg: **installieren** → **Beispieldaten anlegen** (3 Datensätze) → **sichern** → **löschen** (Daten wirklich weg) → **wiederherstellen** (dieselben 3 wieder da) → **Update von der Vorversion** (Vorversion installieren, Daten anlegen, nach Anleitung aktualisieren, Daten noch da). Ohne Vorversion (kein Tag): Update „entfällt – erste Auslieferung“. Echte Kundendaten, Produktivsysteme und Schlüssel nie.
4. Du trägst die Ergebnisse aus dem Tester-Bericht in die Tabelle (✅ / ❌ mit Beleg), Lücken der Anleitung darunter – auch wenn der Tester abbricht: nicht erreichte Schritte ❌ mit Grund. Jede Lücke behebst du in `docs/uebergabe/` – danach Schritte, die sie betraf, erneut. ❌ im Code → Fix-Schleife, dann neue Probe.
5. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/betriebsprobe.py" pruefen` muss „gültig“ melden; committen. Im Bericht an Simon: Probe-Datum und Ergebnis in einer Zeile.
