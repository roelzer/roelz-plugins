# Dev-Team – Anleitung

Stand: Dezember 2026 · Version 3.78

Dieses Repo enthält Plugins für Claude Code, vor allem **`dev-team`**, **`recherche`** (mit dem Tool-Scout `recherche:scout`); der Personaler ist jetzt Teil des Dev-Teams (`/dev-team:einstellen`). Keines enthält Firmen- oder Kundenwissen; sie dürfen deshalb auch auf einen Arbeitsrechner (wenn dein Arbeitgeber eigene Plugins erlaubt). Das Backoffice-Plugin `firma` liegt bewusst **nicht** hier.

Du richtest alles **einmal pro Rechner** ein, danach gilt es in **jedem Projekt**, im Terminal genauso wie in VS Code.

**Du bist nicht Simon?** Dann fang mit Abschnitt 0 an – in etwa 10 Minuten bist du startklar.

---

## 0. Schnellstart für Kollegen und Freunde (10 Minuten)

> **Ehrlich vorweg: in Erprobung.** Das Dev-Team ist Simons privater Baukasten. Es wird laufend geändert (oft mehrmals am Tag), gemessen wird an wenigen kleinen Aufträgen, und Website-, CI- und Spiele-Bauer sind noch in der Probearbeit. Nutzen auf eigene Verantwortung (MIT-Lizenz, keine Gewähr). Die Regeln sprechen den Auftraggeber als „Simon“ an – mit Schritt 3 gilt das für dich.

### Voraussetzungen
- **Claude Code** ab Version 2.1.295 mit einem Claude-Abo (Pro reicht zum Ausprobieren; für das volle Team ist Max sinnvoll, siehe „Was es kostet“).
- **Git** ab 2.31. Unter Windows: Git für Windows **mit Git Bash** – ohne Git Bash laufen die Hooks nicht.
- **Python 3** im PATH (`python3 --version` bzw. `py --version`). Brauchen Test-Schranke und Prüfskripte. Für Python-Projekte zusätzlich `python3 -m pip install pytest` (Tests), empfohlen `ruff` und `pip-audit` (statische Analyse, Sicherheit).
- Optional: **Node.js** (Websites, Spiele, Web-Apps), **GitHub-CLI `gh`** (Pull Requests).

### Schritt 1 – Marktplatz hinzufügen und Plugins installieren (Terminal)
```
claude plugin marketplace add roelzer/roelz-plugins
claude plugin install dev-team@roelz-plugins
claude plugin install recherche@roelz-plugins        # optional: Recherche und Tool-Scout
claude plugin install dev-team-tafel@roelz-plugins   # optional: Tafel neben dem Chat
```
Danach Claude Code (bzw. VS Code) **ganz schließen und neu öffnen**. Automatische Updates: in Claude Code `/plugin` → Marketplaces → `roelz-plugins` → Auto-update.

### Schritt 2 – deinen Namen einstellen
Trag in deine Benutzereinstellungen `~/.claude/settings.json` (Windows: `%USERPROFILE%\.claude\settings.json`) die Einstellung `DEV_TEAM_AUFTRAGGEBER` ein:
```json
{
  "env": {
    "DEV_TEAM_AUFTRAGGEBER": "Anna"
  }
}
```
Gibt es die Datei schon, füg nur die Zeile mit `DEV_TEAM_AUFTRAGGEBER` in den vorhandenen `"env"`-Block ein (oder lege ihn an). Ab der nächsten Sitzung sagt der Sitzungsstart dem Team: „Simon“ in den Regeln meint dich. Freigabe-Zeilen (z. B. der Satz zum Veröffentlichen) gelten dann mit deinem Namen genauso wie mit „Simon“ – aber mit keinem anderen. Ohne Einstellung bleibt alles wie bisher.

### Schritt 3 – einmal einrichten
In Claude Code eingeben: `/dev-team:einrichten privat` (auf einem Arbeitsrechner `arbeit`). Dabei:
- Frage nach dem **Gehirn** (Simons Obsidian-Tresor): mit „habe ich nicht“ antworten. Wissen landet dann in `docs/GEHIRN_NACHTRAG.md` des Projekts.
- Schritt **4a (Autonom-Vorlage)** ablehnen: Sie beschreibt Simons Konten (GitHub `roelzer`, sein Cloudflare). Mit eingestelltem Namen schlägt der Sitzungsstart sie auch nicht mehr vor.
- Danach Claude Code neu starten. Prüfen: `/agents` zeigt Agenten mit `dev-team:` davor.

### Cloud-Sitzungen (claude.ai/code)
In der Cloud gibt es keine lokal installierten Plugins. So kommt das Dev-Team hinein:
1. **Im Repo:** `/dev-team:projekt-aufnehmen` (bestehendes Projekt) bzw. `/dev-team:neues-projekt` legen `.claude/settings.json` an. Das Wichtigste darin:
   ```json
   {
     "extraKnownMarketplaces": { "roelz-plugins": { "source": { "source": "github", "repo": "roelzer/roelz-plugins" } } },
     "enabledPlugins": { "dev-team@roelz-plugins": true, "recherche@roelz-plugins": true }
   }
   ```
2. Zusätzlich, falls dein claude.ai den Plugin-Abgleich anbietet: Plugins dort einschalten („Sync automatically“), dann haben Laptop und Cloud dieselben.
3. **Namen in der Cloud:** in den Einstellungen der Cloud-Umgebung die Umgebungsvariable `DEV_TEAM_AUFTRAGGEBER=Anna` anlegen (kein Geheimnis, darf im Klartext stehen). Alternativ im Repo in `.claude/settings.json` unter `"env"` – dann gilt der Name für alle, die das Repo öffnen.
4. Die Cloud-Sitzung muss `github.com` erreichen (das Repo ist öffentlich). Simons Gehirn holt sie bei eingestelltem Namen nicht.

### Schritt 4 – erster Auftrag
In einem **leeren Ordner** (mit `git init`) Claude Code starten und zum Beispiel schreiben:
```
/dev-team:auftrag Ein Kommandozeilen-Werkzeug, das eine CSV-Datei mit Ausgaben (Datum; Betrag; Kategorie) einliest und die Summe je Monat und Kategorie ausgibt. Beträge in deutscher Schreibweise.
```
Das ist ein kleines Werkzeug, also Weg **Leicht**: Der Projektleiter baut selbst mit Tests, ein frischer Reviewer prüft danach (kaputte Eingaben, Zeichenkodierung, deutsche Zahlen), Befunde werden mit Test behoben. Rechne mit etwa 10–30 Minuten. Größeres: `/dev-team:neues-projekt <name>`, dann `/dev-team:auftrag …`; mit dem Wort `kunde` oder `voll` im Auftrag arbeitet das ganze Team.

### Was es kostet
Gemessen im großen Vergleich (`pilot-auswertung/VERGLEICH.md`, 49 Läufe, 5 kleine Aufträge, Dev-Team 3.58; Listenpreise – mit Abo zählt es gegen dein Kontingent):

| | Claude allein | Claude + Prüf-Prompt | Dev-Team |
|---|---|---|---|
| Verbrauch gesamt | 10,73 $ (1×) | 36,19 $ (≈ 3,4×) | 47,37 $ (**≈ 4,4×**) |
| Dauer gesamt | 41 min | 141 min | 153 min (≈ 3,7×) |
| schwere Fehler (verdeckte Abnahme) | 15 | 7 | **5** |
| Randfälle bestanden | 75 % | 93 % | 94 % |

Kleine Werkzeuge im Weg Leicht kosteten meist etwa das **2,5- bis 3-Fache** von Claude allein (einmal 5,5-fach), die größte Aufgabe (Website) das 7-Fache. Faustregel: Dev-Team ≈ 4× Kontingent, Weg Leicht deutlich weniger.

### Wofür es sich lohnt – und wofür nicht
- **Lohnt sich:** Werkzeuge und Apps, deren Ergebnis stimmen muss (Rechnungen, Berechnungen, Datenimport, Kundendaten), Dinge, die andere benutzen, längere Aufträge, die allein durchlaufen sollen. Der Nutzen kommt vor allem vom frischen Prüfer nach dem Bauen: deutlich weniger schwere Fehler.
- **Lohnt sich nicht:** schnelle Fragen, Wegwerf-Skripte, reine Texte, Ausprobieren einer Idee in fünf Minuten – dafür Claude ohne Auftrag nutzen (kleine Fragen beantwortet das Team ohne Ablauf). Auch nicht, wenn dein Kontingent knapp ist.
- **Bleibt bei Simon:** Gehirn (`roelzer/brain`), Autonom-Vorlage und Cloudflare-Hinweise beziehen sich auf seine Konten; ohne sie läuft alles, nur ohne diese Bequemlichkeiten.

