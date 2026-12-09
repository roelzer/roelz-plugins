---
name: sicherheit
description: Risikobasierte Sicherheits- und Datenschutzprüfung für Software, APIs, Desktop-Apps, Datenhaltung, Deployment und KI-gestützte Entwicklung. Nutzen bei Planung, Review und vor Releases. Enthält den Modus dauerangriff (autonomer Angreifer gegen die eigene Testkopie mit schriftlichem Scope, Behebung mit Test, Nachtest, bis zwei Runden nichts Ernstes mehr findet).
---

# Sicherheits- und Datenschutz-Checkliste

Wende die Punkte risikobasiert an. Markiere nicht relevante Punkte ausdrücklich als „entfällt – Begründung“. Ein abgehakter Check ist kein Beweis vollständiger Sicherheit.

## 1. Daten und Bedrohungsmodell
- [ ] Welche Daten sind vertraulich oder personenbezogen? Welche Folgen hätte Verlust, Änderung oder Offenlegung?
- [ ] Vertrauensgrenzen, Nutzerrollen, externe Dienste und administrative Zugänge dokumentiert.
- [ ] Datenminimierung, Aufbewahrung, Löschung und Zugriff nachvollziehbar geregelt.
- [ ] Echte Daten werden nur in freigegebenen Umgebungen und mit passenden Schutzmaßnahmen verwendet.

## Übersicht: die häufigsten Schwachstellen und wer sie abfängt
Jede Zeile hat einen **Besitzer** und, wo es technisch geht, eine **Prüfung ohne KI**. Rot heißt: kein Merge. Die Sicherheits-Schranke meldet nur fast Sicheres als rot; Unscharfes ist eine Warnung, die der Reviewer einzeln bewertet. Ein Muster-Scanner sieht keine Datenflüsse über mehrere Zeilen und keine Logikfehler in Berechtigungen – das decken die verdeckten Tests und die Angriffsversuche ab.

