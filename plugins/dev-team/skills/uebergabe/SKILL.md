---
name: uebergabe
description: Übergabe eines fertigen Projekts an den Kunden – Sicherheits-Tor, Bedienungs- und Installationsanleitung, Änderungsliste, Abnahmeprotokoll, Wartung. Für Simon („Übergabe“) und für den Projektleiter am Ende eines Kundenauftrags oder vor einer Auslieferung; nicht für Sitzungsübergaben.
---

# Übergabe an den Kunden

Voraussetzung: Reviewer, Produktprüfer und (bei Risiko-Auslösern) Sicherheitsprüfer haben freigegeben, die Test-Schranke ist grün. Wenn nicht: zuerst `/dev-team:auftrag` abschließen.

**Sicherheits-Tor (Pflicht, nichts geht ohne):**
1. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pruefe_sicherheit.py" --alles --historie`, nach dem Produktions-Build zusätzlich `--build` – ohne Fehler. Ein Schlüssel in der Historie heißt: beim Anbieter sperren und neu erzeugen, bevor ausgeliefert wird.
2. `sicherheitsbefehl` aus `.claude/dev-team.json` grün (oder jede gemeldete Lücke mit Begründung, warum sie hier nicht ausnutzbar ist).
3. `sicherheitspruefer` Modus `angriff` gegen die lokal laufende Anwendung: 🟢, kein offener Befund „kritisch“ oder „hoch“.
   Öffentlich erreichbar: `node "${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/recht.mjs" <Build-Ordner>` ohne LÜCKE, jeder HINWEIS bewertet, die Zeile NICHT PRÜFBAR als Fragen an den Betreiber in die Übergabe.
   Verkaufte Software oder vernetztes Produkt: Seit 11.09.2026 müssen Hersteller aktiv ausgenutzte Lücken melden (Cyber Resilience Act: 24 Stunden Frühwarnung, 72 Stunden Meldung). Ob das Produkt darunter fällt, klärt der Betreiber mit seiner Kammer; in die Übergabe gehört, wer Lücken annimmt und wer meldet.
4. Ergebnis mit Datum in `docs/uebergabe/abnahmeprotokoll.md`.
5. Betriebs-App (wird von anderen installiert/betrieben): gültige Betriebsprobe nach `${CLAUDE_PLUGIN_ROOT}/skills/uebergabe/betriebsprobe.md`, erst wenn `installation.md` steht (die Schranke prüft es).

Du bist der Projektleiter und schreibst die Unterlagen in `docs/uebergabe/` selbst (Prozessunterlagen, kein Code).
Mit übergeben: `docs/DATENSCHUTZ.md` (bei Kunden- oder Personendaten Pflicht, Vorlage `vorlagen/datenschutz.md`, der Betreiber lässt sie prüfen) und `docs/FLUGSCHREIBER.md` (frisch erzeugt: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/flugschreiber.py"`).

Lege im Projekt den Ordner `docs/uebergabe/` an mit:

## 1. `bedienungsanleitung.md`
Für Nutzer ohne Fachwissen. Aufbau: Wofür ist das Tool? → Erste Schritte → die 3–5 häufigsten Abläufe Schritt für Schritt → Häufige Fehlermeldungen und was zu tun ist → Kontakt.
Kurze Sätze, keine Fachbegriffe. Wo Screenshots sinnvoll sind, Platzhalter `[Screenshot: …]` setzen.

## 2. `installation.md`
Für die IT des Kunden: Voraussetzungen (Windows-/Office-Version, Rechte), Installation, Konfiguration (welche Variablen, ohne echte Werte), Update, Deinstallation, Backup.

## 3. `aenderungen.md`
Version, Datum, was enthalten ist. Bekannte Einschränkungen ehrlich nennen.

## 4. `abnahmeprotokoll.md`
- Projekt, Version, Datum, Beteiligte
- Tabelle: jede Muss-Anforderung aus dem Lastenheft mit „erfüllt / nicht erfüllt / Anmerkung“
- Offene Punkte mit Frist
- Unterschriftsfelder Auftraggeber und Auftragnehmer
Hinweis an Simon: Die Abnahme ist rechtlich wichtig (u. a. Beginn der Gewährleistung und Fälligkeit der Rechnung). Die Vorlage einmal von einem Anwalt prüfen lassen.

## 5. `betrieb.md` – Betriebs-Checkliste (Pflicht im Profil `web` und bei jeder Anwendung, die Daten speichert)
Jeden Punkt mit ✅ / ❌ / entfällt (Grund). Offene ❌ gehen als Risiko an Simon, die Auslieferung entscheidet er.
- [ ] Domain und DNS auf ein Konto des Kunden (oder dokumentiert, wem sie gehören)
- [ ] HTTPS aktiv, Zertifikat erneuert sich automatisch
- [ ] Hosting-Standort (EU bei personenbezogenen Daten) und Vertrag/AV-Vertrag geklärt
- [ ] Backups automatisch, Wiederherstellung **einmal ausprobiert** (Datum) – bei Betriebs-Apps belegt durch `BETRIEBSPROBE.md`
- [ ] Überwachung: Benachrichtigung, wenn die Anwendung ausfällt (an wen?)
- [ ] Zugänge: Admin-Konten mit starkem Passwort/2FA, keine geteilten Zugänge, Liste wer Zugriff hat
- [ ] Geheimnisse nur in der Umgebung des Hosters, nicht im Repo
- [ ] Impressum und Datenschutzerklärung vorhanden und passend (Formulare, Cookies, eingebundene Dienste)
- [ ] Cookie-Einwilligung, falls nicht notwendige Cookies oder Drittdienste
- [ ] Update-Weg beschrieben: wer spielt Updates ein, wie wird zurückgerollt
- [ ] Abhängigkeiten auf bekannte Lücken geprüft (Sicherheitsbefehl aus `.claude/dev-team.json`, Datum)

## 6. Wartung
Kurzer Vorschlag für einen Wartungsvertrag: was enthalten ist (Updates, Fehlerbehebung, Reaktionszeit), was nicht. Keinen Preis festlegen – das entscheidet Simon.

Danach: Simon an die Nachkalkulation erinnern (geschätzte gegen tatsächliche Stunden), damit die nächste Schätzung genauer wird.