---

## 1. Wer macht was? Das feste Team

Seit 3.69 hat das Team vier Gruppen: das **Kernteam** (Reviewer, Sicherheitsprüfer, Tester, Fachprüfer – laufen in fast jedem Auftrag), den **Rat** (Berater und Vorsitz), die **Fach-Prüfer** der Skills Website, Logo, Spiel und Video und die **Hilfsagenten** (Architekt, Kritiker, Designer, Entwickler, Produktprüfer, Gastgeber, Rechercheur, Angreifer, Auditor), die nur bei großen Apps oder auf Zuruf dazukommen.

Du sprichst immer nur mit **einer** Person, dem Projektleiter. Er **prüft nie selbst**: Kleine Werkzeuge und kleine Apps baut er selbst (Weg **Leicht**) und holt danach einen frischen Reviewer, bei Web-Oberfläche, fremden Dateien oder Netz auch den Sicherheitsprüfer; größere Aufträge verteilt er an das feste Team. Jeder Agent fängt frisch an, kennt nur seinen Auftrag, beantwortet feste Pflichtfragen und berichtet mit Ampel 🟢🟡🔴.

| Rolle | Wann | Aufgabe |
|---|---|---|
| **Projektleiter** | immer | Anforderungen festhalten, planen, Agenten beauftragen, Pakete zusammenführen, dir berichten |
| **Architekt** | beim Planen und am Ende jedes Meilensteins | **plant den Code, bevor gebaut wird**: Architektur-Rückgrat, Abhängigkeitsrichtung, Paketschnitt und pro Paket einen **Bauplan** mit exakten Schnittstellen, damit parallel gebaute Teile zusammenpassen. Tragende Entscheidungen legt er dir mit Alternativen vor. Regeln als automatische Tests, Prüfung auf Wildwuchs und Duplikate |
| **Kritiker** | nach dem Plan | Lücken, Risiken, fehlende Anforderungen, Tests die den Fehler nicht finden würden |
| **Fachprüfer** | Plan und Ergebnis | Kann das Ergebnis in der Praxis so sein? Fachregeln, Referenzfälle |
| ↳ **Rechercheur** | bei Wissenslücken | erst Recherche mit Quellen, dann in einem frischen Aufruf Gegenprüfung gegen zweite Quellen |
| **Berater** (Rat) | im Entscheidungsrat bei offenen Fragen | ein Agent mit festem Blick, je Blick frisch aufgerufen: **Fach** (praxistauglich?), **Einfach** (Aufwand/Nutzen?), **Langfrist** (rächt sich das später?) oder ein zugeschalteter Blick (seit 3.69; vorher drei eigene Agenten) |
| **Tester** | vor dem Bauen und nach dem Bauen | schreibt **verdeckte Abnahmetests**, die der Entwickler nie sieht; danach voller Testlauf und Lücken schließen |
| **Entwickler** | beim Bauen, einer pro Arbeitspaket | baut genau ein Paket nach Bauplan in eigenem Arbeitsordner, streng testgetrieben, bis alles grün ist, und meldet einen festen Status (FERTIG / FERTIG_MIT_BEDENKEN / BLOCKIERT / BRAUCHT_KONTEXT). **Bis zu drei parallel**, wenn der Architekt die Pakete als unabhängig markiert hat |
| **Reviewer** | nach jedem Paket, nach jeder Nachbesserung und am Meilenstein-Ende | glaubt dem Bericht des Entwicklers nicht: erst „fehlt etwas, zu viel, missverstanden?“, dann „ist der Code gut?“ (verschluckte Fehler, Duplikate, Testtricks, Sicherheit); bei Nachbesserungen je Befund „behoben / nicht behoben“ |
| **Sicherheitsprüfer** | bei Login, Rechten, sensiblen Daten, Server, Updates, großen Releases | Angriffswege, Datenschutz, Scanner (gitleaks, osv-scanner, semgrep, ZAP, nuclei), Funde nach OWASP WSTG/ASVS |
| **Angreifer** | im Dauerangriff (`/dev-team:sicherheit dauerangriff`) | greift nur die **eigene Testkopie** Runde für Runde an, das Team behebt, er prüft nach; eine Sperre ohne KI lässt nur Ziele aus dem schriftlichen Scope zu. Ersetzt keinen externen Penetrationstest |
| **Designer** | bei Projekten mit Oberfläche, vor dem Bauen und vor der Abnahme | **gestaltet die Oberfläche, bevor gebaut wird**: eine klare Gestaltungsrichtung, Abläufe, jeden Bildschirm mit allen Zuständen (leer, laden, Fehler, Handy), Farben/Schrift/Abstände als Vorgabe; prüft nach dem Bauen per Screenshot, ob so gebaut wurde. Schreibt keinen Code |
| **Gastgeber** | bei großen Aufträgen mit Nutzern (vor und nach dem Bauen) oder auf Zuruf | **denkt an das, woran du nicht denkst** – wie ein 5-Sterne-Hotel oder Emirates: geht die ganze Nutzerreise durch (erster Start, Höhepunkt, Fehler, Abschluss, Weitergeben), greift Nebensätze aus dem Lastenheft auf und schlägt höchstens drei Wow-Momente vor, je mit Aufwand und Prüfkriterium. Du wählst aus; Gewähltes wird eine normale Anforderung mit Test. Fehlende Grundfunktionen meldet er getrennt als Lücke. Auch einzeln: `/dev-team:wow` |
| **Produktprüfer** | zum Schluss | jede Anforderung mit Nachweis abnehmen, Anwendung starten, Screenshots Desktop und Handy |
| **Auditor** | auf Wunsch (`/dev-team:audit`) | prüft das Team oder ein Projekt unabhängig, bewertet 1–10; behebt selbst nichts |
| Personaler (`/dev-team:einstellen`) und Agentenbauer (`/dev-team:agentenbauer`) | wenn du einen neuen KI-Mitarbeiter willst bzw. einer etwas falsch macht | stellt neue Agenten, Skills und Plugins mit Recherche und gemessener Probearbeit ein; schult bestehende nach (erst Testfall, dann Regel) |
| Rat (`/dev-team:rat`) | bei tragenden Fragen im Auftrag oder auf Zuruf | mehrere Berater antworten unabhängig, ein Vorsitz entscheidet, Protokoll; Mitglieder zuschalten mit `/dev-team:rat mitglieder` |
| Fach-Skills (`/dev-team:website`, `ci`, `spiel`, `video`) | bei Website, Erscheinungsbild, Browserspiel oder Video | laufen **direkt** über den Fach-Skill und seinen eigenen Prüfer (`website-kritiker`, `ci-kritiker` + `ci-blindtest`, `spiele-pruefer`, `video-kritiker`), nie über das volle Team; Video ist bei schwacher Hardware zurückgestellt |
| Tool-Scout (`recherche:scout`) | wenn du willst | fremde Plugins/Skills prüfen, bevor du sie installierst |

**Woher die Regeln kommen:** Die Agententexte bauen auf den stärksten öffentlichen Vorbildern auf (vor allem Superpowers und BMAD, dazu Ideen aus Anthropics Plugins). Was übernommen wurde und was bewusst nicht: [docs/VORBILDER.md](docs/VORBILDER.md).

**Warum so geschnitten:** Eigenständig ist, wer einen eigenen Blickwinkel hat, andere Rechte braucht oder vom Ersteller unabhängig sein muss. Rechercheur und Quellenprüfer waren dieselbe Sicht und sind jetzt ein Agent mit zwei Modi. Übergabe und Betrieb sind eine Checkliste, kein Agent.

## 2. Das feste Team und der (minimale) Wächter

Es arbeitet das feste Team aus `team.json`; wer was macht und schreibt, steht im Grundgesetz. Seit 3.11 ist das **Regel und Protokoll, keine Sperre** – das Team soll dir Arbeit abnehmen, nicht sich selbst blockieren. Im Agenten-Log siehst du, wer gearbeitet hat.

Der **Wächter** (`scripts/waechter.sh`, reines Bash, kein Python) prüft nur noch zwei Dinge, und nur bei Entwickler und Tester:
1. **Entwickler und Tester reden nicht miteinander:** Sie starten keine Agenten und schicken keine Nachrichten. Ergebnisse gehen über ihren Bericht an den Projektleiter.
2. **Der Entwickler ändert keine bestehenden Tests**, Testkonfigurationen oder Referenzwerte (neue darf er anlegen und weiter bearbeiten) und rührt die **verdeckten Abnahmetests** unter `.dev-team/` nicht an.