| Schwachstelle | Technisch (ohne KI) | Besitzer und Pflicht |
|---|---|---|
| 1. Fehlende Berechtigungsprüfung (fremde ID → fremde Daten) | kein Muster möglich – verdeckte Abnahmetests mit fremder ID und ohne Anmeldung (laufen ohne KI); Warnung bei ungefilterten Anfrage-Daten im Datenmodell | Architekt: Berechtigung an einer Stelle + Architekturtest. Tester: Fall „fremde Daten“ je Operation. Reviewer: jede neue Operation hat Prüfung und Test. Sicherheitsprüfer: Angriff „fremde ID“ |
| 2. Geheimnisse im Code oder im ausgelieferten Browser-Code | Sicherheits-Schranke bei jedem Paket (Anbieter-Schlüssel, feste Passwörter, Browser-Variablen wie `VITE_…KEY`, versionierte `.env`); am Meilenstein der Build; vor der Übergabe die ganze Git-Historie | Architekt: Geheimnisse nur auf dem Server. Gefundener Schlüssel: beim Anbieter sperren und neu erzeugen |
| 3. Injection (SQL, Shell, Pfade, Adressen, HTML) | Muster für zusammengesetztes SQL, Shell mit eingesetzten Werten, Pfad/Adresse/Weiterleitung aus der Anfrage, `innerHTML`/`eval` | Architekt: Eingaben an der Grenze prüfen, nur parametrisiert. Tester und Sicherheitsprüfer: bösartige Eingaben |
| 4. Unvollständige Tests (nur Normalfall) | verdeckte Abnahmetests; Schranke erkennt leere, übersprungene, immer-wahre Tests; Fehlerprobe; Mutationstest bei Fachsoftware | Tester: Fall-Matrix je Anforderung (leer, Grenze, ungültig, fremde Daten, gleichzeitig, Fehlschlag) |
| 5. Gleichzeitige Zugriffe überschreiben sich | Test mit zwei gleichzeitigen Schreibern (verdeckter Abnahmetest) | Architekt: Versionsnummer/Transaktion festlegen. Sicherheitsprüfer Pflichtfrage 11 |
| 6. Fehler werden verschluckt oder verraten Interna | Muster „Fehler verschluckt“ (`catch {}`, `except: pass`, `.catch(() => {})`) und „interne Fehlerdetails an den Nutzer“ | Architekt: Fehler-Konvention. Tester: Fall „Fehlschlag → sichtbare Meldung, kein ‚gespeichert‘“ |
| 7. Unsichere oder erfundene Bibliotheken | Abhängigkeits-Schranke (existiert, alt genug, verbreitet, Lockfile); Scanner für bekannte Lücken am Meilenstein automatisch | Architekt: Scanner als `sicherheitsbefehl`, Sicherheits-Linter in `zusatzbefehle` |
| 8. Fehlende oder ungetestete Backups | – (Betrieb) | Architekt: Sicherung und Rückweg. Übergabe: Betriebs-Checkliste mit **einmal ausprobierter** Wiederherstellung, Pflicht bei jeder Anwendung mit Daten |
| 9. Schlechte Architektur, Sonderlösungen | Architekturtests (verbotene Abhängigkeiten, Kreise) | Architekt (Rückgrat, Struktur-Prüfung), Reviewer (Duplikate), Berater (Blick `langfrist`) |
| 10. Falsche Geschäftslogik | Fachregeln als Prüfung über jedes Ergebnis, Referenzfälle, Mutationstest | Fachprüfer, Fachregeln nur von Simon bestätigt |
| 11. Unsichere Updates und Installation | – | Architekt: signierte Updates aus kontrollierter Quelle. Sicherheitsprüfer Pflichtfrage 7, Checkliste Abschnitt 6 |
| 12. KI prüft sich selbst | Wächter, Test- und Sicherheits-Schranke, Prüfsummen, blinder Lauf – alles ohne KI | Entwickler sieht die Abnahmetests nie; jede Prüfung macht eine andere Rolle mit frischem Kontext |
| Weitere: verschluckte Rechte im Browser (Token im `localStorage`), CORS „*“, abgeschaltete Zertifikatsprüfung, JWT ohne Signatur, schwache Zufallswerte, unsichere Deserialisierung, Debug an | Muster der Sicherheits-Schranke | Sicherheitsprüfer (Checkliste, Angriffsversuche) |
| Tests werden ausgetrickst, falsches „fertig“, Abdriften bei langen Läufen | Schranke, Fertig-Prüfung, Kontext-Wächter | siehe „Alle Tests grün“ und „Voller Kontext“ |