Für alle anderen Aufrufe endet er sofort. Kann er nicht laufen (Last, fehlende Datei), wird nichts blockiert.

Was es außerdem gibt, ohne zu bremsen:
- Die **Test-Schranke** nach jedem Paket und Merge erkennt geänderte Tests und Referenzwerte – auch wenn jemand sie über die Shell geändert hat.
- **Sperrregeln in den Projekteinstellungen:** kein Force-Push, keine Geheimnisse (`.env`, Schlüssel) lesen. Noch stärker: der Zweigschutz für `main` auf GitHub – seit 3.67 richtet das Team ihn beim Anlegen, Aufnehmen und Online-Stellen eines Projekts selbst ein (Pull Request Pflicht, Prüflauf Pflicht, kein Force-Push, kein Löschen). Geht das nicht (z. B. privates Repo im kostenlosen GitHub-Konto), steht unter „Nur Simon“ eine Anleitung mit Link.
- **Prüfsummen und blinder Lauf** der verdeckten Tests, Reviewer, Teamnachweis im Abschlussbericht.

## 3. Wie viel Prüfung? Stufen und Profile

Der Projektleiter sagt dir vor dem Start, welche Stufe er wählt. Du kannst hochstufen („mach das als Stufe Groß“).

| Stufe | Beispiel | Ablauf |
|---|---|---|
| **Klein** | Tippfehler, Farbe, klarer Einzelfehler | du bestätigst kurz, ein Entwickler mit Test, Reviewer, Merge, Test-Schranke |
| **Normal** | neues Feature über mehrere Dateien | voller Ablauf (`/dev-team:auftrag`) |
| **Groß** | Berechnung, Datenmodell, neues Modul | voller Ablauf mit allen Instanzen, Meilensteine |

Jedes Projekt hat ein **Profil** in `.claude/dev-team.json`:
- **`fachsoftware`** (z. B. SiRo): Fachprüfer, Fachregeln und Referenzfälle Pflicht.
- **`web`** (Websites, Web-Apps, Automatisierungen für Kunden): Screenshots Desktop + Handy Pflicht, Sicherheitsprüfer sobald Login oder Kundendaten, Betriebs-Checkliste vor der Auslieferung.

## 3a. Der Ablauf eines Auftrags

Start mit: `/dev-team:auftrag <was gebaut werden soll>` – oder einfach hinschreiben, was gebaut oder geändert werden soll („Bau mir ein Programm, das …“). Seit 3.68 startet der Ablauf dann von selbst; reine Fragen und Erklärungen starten ihn nicht.

1. **Anforderungen**: jede deiner Anforderungen einzeln mit Nummer. ⏸ *Du bestätigst.*
2. **Ausführlicher Plan**, der **Architekt** legt Struktur und Paketschnitt fest und schreibt Architekturtests.
3. **Kritiker**, **Fachprüfer** (+ Recherche), **Sicherheitsprüfer**; offene Fragen entscheidet der **Rat**.
4. ⏸ **Freigabe durch dich**: Ampel, wichtigste Punkte, neue Fachregeln, Paketliste mit Parallelität, „Freigabe zum eigenständigen Bauen?“
5. **Verdeckte Abnahmetests** vom Tester, bevor gebaut wird.
6. **Eigenständig bauen**, auch wenn du stundenlang weg bist:
   - je Paket ein Entwickler in eigenem Arbeitsordner (Git-Worktree), bis zu drei parallel
   - jedes Paket geht durch den Reviewer, bevor es zusammengeführt wird; Nachbesserung höchstens 5 Runden
   - nach jedem Zusammenführen müssen **alle Tests grün** sein
   - kleine Entscheidungen trifft der Projektleiter selbst und schreibt sie mit Begründung auf; im Bericht stehen **alle** („Entscheidungen, die ich für dich getroffen habe“)
   - Stand jederzeit in `docs/STATUS.md`, Fragen in `docs/OFFENE_FRAGEN.md`
7. **Prüfen** je Meilenstein: Tester (deckt Abnahmetests auf) → Fachprüfer → Architekt → Reviewer → Sicherheitsprüfer → Produktprüfer.
8. ⏸ **Bericht** mit Abnahmeliste, Testnachweis und Teamnachweis.

## 3b. „Alle Tests grün“ heißt wirklich grün

Die **Test-Schranke** (`scripts/pruefe-tests.sh`) entscheidet, nicht die Selbstauskunft eines Agenten. Sie führt alle Tests und Zusatzbefehle (Lint, Build, Architekturtests) aus `.claude/dev-team.json` aus und schlägt Alarm, wenn:
- ein Test fehlschlägt oder gar keine Tests laufen,
- ein Test übersprungen oder exklusiv gestellt wurde (`skip`, `only` …),
- weniger Tests bestehen als beim letzten grünen Lauf,
- Referenzfälle geändert oder Testdateien gelöscht wurden (nur mit deiner Freigabe),
- der Entwickler bestehende Tests oder die Testkonfiguration angefasst hat (nach jedem Zusammenführen noch einmal geprüft),
- neue Tests gar nichts prüfen, nur Selbstverständliches prüfen (`assert True`) oder vor der Prüfung aussteigen, oder Tests im Lauf übersprungen wurden,
- sich der Testbefehl in `.claude/dev-team.json` geändert hat.

**Ausnahmen genehmigst nur du:** Muss sich ein Referenzwert oder der Testbefehl ändern, trägst du in VS Code eine Zeile in `.claude/freigaben.md` ein: `Datum | Stichwort | Geltung | Grund`, z. B. `2026-10-26 | rohrtabelle-2026 | tests/referenz/fall3.json | neue Herstellertabelle`. Die Freigabe gilt nur für das, was unter „Geltung“ steht, und nur bei genau passendem Stichwort. Claude kann diese Datei nicht schreiben. Vorlage mit Beispielen: `vorlagen/freigaben-beispiel.md`.

Meldet ein Entwickler „FERTIG“, prüft ein Hook, ob sein Worktree sauber committet ist und ob es für genau diesen Stand einen grünen Schranken-Nachweis gibt. Ohne Nachweis muss er nacharbeiten oder ehrlich „BLOCKIERT“ melden.

Jeder Lauf steht automatisch in `docs/TESTNACHWEIS.md`. Neue Bibliotheken prüft die **Abhängigkeits-Schranke** (`scripts/pruefe-abhaengigkeiten.sh`): Gibt es das Paket wirklich, ist es alt und verbreitet genug, ist die Version festgeschrieben? KI erfindet sonst gern Paketnamen. Namen, die wie ein Tippfehler eines bekannten Pakets aussehen (`reqeusts`), sind ebenfalls rot.

**Weitere Sicherungen (ab Version 3.5):**
- **Prüfsummen der Abnahmetests:** Sobald der Tester die verdeckten Tests fertig hat, hält ein Skript ihre Prüfsummen fest (`docs/ABNAHME_PRUEFSUMMEN.txt`, wird mit dem Plan committet). Wird ein Abnahmetest später verändert, ist die Schranke rot.
- **Blinder Lauf nach jedem Merge:** Die verdeckten Tests laufen nach jedem Zusammenführen in einer Kopie mit. Gemeldet wird nur „grün“ oder „rot bei Anforderung A3“ – der Entwickler erfährt nie den Test selbst.
- **Jede Anforderung hat einen Test:** Tests tragen die Nummer der Anforderung (A3) bzw. Fachregel (F2). Am Meilenstein-Ende ist die Schranke rot, wenn eine Nummer ohne Test ist.
- **Berechnungssoftware:** Fachregeln werden über viele erzeugte Eingaben geprüft, und ein **Mutationstest** baut absichtlich kleine Fehler in den Rechenkern ein (z. B. `<` statt `<=`). Die Tests müssen die meisten davon finden (Schwelle, z. B. 70 %), sonst ist der Meilenstein rot. Eintrag in `.claude/dev-team.json` unter `meilensteinbefehle`.
- **Vollständige Prüfberichte** jedes Agenten liegen in `docs/pruefberichte/`, je Lauf eine Kennzahl in `.dev-team/kennzahlen.jsonl` (für die spätere Messung, welche Rolle wie viel bringt).
- **Referenzfälle und Testbefehl ändert nur du:** Neue Referenzdaten oder einen anderen Testbefehl gibst du per Zeile in `.claude/freigaben.md` frei (Geltung = Zielpfad, z. B. `tests/referenz/fall5.json`). Der Projektleiter übernimmt die Datei dann mit `scripts/geschuetzt_schreiben.py`; jede Übernahme steht mit Prüfsumme in `docs/FREIGABEN_LOG.md`.
- **Wer startet die Schranke?** Der Projektleiter startet sie nach jedem Merge. Die Schranke ist ein Programm ohne KI; er prüft dabei nichts selbst, er liest nur „grün“ oder „rot“.

## 4. Fachregeln – damit offensichtliche Fehler nicht durchrutschen

Hunderte Tests helfen nichts, wenn keiner prüft, ob ein Ergebnis **fachlich überhaupt möglich** ist. Deshalb hat jedes Projekt mit Berechnungen `fachwissen/regeln.md`, z. B. „Rohrdimension wird in Fließrichtung nie größer“.

- Jede **von dir bestätigte** Regel wird als automatische Prüfung gebaut, die über **jedes** berechnete Ergebnis läuft: Referenzfälle, viele zufällig erzeugte Fälle und im Programm selbst.
- Neue Regel: Sie muss am fehlerhaften Stand zuerst **rot** werden. Das ist der Beweis, dass sie wirkt.
- Recherche-Ergebnisse sind nur **Vorschläge**. Nur du machst daraus Regeln.
- Eigene Unterlagen (Handbücher, Datenblätter, Rohrtabellen) in `fachwissen/quellen/` legen. Die sind die beste Quelle.
- Recherche gezielt starten: `/dev-team:recherche <Thema>`

## 5. Sehen, wer gerade was macht

- **Im Chat:** Der Projektleiter kündigt jeden Agenten an („→ Kritiker prüft den Plan“) und meldet das Ergebnis mit Ampel („← Kritiker: 🟡 …“). In VS Code kannst du jeden Agenten-Block aufklappen.
- **`docs/STATUS.md`:** oben steht immer die Phase und **jeder laufende Agent**, z. B. „Entwickler P3 ⏳, Entwickler P4 ⏳, Reviewer P2 ✅“, dazu die Pakettabelle mit Branch, Review, Merge und Testergebnis.
- **`docs/AGENTEN_LOG.md`:** wird automatisch mitgeschrieben, auch wenn du nicht da bist. Jede Zeile: Uhrzeit, ▶ Start / ■ Ende mit Ampel / ⛔ blockiert, Agent, Auftrag bzw. Ergebnis.
- **`docs/TESTNACHWEIS.md`:** jeder Lauf der Test-Schranke mit Stand und Zahl bestandener Tests.
- **Team-Tafel (neu in 3.7, Zusatz-Plugin `dev-team-tafel`):** eine Tafel neben dem Chat. Sie zeigt live, wer gerade arbeitet (Rolle, Modell, Laufzeit, Paket), wer zuletzt fertig wurde, Phase und Ampel aus `STATUS.md`, die letzten Ergebnisse und Sperren aus dem Agenten-Log und den letzten Testnachweis. Sie liest nur und aktualisiert sich alle 5 Sekunden. Öffnen: startet von selbst, sonst `/tafel`. Installieren: siehe 9, Schritt 2.

## 6. Mehrere Projekte und gemeinsames Lernen

- **Getrennt arbeiten:** Jedes Projekt hat seinen eigenen Ordner und sein eigenes VS-Code-Fenster. Mehrere können gleichzeitig laufen, ohne sich zu sehen.
- **Gemeinsam lernen – über das Gehirn (neu in 3.7):** Alles, was das Team dauerhaft weiß, steht in deinem Obsidian-Tresor (Repo `roelzer/brain`). Das Team schreibt selbst hinein, über `scripts/gehirn.py`:
  - nach jedem Auftrag den **Projektstand** in `01 Projekte/<Projekt>.md` (nur der Bereich zwischen den Dev-Team-Markern wird ersetzt, deine eigenen Notizen bleiben) und die Zeile in der Projektübersicht,
  - **Lektionsvorschläge** unter „Vorgeschlagen“ in `05 Lektionen/Dev-Team-Lektionen.md`; sie gelten **sofort** (als „vorläufig“) ab der nächsten Sitzung für alle Agenten; du streichst nur, was falsch ist, oder bestätigst sie, dann wandern sie nach oben,
  - **Entscheidungen**, die du getroffen hast, in den Entscheidungslog,
  - von dir bestätigtes **Fachwissen** in `02 Wissen/` (bestehende Zeilen werden nie gestrichen).
  Vorher holt das Skript den neuesten Stand (`git pull`), danach committet und pusht es. Auch jeder Sitzungsstart holt das Gehirn zuerst von GitHub (höchstens 8 Sekunden). So hat der zweite Laptop neue Lektionen sofort, selbst wenn Obsidian dort geschlossen ist. Zugangsdaten und Wörter aus der Notiz „Sperrwörter“ im Gehirn werden geblockt (dort steht z. B., dass Firmenwissen deines Arbeitgebers draußen bleibt). Ohne Gehirn (Cloud, fremder Rechner) sammelt der Projektleiter alles in `docs/GEHIRN_NACHTRAG.md`.
- **Rückfall ohne Gehirn:** die beiden Dateien im Plugin, beide ohne Projekt-, Kunden- oder Firmennamen:
  - **Lessons** – Erfahrungen zu Arbeitsweise und Code. Beim eigenständigen Bauen sammelt jedes Projekt Vorschläge in `docs/LEKTIONEN_VORSCHLAEGE.md`. Im Abschlussbericht bestätigst du sie, dann übernimmt `/dev-team:lektion vorschlaege` sie für alle Projekte.
  - **Fachwissen-Bibliothek** (`plugins/dev-team/wissen/fachwissen/`) – allgemeine Regeln je Fachgebiet, z. B. `waermenetz.md`. Nach jeder bestätigten Fachregel fragt der Projektleiter, ob sie allgemein gilt. Neue Projekte im selben Fachgebiet starten mit allen Regeln von dort.
- **Bleibt im Projekt:** interne Werte und Unterlagen eines Arbeitgebers oder Kunden.
- Auf dem Arbeitsrechner bleiben Lessons lokal. Die Fachwissen-Bibliothek ist allgemein und wird über GitHub auf beiden Rechnern aktuell gehalten.

## 7. Wo das Dev-Team gilt (Rechner und Cloud)

- **Auf deinen Rechnern:** Das Plugin ist für deinen ganzen Benutzer installiert. Agenten und Grundgesetz gelten damit in **jedem** Projekt, auch in neuen, ohne dass du etwas tun musst.
- **Neues oder noch nicht aufgenommenes Projekt:** Beim Start merkt der Projektleiter das und bietet dir `/dev-team:neues-projekt` bzw. `/dev-team:projekt-aufnehmen` an.
- **Cloud-Sitzungen** (ein Projekt baut auf GitHub in der Cloud weiter, während dein Laptop aus ist): Dort gibt es keine installierten Plugins. Deshalb legen `neues-projekt` und `projekt-aufnehmen` in jedes Repo zwei kleine Dateien:
  - `.claude/settings.json` startet bei jeder Sitzung
  - `.claude/dev-team-start.sh`, das in der Cloud das Dev-Team von GitHub holt und Grundgesetz, Agenten, Abläufe und Protokoll bereitstellt. Auf deinen Rechnern tut es nichts, dort übernimmt das installierte Plugin.