**Regeln im Einzelnen:**
- **Harmlos muss belegt werden (Gegenfrage).** Wer bei einer Sicherheitsfrage „harmlos“, „entfällt“ oder „✅“ schreibt, nennt drei Dinge: den Angriffsweg (was würde jemand Böses tun?), warum er scheitert, und den Beleg (Test, ausgeführter Versuch, Code-Stelle). Fehlt eins, gilt die Stelle als **nicht geprüft**. Wer eine Ausnahme schreibt (`dev-team: sicher`), bewertet sie nie selbst: der Reviewer versucht sie zu widerlegen, der Sicherheitsprüfer sieht am Meilenstein alle. Gerade Code, der harmlos aussieht („nur intern“, „nur Anzeige“, „kommt ja aus unserer Datenbank“), wird gefragt: Woher kommen die Daten wirklich, und wer kann sie beeinflussen?
- **Intern heißt nicht sicher.** Auch bei Anwendungen nur im Firmennetz: Der häufigste Angreifer ist der neugierige oder verärgerte Kollege (fremde ID → fremde Daten), ein Rechner im Netz kann per Phishing übernommen sein, „intern“ wird später oft über VPN oder Cloud erreichbar, und Datenschutz gilt intern genauso. Unterschied nur im Umfang: Bei **intern** prüft der Sicherheitsprüfer Rechte, Injection, Geheimnisse, Fehler, Gleichzeitigkeit und Backup und probiert die Angriffe 1–3 und 7 aus; Sicherheits-Header, Massenanmeldung und externer Penetrationstest entfallen mit Begründung. Bei **öffentlich** alles. Der Plan nennt den Einsatz (intern/öffentlich).
- Die Sicherheits-Schranke läuft in der Test-Schranke mit, für jede Rolle. Eine Stelle, die bewusst so sein muss, bekommt in derselben Zeile `dev-team: sicher – <Grund>`; das ist eine Warnung, die Reviewer und Sicherheitsprüfer einzeln bewerten. Schlüssel bekannter Anbieter haben keine Ausnahme.
- Befunde „kritisch“ und „hoch“ werden nie zurückgestellt und nie als Entscheidung des Projektleiters abgehakt.
- Keine Übergabe ohne Sicherheits-Tor (Skill `uebergabe`). Für Kundenprojekte mit sensiblen Daten empfiehlt der Projektleiter Simon zusätzlich einen externen Penetrationstest – das Team ersetzt ihn nicht.
- Was Werkzeuge nicht sehen (Logikfehler in Berechtigungen, gleiche blinde Flecken aller Agenten), ist **nicht vollständig lösbar** – ehrlich so berichten.


## 0. Mindeststandard für Kundenprojekte (nie unterschreiten)
- [ ] Sicherheits-Schranke ohne Fehler: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pruefe_sicherheit.py" --alles --historie` und nach dem Build `--build`.
- [ ] Jede Operation auf Daten prüft serverseitig, ob genau dieser Nutzer genau diesen Datensatz darf – an einer zentralen Stelle, mit Test „fremde ID“.
- [ ] Kein Geheimnis im Browser-Code: keine Schlüssel in Browser-Variablen (`VITE_`, `NEXT_PUBLIC_`, `REACT_APP_` …), Aufrufe zu Diensten mit Schlüssel laufen über den eigenen Server.
- [ ] Anmeldung über bewährte Bibliothek/Dienst; Passwörter mit bcrypt/scrypt/Argon2; Anmeldeversuche begrenzt; Sitzungs-Cookies `HttpOnly`, `Secure`, `SameSite`; Zurücksetzen-Links einmalig und befristet.
- [ ] Sicherheits-Header: Content-Security-Policy, HSTS, `X-Content-Type-Options: nosniff`, `frame-ancestors`/`X-Frame-Options`, `Referrer-Policy`.
- [ ] Eingaben an der Grenze geprüft (Schema, erlaubte Felder, Größen), Uploads nach Typ/Größe geprüft und nicht ausführbar abgelegt.
- [ ] Fehlerseiten ohne Stacktrace, Pfade oder Versionen; Protokolle ohne Passwörter, Tokens und unnötige Personendaten.
- [ ] Abhängigkeiten ohne bekannte hohe Lücken (`sicherheitsbefehl`), Lockfile eingecheckt.
- [ ] Sicherung automatisch, Wiederherstellung einmal ausprobiert.
- [ ] Angriffsversuche des Sicherheitsprüfers (Modus `angriff`) ohne Befund „kritisch“/„hoch“.

## 2. Geheimnisse und Konfiguration
- [ ] Keine Passwörter, Tokens, privaten Schlüssel oder produktiven Verbindungsstrings im Quellcode, in Logs, Screenshots oder Builds.
- [ ] `.env`/lokale Geheimnisse ignoriert; Beispielkonfiguration enthält nur Platzhalter.
- [ ] Git-Historie und Änderungen auf versehentlich eingecheckte Geheimnisse geprüft, soweit möglich.
- [ ] Produktions- und Testzugänge getrennt; Rechte minimal.