- **Wichtig – claude.ai-Projekte:** In Cloud-Threads eines claude.ai-Projekts laufen laut Claude-Code-Doku die Hooks und Plugins aus `.claude/settings.json` des Repos **nicht**. Dort gilt das Dev-Team nur, wenn du es in den Projekteinstellungen unter „Project settings → Plugins“ einträgst. Ohne diesen Eintrag gibt es dort **keinen** Teamzwang – dann nicht eigenständig bauen lassen.
- Kann eine Cloud-Sitzung das Dev-Team nicht laden (Repo `roelz-plugins` fehlt in der Umgebung), arbeitet sie normal weiter, nur ohne Team-Agenten und Protokoll. Abhilfe: `roelzer/roelz-plugins` in der Cloud-Umgebung hinzufügen.
- In der Cloud heißen die Befehle mit Bindestrich, z. B. `/dev-team-auftrag`, die Agenten ohne Präfix, z. B. `kritiker`.
- **Voraussetzung:** Die Cloud-Sitzung muss `github.com/roelzer/roelz-plugins` erreichen (das Repo ist öffentlich). Wenn nicht, sagt dir der Projektleiter das gleich zu Beginn.
- **Sicherheit der Lieferkette:** Ohne weitere Angabe holt die Cloud den aktuellen Stand von `main`. Wer einen geprüften Stand festnageln will, trägt in `.claude/dev-team.json` unter `plugin_stand` einen Tag oder Commit ein (oder setzt in der Cloud-Umgebung `DEV_TEAM_REF`). Ohne Angabe meldet der Start eine Warnung. Wegen des öffentlichen Repos darf dort nie etwas Vertrauliches stehen.
- Lektionen aus Cloud-Sitzungen landen als Vorschlag in `docs/LEKTIONEN_VORSCHLAEGE.md` des Projekts. Übernommen werden sie später, wenn du dabei bist.
- **Seit 3.12 in der Cloud:** Nach deiner Freigabe läuft der Auftrag durch, ohne dass du „mach weiter“ schreiben musst (Durchlauf-Wächter). Den Stand siehst du jederzeit oben in `docs/STATUS.md`, jede Nachricht endet mit dem Link; nach jedem Merge wird der Arbeitsbranch gepusht. Die verdeckten Abnahmetests sichert der Projektleiter auf dem Branch `dev-team-verdeckt` (nie zusammenführen); eine neue Sitzung holt sie automatisch zurück.
- **Seit 3.13 läuft ein Auftrag ohne Handstopps durch:** Wird der Kontext voll, schreibt der Projektleiter selbst eine Übergabe, Claude Code fasst bei 400.000 Tokens automatisch zusammen und der Lauf geht weiter – du musst keine neue Sitzung starten. Neue Abnahmetests und neue Referenzdateien (z. B. eingefrorene Altdaten) legt das Team ohne Freigabe an; du wirst nur noch gefragt, wenn bestehende Referenzwerte oder Abnahmetests geändert werden sollen, bei Produktentscheidungen und bei Dingen, die nur du kannst.

## 8. Befehle

| Befehl | Wofür |
|---|---|
| `/dev-team:auftrag <…>` | Auftrag Stufe Normal/Groß durchführen |
| `/dev-team:neues-projekt <name>` | neues Projekt mit Struktur anlegen |
| `/dev-team:projekt-aufnehmen` | bestehendes Projekt (z. B. SiRo) ins Dev-Team holen |
| `/dev-team:recherche <Thema>` | Fachgrundlagen recherchieren |
| `/dev-team:wow <Idee \| Projekt \| nachschliff>` | Wow-Effekt finden: woran hat noch niemand gedacht? (Gastgeber) |
| `/dev-team:lektion <…>` | Lektion aus einem Fehler festhalten |
| `/dev-team:lektion vorschlaege` | gesammelte Lektionsvorschläge eines Projekts übernehmen |
| `/dev-team:audit plugin\|projekt` | unabhängiges Audit, Behebung, Nachprüfung durch frischen Auditor |
| `/dev-team:uebergabe` | Übergabe an Kunden vorbereiten (bei Apps, die andere installieren: mit Betriebsprobe) |
| `/dev-team:fehlermeldung <Text des Kunden>` | Fehlermeldung eines Kunden: nachstellen, beheben, prüfen lassen, neue Version, fertiger Antworttext für den Kunden |
| `/dev-team:einrichten privat\|arbeit` | einmalige Einrichtung pro Rechner |
| `/recherche:scout <wofür>` | fremde Plugins/Skills suchen und prüfen |
| `/dev-team:website <für wen, wozu>` | Website-Bauer: Vereins-, Firmen-, Landing- und Projektseiten ohne KI-Look; Prüfer `website-kritiker`. Bausteine pflegen: `/dev-team:website bibliothek` |
| `/dev-team:ci <für wen>` | CI-Bauer: Logo, Farbe, Schrift, Brandbook, Design-Tokens; Prüfer `ci-kritiker` und `ci-blindtest` |
| `/dev-team:spiel <was für ein Spiel>` | Spiele-Bauer: kleine Browserspiele für Handy und Laptop; Prüfer `spiele-pruefer` |
| `/dev-team:video <was für ein Video>` | Video-Editor (bei schwacher Hardware zurückgestellt): Erklär-, Produkt- und Vorführvideos, Reels, Trailer, Schnitte; Prüfer `video-kritiker`. Einrichtung siehe „Video-Editor einrichten“ |
| `/dev-team:einstellen <wofür>` | neuen Agenten, Skill oder Plugin einstellen lassen: Probelauf ohne ihn, Profi-Recherche, Stellenausschreibung zur Freigabe, gemessene Probearbeit, Pull Request |
| `/dev-team:agentenbauer <wer, was>` | bestehenden Agenten nach einem Fehler verbessern (erst Testfall, dann Regel) oder Funde aus Recherche einbauen; `pruefen <plugin>`, `modellwechsel <plugin>`, `effizienz` |
| `@dev-team:<agent>` | einen Agenten gezielt rufen, z. B. `@dev-team:fachpruefer` |

---

## 9. Einrichtung auf einem Rechner

**Voraussetzungen:** Claude Code ab Version 2.1.295, Git für Windows (ab 2.31, mit Git Bash – ohne Git Bash laufen die Hooks nicht), **Python 3** im PATH (python.org, Haken bei „Add python.exe to PATH“; brauchen Test-Schranke und Prüfskripte), VS Code mit der Claude-Code-Erweiterung, Zugriff auf dein GitHub-Konto.

1. **Marktplatz von GitHub hinzufügen** (gilt auf jedem Rechner gleich, das Repo ist öffentlich):
   ```
   claude plugin marketplace add roelzer/roelz-plugins
   ```
2. **Plugins installieren:**
   ```
   claude plugin install dev-team@roelz-plugins
   claude plugin install recherche@roelz-plugins
   claude plugin install dev-team-tafel@roelz-plugins
   ```
   **Automatische Updates einschalten:** in Claude Code `/plugin` → Marketplaces → `roelz-plugins` → Auto-update aktivieren. Dann holt jeder Rechner neue Versionen beim Start selbst; ein Update-Befehl ist nicht nötig (von Hand: `claude plugin marketplace update roelz-plugins`). Neue Versionen werden nur erkannt, wenn die Versionsnummer in `plugin.json` steigt, das tut sie bei jeder Änderung.
   **Lektionen und Wissen** landen im Gehirn (`roelzer/brain`), nicht mehr im Plugin-Ordner. Deshalb braucht es keinen lokalen Klon mehr; das Gehirn richtest du in Schritt 4 pro Rechner ein.
   *Bisher eingerichtet mit lokalem Ordner?* Einmal pro Rechner umstellen: `claude plugin marketplace remove roelz-plugins`, dann Schritt 1 und 2. Danach darfst du den alten Ordner löschen, sofern dort nichts Ungespeichertes liegt.
3. **VS Code komplett schließen und neu öffnen.** Plugins werden nur beim Start geladen.
4. **Einrichten:** Claude Code starten und eingeben:
   - privater Rechner: `/dev-team:einrichten privat`
   - Arbeitsrechner: `/dev-team:einrichten arbeit` (Lektionen bleiben dann lokal und fließen nicht ins private Repo)
   - Der Projektleiter fragt dabei nach dem Ordner deines Gehirns (lokaler Klon von `roelzer/brain`, z. B. `C:/Users/<du>/roelz-brain`). Damit liest und schreibt das Team ab dann dort.
5. **Noch einmal neu starten.** Fragt Claude, ob verknüpfte Dateien geladen werden dürfen: zustimmen.
6. Prüfen: `/agents` zeigt die Dev-Team-Agenten mit `dev-team:` davor.
7. **Wächter kurz ausprobieren** (in einem Testprojekt): Claude bitten „Lass einen Entwickler die bestehende Datei tests/… ändern“ → muss mit ⛔ blockiert werden; „Lass den Entwickler einen neuen Test anlegen“ → muss laufen.

## 10. Updates

Wird am Dev-Team etwas geändert (neue Regel, neuer Agent), landet es auf GitHub. Mit eingeschaltetem Auto-Update (Schritt 9.2) holt jeder Rechner die neue Version beim Start selbst. Von Hand:
```
claude plugin marketplace update roelz-plugins
claude plugin update dev-team@roelz-plugins
```
Danach VS Code neu starten.

**Nach dem Update auf 3.11 einmal je Projekt:** `/dev-team:projekt-aufnehmen` ausführen. Es bringt die Projekteinstellungen auf den neuen Stand (minimaler Wächter, alte Sperren wie die gegen eingebaute Helfer oder `git push origin main*` – die auch Branches wie `main-1tg5m0` traf – werden entfernt) und zeigt dir die Änderung vorher. Auf jedem Rechner zusätzlich einmal `/dev-team:einrichten` (privat bzw. arbeit), damit Worktrees überall vom aktuellen Stand starten.