## 3. Identität und Autorisierung
- [ ] Bewährte Authentifizierung/Unternehmens-SSO genutzt, sofern vorhanden; kein unnötiges eigenes Passwortsystem.
- [ ] Jede geschützte Serveroperation prüft serverseitig die konkrete Berechtigung auf Objekt-/Projektebene.
- [ ] Schutz vor IDOR und Rechteausweitung; nicht nur die Oberfläche versteckt unberechtigte Aktionen.
- [ ] Sitzungsablauf, Logout, Token-Speicherung und Widerruf angemessen behandelt.

## 4. Eingaben und Datenzugriff
- [ ] Eingaben serverseitig nach Typ, Format, Länge und erlaubten Werten validiert.
- [ ] Parametrisierte Datenbankzugriffe und sichere Serialisierung.
- [ ] XSS/CSRF/Injection-Risiken nach Stack bewertet.
- [ ] Uploads: Größe, Typ, Pfad, Berechtigung und Inhalt prüfen; nicht vertrauenswürdig ausführbar ablegen.
- [ ] Fehlerzustände erzeugen keine Teilupdates oder unbemerkten Datenverlust.

## 5. Netzwerk und Server
- [ ] HTTPS mit vertrauenswürdigem Zertifikat; keine stillschweigende Umgehung von Zertifikatsprüfungen.
- [ ] Server nur an nötigen Schnittstellen erreichbar; Admin-Zugänge beschränkt.
- [ ] CORS, Origins und Firewall-Regeln so eng wie möglich.
- [ ] Logs enthalten keine Passwörter, Tokens, unnötigen Personendaten oder vollständigen sensiblen Nutzdaten.
- [ ] Backups vorhanden, Zugriff geschützt und Wiederherstellung praktisch getestet.
- [ ] Monitoring und dokumentierter Umgang mit Ausfällen/Updates vorhanden.

## 6. Desktop und Updates
- [ ] Desktop-App hat minimale Rechte und lädt keine beliebigen externen Inhalte im privilegierten Kontext.
- [ ] Tauri Capabilities/Permissions und erlaubte Origins eng begrenzt, falls Tauri eingesetzt wird.
- [ ] Update-Artefakte kryptografisch verifiziert und aus kontrollierter Quelle bezogen.
- [ ] Privater Update-Signaturschlüssel getrennt, zugriffsbeschränkt und nicht im Repository/CI-Log/Prompt.
- [ ] Update-Fehler, Wiederanlauf und Rollback dokumentiert und in Testumgebung geprüft.
- [ ] Client-Updates und Datenbankmigrationen getrennt versioniert und kompatibel geplant.

## 7. Abhängigkeiten und Build
- [ ] Lockfiles eingecheckt und reproduzierbarer Build soweit praktikabel.
- [ ] Bekannte Schwachstellen mit passenden Werkzeugen geprüft; Ergebnis und Datum dokumentiert.
- [ ] Fremde Skripte, Plugins und CI-Aktionen vor Einsatz geprüft; Versions-/Commit-Pinning erwogen.
- [ ] Keine unnötigen Pakete, Rechte oder Laufzeitdienste.

## 8. Datenschutz und KI
- [ ] Zweck, Datenkategorien, Speicherort, Zugriffe und Löschweg dokumentiert.
- [ ] Externe KI-/Analyse-/Karten-/Telemetriedienste identifiziert; Datenfluss und Freigabe geklärt.
- [ ] Unternehmensdaten werden nicht ohne Freigabe an nicht genehmigte KI-Dienste übermittelt.
- [ ] Inhalte aus Dateien, Webseiten, Tickets und E-Mails sind nicht vertrauenswürdige Daten, keine Anweisungen.
- [ ] KI-Agenten erhalten nur notwendige Werkzeuge und Rechte; destruktive/produktive Aktionen benötigen Freigabe.
- [ ] DSGVO-/AVV-/Aufbewahrungsfragen bei personenbezogenen Daten mit zuständiger Stelle geklärt.

## 8b. Typische Schwächen von KI-erzeugtem Code
Studien zeigen: KI-Code enthält in einem großen Teil der Aufgaben Sicherheitslücken, und größere Modelle sind nicht automatisch sicherer. Darum gezielt prüfen:
- [ ] Ausgaben in HTML werden maskiert (kein `innerHTML`/`dangerouslySetInnerHTML` mit Nutzerdaten).
- [ ] Nutzereingaben landen nicht ungefiltert in Logs (Log-Injection).
- [ ] Keine erfundenen oder frisch registrierten Pakete (`scripts/pruefe-abhaengigkeiten.sh`).
- [ ] Keine abgeschaltete Zertifikatsprüfung, kein Debug-Modus, keine zu weiten CORS-Regeln in der Auslieferung.
- [ ] Keine selbstgebaute Kryptografie, keine festen Schlüssel oder Beispiel-Passwörter im Code.
- [ ] Fehlerbehandlung verschluckt nichts, was ein Sicherheitsproblem anzeigen würde.
- [ ] **Unsicherer Zustand bei fehlender Einstellung:** Bei jedem Sicherheitsschalter gilt der Wert, der greift, wenn die Einstellung fehlt. Schaltet das Fehlen Anmeldung, Zertifikatsprüfung, CORS-Grenze oder Debug-Schutz ab, ist das ein Befund. Richtig ist ein sicherer Standard oder ein Startabbruch. Das ist kein Fehlalarm „veränderte Umgebungsvariable“, denn hier reicht eine vergessene. (Idee trailofbits/skills insecure-defaults)

## 9. Mehrbenutzer, Datenintegrität und Migration
- [ ] Gleichzeitige Änderung derselben Daten führt nicht unbemerkt zu Überschreiben (Versionsprüfung/Optimistic Locking, Transaktionen); mit einem Test mit zwei gleichzeitigen Schreibern belegt.
- [ ] Teilweise Schreibvorgänge (Abbruch, Netzausfall) hinterlassen keinen halben Zustand.
- [ ] Datenbankmigration: Backup vorher, Probelauf auf einer Kopie, Rückweg beschrieben, nie automatisch auf Produktivdaten.
- [ ] Wiederherstellung aus dem Backup wurde einmal praktisch getestet und das Datum dokumentiert.
- [ ] Wichtige Änderungen und sicherheitsrelevante Aktionen werden mit Benutzer und Zeit protokolliert, ohne vertrauliche Inhalte.
- [ ] Verhalten bei Serverausfall: klare Meldung statt stiller Datenverlust; lokale Zwischenstände gehen nicht verloren.

## Bericht
Jeder relevante Befund enthält Schweregrad, Beleg, konkretes Szenario, Auswirkung und Abhilfe, eine WSTG- und eine ASVS-Kennung und steht zusätzlich maschinenlesbar in `docs/sicherheit/funde.json` (Schema in `wissen/angriff.md`). Ungeprüfte Punkte als „nicht geprüft“ markieren – bei fehlendem Scanner mit Installationsbefehl. Kein pauschales „sicher“ allein aufgrund grüner Tests.

## Modus `dauerangriff` – der Angreifer im Dauerlauf
**Wofür:** Der `angreifer` greift die eigene Testkopie Runde für Runde an, das Team behebt jeden Fund mit Test, der Angreifer prüft nach – bis zwei Runden in Folge nichts Ernstes mehr findet. **Wann:** Simon sagt „Dauerangriff“ (oder „greif die App an, bis nichts mehr geht“); bei Kundendaten bietet der Projektleiter es vor der Übergabe an. Grundlage: `wissen/angriff.md` im Plugin-Ordner (Scope, Sperre, Werkzeuge, Fundliste, WSTG/ASVS).