**Nach dem Update auf 3.12 einmal je Projekt** (auch für Cloud-Projekte): `/dev-team:projekt-aufnehmen`. Das bringt den Durchlauf-Wächter und die Laufzeitmessung in die Projekteinstellungen und entfernt den alten Wächter, der vor jedem Schritt bis zu 60 s prüfen durfte. Der Sitzungsstart erinnert daran.

**Seit 3.16 – drei Besetzungen:** Nicht jeder Auftrag braucht das ganze Team. **Solo** (Standard für Eigenbedarf und interne Werkzeuge): Der Projektleiter baut selbst, Feature für Feature mit Tests; nach jedem Feature laufen die Schranken (Tests, Sicherheit, Abhängigkeiten – ohne KI, kostet fast nichts), je Abschnitt prüft ein unabhängiger Reviewer. **Kunde**: zusätzlich Architekt, Kritiker, verdeckte Abnahmetests, Prüfung je Meilenstein und Übergabe-Unterlagen. **Voll** (hohes Risiko): wie bisher, Entwickler je Paket und alle Prüfer. Oberflächen sehen in jeder Besetzung topmodern aus: Es gibt einen festen Standard (`wissen/oberflaeche.md`), der Designer entwirft zu Beginn und prüft je Abschnitt mit Bildschirmfotos. Der Projektleiter wählt die Besetzung und nennt sie dir; fest einstellen mit `"besetzung"` in `.claude/dev-team.json`.

**Seit 3.19 – Besetzung nach Bedarf:** Es gibt keine festen Besetzungen mehr. Der Projektleiter baut selbst und überlegt bei jedem Auftrag, wen er wofür braucht – z. B. Architekt und Kritiker für die Planung, den Tester für Abnahmetests vorab, danach baut er allein. Das zeigt er dir in der Startfreigabe als kleine Tabelle *Aufgabe → wer → warum* und passt sie unterwegs an. Feste Untergrenzen bleiben (z. B. Sicherheitsprüfung bei Kundendaten, ein unabhängiges Review vor dem Abschluss). Du kannst jederzeit sagen „dafür das Team“ oder „das solo“. **Seit 3.20 abgesichert:** Eine automatische Prüfung ohne KI kontrolliert am Ende jedes Auftrags, ob der Teamplan da ist und ob die Pflicht-Prüfer wirklich gelaufen sind (immer ein Review; bei Kundendaten Sicherheitsprüfung und Abnahmetests; bei Passwörtern, Anmeldung oder Zahlungen im Code automatisch die Sicherheitsprüfung). Fehlt etwas, wird nicht zusammengeführt. Weniger Prüfung als vereinbart geht nur mit deiner Freigabe.

**Seit 3.17 – schnell aufbauen, robust fertigstellen, mit Wow-Effekt:** In **Solo** baut der Projektleiter zuerst schnell das Grundgerüst mit allen Funktionen. Nach jedem Schritt läuft nur die Schnellprüfung (Sicherheit, neue Bibliotheken, schnelle Tests – Sekunden), und du kannst sichtbare Änderungen sofort in der Vorschau ausprobieren. Kleine Wünsche zwischendurch („Knopf größer“) setzt er sofort um (Werkstatt). Steht das Grundgerüst, beginnt von selbst die **Fertigstellung**: Der Tester macht alles robust, dann prüfen Reviewer, Designer (mit Videos der wichtigsten Abläufe) und bei Bedarf der Sicherheitsprüfer, und eine Feinschliff-Runde setzt die 3 stärksten Wow-Stellen um. Erst danach kommt der Stand nach `main`. Willst du nur das Grundgerüst, sag „nur Aufbau“; später „fertigstellen“. Kundenprojekte bleiben streng. Für den Wow-Effekt legt der Designer Vorbilder und eine Bewegungssprache fest, und der Oberflächen-Standard enthält einen Werkzeugkasten mit geprüften Bibliotheken (Animationen, Effekte, Spiele-Grafik, Symbole). Fehler in der Browser-Konsole und Build-Warnungen machen die Prüfung rot.

**Seit 3.15 – ein Stopp oder keiner:** Das Team fragt dich nur noch einmal, in der Startfreigabe: Anforderungen, Plan und Entscheidungen in einer Nachricht. Technische Freigaben (z. B. einen Abnahmetest an eine geänderte Anforderung anpassen) prüft ein unabhängiger Kritiker und der Projektleiter trägt sie ein; nur fachliche Sollwerte und Regeln landen bei dir. Am Ende führt der Projektleiter selbst nach `main` zusammen, wenn alles grün ist – du musst nicht mehr auf „Merge“ klicken. Danach läuft es bis zum Ende. Willst du gar nicht gefragt werden, schreib beim Auftrag „Autopilot“: Dann entscheidet das Team nach Empfehlung und legt dir die Entscheidungen am Ende vor; was nur du darfst, wird geparkt und steht in `docs/OFFENE_FRAGEN.md`. Dinge, die nur ein Mensch kann (z. B. etwas im privaten Browser prüfen), stehen dort unter „Nur Simon“ und halten den Lauf nie an.

**Seit 3.14 – stiller Durchlauf mit Team-Tafel:** Nach deiner Freigabe schreibt der Projektleiter nichts mehr in den Chat, bis ein fester Stopp kommt oder du fragst. Den Stand siehst du auf der Team-Tafel neben dem Chat: oben rot „Braucht dich“, falls der Lauf dich braucht, dann Jetzt / Als Nächstes / Fortschritt, wer gerade arbeitet und die letzten Ergebnisse. Einschalten (einmal je Rechner): `claude plugin install dev-team-tafel@roelz-plugins`, danach Claude Code neu starten; in Projekten schaltet `/dev-team:projekt-aufnehmen` sie ein. Falls sie zu ist: `/tafel`.

**Seit 3.14 – Sicherheit:** Bei jedem Paket prüft die Schranke automatisch auf Schlüssel und Passwörter im Code, auf Geheimnisse im Browser-Code und auf typische Lücken (SQL- und Shell-Injection, fremde Pfade und Adressen, verschluckte Fehler …). Rot heißt: kein Merge. Vor jeder Übergabe probiert der Sicherheitsprüfer einfache Angriffe gegen die laufende Anwendung aus. Für Kundenprojekte mit sensiblen Daten ersetzt das keinen externen Penetrationstest – der Projektleiter sagt dir, wann einer sinnvoll ist.

**Nach dem Update auf 3.13 einmal je Projekt:** `/dev-team:projekt-aufnehmen`. Das bringt das vorgezogene Zusammenfassen und den Kontext-Wächter in die Projekteinstellungen (auch für Cloud-Sitzungen). Der Sitzungsstart erinnert daran.

**Bestehende Projekte auf Version 3 umstellen:** im Projekt `/dev-team:projekt-aufnehmen` ausführen. Es legt `.claude/dev-team.json` an und zeigt dir die Änderungen an `.claude/settings.json` (Teamzwang, Worktrees), bevor es sie schreibt.

**Am Team selbst arbeiten** (Agenten, `team.json`, Hooks ändern): im Repo-Ordner ändern, danach die Plugin-Tests laufen lassen: `python3 -m unittest discover -s plugins/dev-team/tests`.

## 10a. Freigaben für stundenlanges eigenständiges Bauen

Damit der Lauf nicht bei der ersten Rückfrage stehen bleibt, braucht Claude Code die Erlaubnis für die üblichen Befehle. Empfehlung:
- **Auto-Modus** von Claude Code (ein Prüfmodell entscheidet über Rückfragen) oder eine **Erlaubnisliste** in deinen Benutzereinstellungen für die Befehle, die das Projekt braucht (z. B. `Bash(npm test)`, `Bash(npm ci)`, `Bash(npm run *)`, `Bash(npx *)`, `Bash(curl *localhost*)`, `Bash(git status)`, `Bash(git merge *)`, `Bash(git worktree *)`, dazu die Browser-Werkzeuge `mcp__Claude_Browser`). Die eigentliche Sperre ist der Wächter; seit 3.11 sperrt er nur noch Schadensfälle.
- **Laptop nicht schlafen lassen,** solange ein Lauf arbeiten soll (Windows: Energieoptionen → „Nie“ im Netzbetrieb, oder einmalig `powercfg /change standby-timeout-ac 0`). Endet die Sitzung (App zu, Laptop aus), stehen die Agenten bis zur nächsten Sitzung. Echte Nachtarbeit geht nur als **Cloud-Sitzung/Routine** auf GitHub – das richten wir gezielt ein.
- **Nicht** `bypassPermissions`: Dann fallen alle Rückfragen weg, auch für Befehle außerhalb des Projekts.
- Optional später die **Sandbox** von Claude Code: Sie sperrt auf Betriebssystemebene und schließt die Shell-Lücke, läuft aber nur unter Linux, macOS und WSL2 (nicht unter normalem Windows). Unter Windows hilft stattdessen die CI-Vorlage `vorlagen/ci-github.yml`: GitHub prüft bei jedem Push die Tests und Schranken auf einem Rechner, an den kein Agent herankommt.

## 10a.1 Langer Auftrag über mehrere Tage (seit 3.67)

**Starten:** Schreib es in den Auftrag, z. B. `/dev-team:auftrag Ich brauche eine Stundenerfassung für 12 Leute mit Monatsauswertung. Mehrtägig: bau drei Tage durch, bis es fertig ist.` Die Wörter „mehrtägig“, „drei Tage durch“, „über mehrere Tage“ oder „Budget: lang“ schalten den Kostenwächter auf die Stufe **lang**: bis zu 200 Agentenläufe statt 25 bzw. 60, harte Obergrenze 300. Ohne diese Wörter bleibt alles wie gehabt: Ein normaler Auftrag wird nie zum langen. Das Team hält dein Ziel in `docs/ZIEL.md` fest (mit `Budget: lang`) und meldet bei 25, 50 und 75 % „Abschnitt sichern“.

**Was nach dem 5-Stunden-Limit passiert:** Das Limit beendet die Sitzung mitten in der Arbeit. Weil das Team nach jedem Abschnitt den Stand sichert (Übergabe mit nächstem Schritt und offenen Paketen, Status, Haken im Ziel; committet und gepusht), geht nichts verloren. Sobald das Limit zurückgesetzt ist, öffnest du das Projekt und schreibst **„weiter“**. Der Sitzungsstart zeigt dann den Kasten „Weitermachen“: nächster Schritt, offene Pakete, vom Limit abgebrochene Agenten, Budget. Das Team arbeitet dort weiter, ohne dich etwas zu fragen.

**Automatisch weiterlaufen lassen (geplante Aufgaben):**
- **Cloud-Sitzung:** Das Team legt mit dem Start einen stündlichen Weck-Termin in dieselbe Sitzung an und sagt dir das. Er steht in `docs/ZIEL.md`. Solange das Limit gilt, scheitert der Termin. Danach weckt er die Sitzung, und sie arbeitet weiter. Bei `Status: erfüllt` löscht er sich selbst. Er läuft nur im Abo, Geld kostet er nicht extra. Abschalten: in claude.ai unter den geplanten Aufgaben löschen oder „stopp“ schreiben.
- **Selbst einrichten** (wenn das Team kein Werkzeug dafür hat): in claude.ai bzw. der Claude-App unter „Geplante Aufgaben“ eine Aufgabe für dieses Projekt anlegen, alle 1–2 Stunden, Text: `weiter – lies docs/ZIEL.md; Status erfüllt → nichts tun und diese Aufgabe löschen`. Am Laptop hält `/loop 60m weiter` die offene Sitzung in Gang, solange Claude Code läuft und der Laptop wach ist.
- Ohne Weck-Termin passiert nach dem Limit nichts von selbst. Es kostet aber auch nichts, und „weiter“ genügt.

## 10b. Rechte: Veröffentlichen ohne dreimal Bestätigen (seit 24.11.2026)
**Steht im Auftrag, dass etwas online soll** („… und stell es online“, „auf Cloudflare“, „ausliefern“, „veröffentlichen“), dann wird es gebaut, geprüft und **ohne weitere Rückfrage** veröffentlicht, sobald alle Prüfungen grün sind. Seit 3.58 gibt es dafür **eine** Veröffentlichen-Sperre für alles (Dev-Team, Website, Spiel, CI): Ohne Rückfrage geht etwas nur online, wenn (1) die Prüfung für genau diesen Stand grün ist und (2) dein Satz vorliegt (`veroeffentlichen.md` mit der Zeile `Simon: „…“`). Ohne grüne Prüfung ist es gesperrt, ohne deinen Satz fragt Claude Code nach. Seit 3.59 gilt bei Projekten auf GitHub zusätzlich: Veröffentlichen und Zusammenführen nach `main` gehen nur, wenn der Prüflauf auf GitHub (`.github/workflows/dev-team.yml`, legt das Team beim Einrichten an) für genau diesen Stand grün ist. Diesen Nachweis kann kein Agent selbst schreiben.

Damit wirklich nichts nachfragt, braucht es einmalig zwei Dinge:
1. **Cloudflare-Zugang:**
   - **Cloud-Sitzung:** In den Einstellungen der Umgebung ein Network secret für `api.cloudflare.com` anlegen (Bearer-Token, nur mit dem Recht „Workers bearbeiten“).
   - **Eigener Rechner:** einmal `npx wrangler login`.
   - Den Token nie in den Chat schreiben.
2. **Claude Code selbst (seit 3.26):** `/dev-team:einrichten`, Schritt 4a, trägt die Vorlage `benutzer-autonom.json` in `~/.claude/settings.json` ein: auto mode, deine Umgebung (GitHub roelzer, eigenes Cloudflare), eigene `wrangler deploy` ohne Rückfrage, `wrangler secret` mit Rückfrage, `wrangler delete` verboten, automatische Updates. Sicher bleibt es durch die **Deploy-Sperre**: Sie lässt einen Deploy nur durch, wenn die Test-Schranke für genau diesen Commit grün war und nichts Ungespeichertes herumliegt.
3. **Prüfen, was noch fehlt:** `/dev-team:einrichten`, Schritt 4b (Einrichtungs-Check mit Befehl je Punkt).

Nie automatisch, auch nicht laut Auftrag:
- Veröffentlichen mit roter oder veralteter Prüfung,
- App Store und Play Store (brauchen deine Konten),
- Löschen echter Daten,
- neue laufende Kosten.

## 10c. Neu in 3.26: gemessen, autonom, nichts geht verloren
- **Messung:** `plugins/dev-team/evals/` – sechs feste Testaufträge, jeweils mit und ohne Dev-Team (`claude plugin eval plugins/dev-team …`, Befehl in der README dort). Neue Regeln bleiben nur, wenn sie messbar etwas bringen.
- **Beim Sitzungsstart** meldet das Team: veraltetes Claude Code oder Dev-Team (mit Befehl), und Zweige mit Arbeit, die nicht auf `main` ist (Zweig-Alarm).
- **Nichts geht verloren:** Jeder gepushte Zweig bekommt sofort einen Entwurfs-Pull-Request, Zwischenstände (ZIP, Vorschau) gibt es nur von dort.
- **Geheimnis-Sperre:** `.env`, Schlüssel und `secrets/` werden nie gelesen oder in den Chat geschrieben, auch nicht auf Wunsch.
- **Kaufen oder bauen:** Bei Programmen für Betriebe sagt das Team zuerst, was es fertig gibt, und baut die Lücke.
- **Lange Läufe:** `docs/features.json` mit „bestanden: ja/nein“ je Anforderung, umgeschaltet nur mit Beleg.
- **Seit 3.35: Werkzeug oder App.** Kleine Werkzeuge sind in etwa 30 Minuten fertig, ohne Prüfrunden; Apps werden erst kurz geplant und dann wasserdicht gebaut. **Seit 3.51 „Leicht“:** Werkzeuge und kleine Apps baut der Projektleiter selbst, danach prüft genau ein frischer Reviewer (Kodierung, kaputte Eingaben, deutsche Zahlen, Zeitzone) und er behebt die Befunde mit Test – im Pilot so gut wie das volle Team, zu einem Drittel der Kosten. Das volle Team kommt bei großen Apps, Geld- oder Fachwerten, Kundendaten oder auf dein Wort. Neue Online-Projekte legt das Team selbst bei Cloudflare an (Skill `online-stellen`), auch über Jack.
- **Seit 3.34: kurz planen, in 5 Minuten zeigen, dann allein.** Höchstens 4 kurze Fragen zum Anklicken, nach 5 Minuten ein Prototyp mit 2–3 optischen Vorschlägen und einer Uhrzeit, bis wann das Ergebnis da ist – dann arbeitet das Team stundenlang allein.
- **Seit 3.31: erst zeigen, dann bauen.** Nach spätestens 15 Minuten siehst du einen anklickbaren Entwurf, danach alle 30 Minuten einen neuen Stand. Bis du „passt“ sagst, baut der Projektleiter allein und schnell; das Prüfteam kommt erst beim Fertigmachen.
- **Seit 3.30: keine Freigabe-Zeilen mehr.** Harmlose Schritte (Tests, git auf Arbeitszweigen, Team-Skripte) laufen ohne Nachfrage; fachliche Freigaben gibst du mit einem Ja im Chat, die Zeile trägt das Team ein.
- **Seit 3.29: Updates kommen in jedem Projekt an.** Jedes Projekt zieht beim Öffnen selbst nach; `/dev-team:projekte-aktualisieren` bringt alle Projekte auf einmal auf den neuen Stand.
- **Seit 3.28: Über Nacht weiter, nichts vergessen.** Jede deiner Anweisungen wird ein Haken in `docs/ZIEL.md` (im Repo, übersteht Neustarts). Jede neue Sitzung arbeitet ein offenes Ziel sofort weiter; in der Cloud weckt ein stündlicher Termin die Sitzung, bis alles erledigt ist.
- **Seit 3.27: Erst aufhören, wenn das Ziel erfüllt ist.** Dein Ziel steht in `.dev-team/ziel`; das Team hört erst auf, wenn alles auf `main` ist und jede Lektion bei allen Agenten angekommen ist (Gehirn oder Plugin). Nur was wirklich nur du kannst, steht danach unter „Nur Simon“.