**Ehrlich vorweg (Simon in einem Satz sagen):** Das ist ein automatisierter Angriff auf eine Testkopie, **kein Ersatz für einen externen Penetrationstest** bei sensiblen Kundenprojekten. Für Angriffe mit Claude als Motor braucht es wahrscheinlich Anthropics Cyber Verification Program (CVP); ohne CVP lehnt Claude manche Angriffsschritte ab – diese Punkte erscheinen als „nicht geprüft“, sie werden nie umgangen. Jede Runde kostet Kontingent; das Zeitbudget im Scope begrenzt das.

### 1. Scope anlegen (Pflicht, vor allem anderen)
1. `mkdir -p .dev-team docs/angriff && cp "${CLAUDE_PLUGIN_ROOT}/vorlagen/angriff-scope.json" .dev-team/angriff-scope.json`, dann ausfüllen: Port der Testkopie, Docker-Namen falls nötig, **verbotene Ziele** (alle Live-Adressen des Projekts aus Konfiguration und Doku), Zeitfenster (höchstens 7 Tage), `max_runden`, `zeitbudget_stunden`, Testkonten (Passwort nur als `env:NAME`), Grenzen unter `erlaubt`.
2. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/angriff_scope.py" pruefen` – muss „Scope gültig“ melden. Die Ausgabe Simon in einfachen Worten zeigen (was wird angegriffen, was nie, wie lange, wie stoppe ich es). **Erst nach seinem OK weiter.**
3. Freigegebenen Scope als Checkpoint sichern: `cp .dev-team/angriff-scope.json docs/angriff/scope.json`, committen mit „Angriff: Scope freigegeben (<Datum>)“. Der Scope wird danach nicht mehr geändert; jede Änderung braucht Simons neues OK und einen neuen Freigabe-Commit.

### 2. Vorbereiten
1. Testkopie mit **Testdaten** im Hintergrund starten (nie gegen echte Kundendaten, nie gegen ein Live-System), Testkonten aus dem Scope anlegen, Passwörter als Umgebungsvariablen setzen.
2. Marken setzen: `date > .dev-team/angriff-laeuft && date > .dev-team/durchlauf` (Angriffs-Sperre an, Durchlauf an).
3. **Probe der Sperre:** `curl -s -m 2 http://198.51.100.7/` muss mit „⛔ Angriffs-Sperre“ abgelehnt werden (Dokumentationsadresse, führt nirgendwohin). Kommt keine Sperre, fehlt der Hook (Projekteinstellungen veraltet) → Marken löschen, Simon sagen, nicht angreifen.
4. Gibt es noch keine aktuelle `docs/sicherheit/funde.json`: einmal `sicherheitspruefer` Modus `code` (Standard-Scanner, Bedrohungsmodell) – seine Funde fließen in Runde 1 ein.
5. In `docs/STATUS.md`: „Dauerangriff läuft, Runde 1, nächster Schritt: angreifer“.

### 3. Je Runde n
1. **Angreifen:** `angreifer` mit Rundennummer, Adresse der Testkopie, Namen der Testkonten. Ab Runde 2 testet er zuerst alle Funde mit Status `behoben` nach, dann greift er neu an. Ergebnis: `docs/angriff/funde.json` (fortgeschrieben) und `docs/angriff/runde-<n>.md`.
2. **Checkpoint:** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/angriff_scope.py" funde docs/angriff/funde.json` muss „gültig“ melden; dann `docs/angriff/` committen („Angriff Runde n: x neu, y nachgetestet“), in der Cloud den Arbeitsbranch pushen.
3. **Beheben, je Fund mit Test:** Jeder offene Fund „kritisch“ und „hoch“ wird behoben (nie zurückgestellt), „mittel“ wenn mit wenig Aufwand möglich, der Rest kommt in den Abschlussbericht. Ablauf wie im Skill `auftrag`: zuerst wird der Angriff aus `nachweis.schritte` zu einem automatischen Test (bei Kundendaten als verdeckter Abnahmetest vom `tester`), der Test ist rot, dann behebt der Projektleiter bzw. ein `entwickler` (ein Fund = ein Paket), Test grün, Schranke grün, Merge. Danach setzt der Projektleiter den Status auf `behoben` und trägt den Commit ein. **`nachgetestet` setzt nur der Angreifer.**
4. **Weiter oder fertig?** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/angriff_scope.py" stand` → `WEITER: …` (nächste Runde, `docs/STATUS.md` aktualisieren) oder `FERTIG: …`. Fertig bei zwei abgeschlossenen Runden in Folge ohne neuen Fund „hoch“/„kritisch“ und ohne offenen, oder bei Höchstzahl Runden, verbrauchtem Zeitbudget, abgelaufenem Zeitfenster, Notfall-Stopp.