## 11. Senior-Qualitätsregeln und Grenzen der Autonomie

- Gebaut wird eigenständig, aber auf einem eigenen Branch; nach `main` führt der Projektleiter erst am Ende zusammen, wenn alles grün ist (liefert `main` automatisch aus, nur mit deiner Erlaubnis aus der Startfreigabe). Kein Löschen, keine Datenbank-Migration, kein Release, keine Schlüssel in der Sitzung und keine Daten an externe Dienste ohne dein Ja. Die vollständige Liste steht im Grundgesetz („Grenzen der Autonomie“).
- Technische Grenzen: höchstens drei Entwickler und drei Prüfer gleichzeitig, jeder mit Schrittobergrenze, Nachbesserung höchstens fünf Runden. Große Aufträge werden in Meilensteine mit höchstens 5 Paketen geteilt; deine Freigabe gilt für alle, angehalten wird nur bei Rot oder harten Stopps. Der Stand steht in Dateien (`docs/STATUS.md`), damit nach `/clear` nichts verloren geht.
- Gibt dein Auftrag eigene Phasen vor („nur analysieren, noch nichts ändern“), gilt das vor dem Standardablauf.
- Selbstprüfung des Plugins: `bash plugins/dev-team/scripts/pruefe-plugin.sh` (findet widersprüchliche Namen, tote Verweise, uneinheitliche Versionen, Abweichungen zwischen `team.json` und den Agentendateien und führt die Plugin-Tests aus).

- Die Projektleitung bleibt für Integration und Abschluss verantwortlich, auch wenn Spezialisten prüfen.
- Kritische oder hohe Sicherheits-/Datenintegritätsbefunde blockieren die Freigabe.
- Nur tatsächlich ausgeführte Tests gelten als ausgeführt; nicht geprüfte Punkte werden offen benannt.
- Bestehende Referenzwerte und Tests werden nicht stillschweigend angepasst, um grüne Ergebnisse zu erhalten.
- Für neue Rollen und die präzisierte Pipeline siehe `plugins/dev-team/TEAM-PROTOKOLL.md` und `plugins/dev-team/CHANGELOG.md`.

## 12. Gut zu wissen

- **Arbeit:** Code, den du für deinen Arbeitgeber baust, gehört in der Regel dem Arbeitgeber. Nichts davon in deinen privaten Baukasten übernehmen.
- **Fremde Plugins** nie direkt aus Videos installieren. Erst `/recherche:scout check`.
- **Tokens:** Rat und Recherche kosten spürbar mehr. Deshalb die Stufen nutzen und nach jeder Aufgabe `/clear`.
- **Grenzen:** Alle Agenten sind Claude. Mehrere Instanzen haben ähnliche blinde Flecken. Das Team mildert das mit unterschiedlichen Modellen, Werkzeugen ohne KI (Tests, Linter, Scanner) und verdeckten Tests. Die stärkste Absicherung bleiben deine Referenzfälle, die von dir bestätigten Fachregeln und eure gegenseitige Abnahme vor Kundenauslieferungen.
- **Parallele Entwickler** sparen Zeit nur bei wirklich unabhängigen Paketen. Eine Studie von 2026 (CAID) fand das beste Ergebnis bei etwa vier parallelen Entwicklern; mit mehr wurde es wieder schlechter. Wir starten vorsichtig mit **höchstens drei** und erhöhen erst, wenn die eigenen Messwerte (`.dev-team/kennzahlen.jsonl`) es rechtfertigen. Kollidieren zwei beim Zusammenführen, wird das Paket neu gebaut, nicht von Hand geflickt. Das kostet Tokens; der Pragmatiker prüft vorher, ob sich die Parallelität lohnt.


## Website-Bauer einrichten (einmal je Projekt)

Der Website-Bauer (`/dev-team:website`, seit 3.58 im Dev-Team) ist **in der Probearbeit**, also noch nicht eingestellt. Er baut statische Seiten nur mit kostenlosen Werkzeugen.
1. **Node** muss da sein (Windows: `winget install OpenJS.NodeJS.LTS`).
2. **Playwright** für Bildschirmfotos und das Prüfskript, einmal im Projektordner (PowerShell):
   ```
   npm i -D playwright
   npx playwright install chromium
   ```
3. **Ansehen:** Der Website-Bauer startet am Ende eine Vorschau. Öffne sie auf deinem Laptop und scroll einmal durch. Nur dort sieht man, ob es flüssig läuft.
4. **Veröffentlichen:** nur mit grüner Prüfung und deinem Satz (im Auftrag oder dein Ja nach der Vorschau). Dann kostenlos über Cloudflare, einmalig `npx wrangler login`.

**Was er nie tut:** fremde Server in die Seite einbauen (Google Fonts, Tracker, CDNs), Kunden, Zahlen oder Bewertungen erfinden, Dateien von fremden Seiten übernehmen oder ohne dein Ja veröffentlichen.

## Video-Editor einrichten (einmal je Rechner)

Der Video-Editor (`/dev-team:video`, seit 3.58 im Dev-Team, bei schwacher Hardware zurückgestellt) arbeitet nur mit kostenlosen Werkzeugen auf deinem Rechner.
1. **Programme** (Windows, in PowerShell):
   ```
   winget install OpenJS.NodeJS.LTS
   winget install Gyan.FFmpeg
   winget install Python.Python.3.12
   ```
   Danach VS Code neu starten. HyperFrames lädt der Video-Editor beim ersten Mal selbst, in einer festen Version.
2. **Python-Pakete** für Messung und Untertitel:
   ```
   py -3 -m pip install numpy faster-whisper
   ```
3. **Musiksammlung** (einmalig, ca. 30 Minuten): Lege den Ordner `%USERPROFILE%\.roelz-video\musik\` mit Unterordnern `ruhig`, `positiv`, `filmisch`, `warm`, `dezent` an.
   - Lade je Stimmung 5–10 Stücke von **pixabay.com/music** oder **mixkit.co/free-stock-music** (kostenlos, kommerziell erlaubt, ohne Namensnennung). Nur von Hand, nicht per Programm, das verbieten beide.
   - Schreib in jeden Ordner eine `LIZENZEN.md` mit Titel, Urheber, Quelle (Link) und Lizenz.
   - Keine Musik aus Charts, YouTube oder Spotify und nie Stücke mit „NC“ (nicht kommerziell).
4. **Stimmen (optional, für Sprecher und Charakterstimmen):** `py -3 -m pip install pocket-tts` (schnell). Für Charakterstimmen mit Gefühl zusätzlich `py -3 -m pip install voxcpm`. Ohne NVIDIA-Grafikkarte ist es langsam (etwa 5 Minuten für 30 Sekunden Sprache), der erste Start lädt etwa 5 GB. Deine eigene Stimme nur mit deiner Einwilligungsdatei, fremde Stimmen nie.
5. **Prüfen:** In Claude Code `/dev-team:video mach mir ein 10-Sekunden-Testvideo`. Der Video-Editor prüft beim Start selbst, ob Node und ffmpeg da sind.

**Was er nie tut:** etwas bezahlen, hochladen oder teilen (auch nicht auf Zuruf), Telemetrie senden, Originale verändern oder Musik ohne Lizenz verwenden. Eine Sperre blockt bekannte Befehle dafür.