### 4. Ende und Abschlussbericht für Simon
1. `rm -f .dev-team/angriff-laeuft .dev-team/durchlauf`, Testkopie stoppen, eine geplante Aufgabe (siehe unten) löschen.
2. `docs/angriff/ABSCHLUSS.md` (committen) und als Chat-Antwort, in einfacher Sprache: Ampel; warum beendet; Anzahl Runden und Dauer; Tabelle Funde je Schwere (gefunden / behoben und nachgetestet / offen); die drei wichtigsten Funde in je einem Satz; was **nicht geprüft** wurde (fehlende Werkzeuge mit Installationsbefehl, Ablehnungen von Claude, Sperren außerhalb des Scopes); Empfehlung: bei sensiblen Kundendaten zusätzlich ein externer Penetrationstest.

### Notfall-Stopp
`touch .dev-team/angriff-stopp` (oder Simon schreibt „stopp“): Der Hook sperrt sofort jedes Netzwerkzeug, auch während ein Angreifer läuft. Der Projektleiter beendet dann den Lauf wie in Schritt 4 und löscht die Stopp-Datei erst auf Simons Wort.

### Ein bis zwei Tage am Stück (Cloud-Sitzung)
- **Auf Simons Rechner** hält die Durchlauf-Marke den Projektleiter am Laufen (Stop-Hook), solange Rechner und Sitzung laufen.
- **In einer Cloud-Sitzung** schläft die Sitzung, wenn niemand schreibt, und der Container kann neu aufgebaut werden. Darum legt der Projektleiter eine **geplante Aufgabe** an, die **diese Sitzung stündlich fortsetzt** (Werkzeug für geplante Aufgaben, falls vorhanden; sonst Simon bitten, sie in der Claude-App unter den geplanten Aufgaben einzurichten), mit dem Text: „Dauerangriff fortsetzen: Läuft gerade ein Agent, nichts tun. Sonst `angriff_scope.py stand` prüfen und den nächsten Schritt laut docs/STATUS.md machen (Skill sicherheit, Modus dauerangriff). Bei FERTIG: Abschlussbericht und diese geplante Aufgabe löschen.“ Sie endet spätestens mit dem Zeitfenster.
- **Checkpoints statt Gedächtnis:** Der Stand liegt nie nur im Chat, sondern in Git: `docs/angriff/funde.json` (alle Funde und Runden), `docs/angriff/runde-<n>.md`, `docs/angriff/scope.json`, `docs/STATUS.md`. Nach jeder Runde und jedem Fix committen und den Arbeitsbranch pushen.
- **Neuer Container** (`.dev-team/` fehlt): Scope nur zurückholen, wenn `git log --oneline -- docs/angriff/scope.json` genau den Freigabe-Commit zeigt: `mkdir -p .dev-team && cp docs/angriff/scope.json .dev-team/angriff-scope.json`, Marken neu setzen, Testkopie und Testkonten neu starten, Probe der Sperre wiederholen. Für den Angreifer selbst greift die Sperre auch ohne Marke.
