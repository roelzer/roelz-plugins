# Angriff und Sicherheitsprüfung – Werkzeuge, Scope, Fundliste

Gilt für `sicherheitspruefer` (Scanner, Fundliste `docs/sicherheit/funde.json`) und `angreifer` (Dauerangriff, Fundliste `docs/angriff/funde.json`). Stand der Recherche: 01.12.2026.

## In einem Satz für Simon
Der Angreifer greift die **eigene Testkopie** der Anwendung so an, wie es ein echter Angreifer tun würde – aber nur Ziele, die Simon vorher schriftlich freigegeben hat (Scope), nie das Internet, nie ein Live-System, nie mit Last. Eine Sperre ohne KI (`scripts/angriff_scope.py`) prüft jeden Befehl, bevor er läuft. **Das ersetzt keinen Penetrationstest durch Fachleute** – bei Kundenprojekten mit sensiblen Daten empfiehlt das Team zusätzlich einen externen Test.

## Ehrlich: Was Claude angreifen darf (Cyber Verification Program)
- Für Angriffswerkzeuge mit Claude als Motor (auch Strix mit Claude) braucht es wahrscheinlich Anthropics **Cyber Verification Program** (CVP, support.claude.com/en/articles/14604842). Einzelpersonen bekommen dort „Defense Access“.
- Ohne CVP lehnt Claude echte Angriffsschritte teilweise ab. Das ist so gewollt. **Der Angreifer umgeht eine Ablehnung nie** (kein Umformulieren, kein „ist nur ein Test“, kein Aufteilen in harmlos wirkende Schritte). Er trägt den Punkt als „nicht geprüft – Claude hat den Schritt abgelehnt, Grund: …“ in die Fundliste (`nicht_geprueft`) ein und macht mit dem Nächsten weiter.
- Die Standard-Scanner (unten) laufen ohne KI und sind davon nicht betroffen.

## Profi-Ablauf (PTES, NIST SP 800-115, OWASP)
1. **Scope schriftlich** (Datei `.dev-team/angriff-scope.json`, Vorlage `vorlagen/angriff-scope.json`): erlaubte Ziele, verbotene Ziele, Zeitfenster, Höchstzahl Runden, Zeitbudget, Notfall-Stopp, Testkonten. Simon gibt ihn frei, bevor etwas passiert.
2. **Nur Testkopie mit Testdaten.** Nie echte Kundendaten, nie ein Live-System, nie ein fremder Server.
3. **Prüfraster:** OWASP Web Security Testing Guide (WSTG, Version 4.2) für das *Wie*, OWASP ASVS (Version 5.0) für das *Was muss gelten*. Jeder Fund bekommt eine WSTG- und eine ASVS-Kennung.
4. **Jeder Fund mit Nachweis:** Schritte zum Nachstellen, gekürzte Anfrage und Antwort, Schwere.
5. **Nachtest muss scheitern:** „behoben“ zählt erst, wenn derselbe Angriff jetzt nicht mehr klappt (Status `nachgetestet`).

## Scope-Datei `.dev-team/angriff-scope.json`
| Feld | Bedeutung |
|---|---|
| `projekt`, `freigegeben_von`, `freigegeben_am` | wofür und wer hat freigegeben |
| `testdaten_bestaetigt` | muss `true` sein: es ist eine Testkopie mit Testdaten |
| `ziele` | Liste `{"host", "ports", "zweck"}`. Erlaubt nur `localhost`, `127.0.0.1`, `::1`, Docker-Netz (`host.docker.internal`, Dienstnamen wie `app`, 172.16.0.0/12). Firmennetz (10.x, 192.168.x) nur mit `erlaubt.privates_netz: true`. Internet-Adressen machen den Scope ungültig. `ports` leer = alle Ports dieses Rechners. |
| `verbotene_ziele` | zur Sicherheit ausdrücklich verboten (Live-System des Kunden …), gilt auch für Unteradressen |
| `zeitfenster` | `von`/`bis` (z. B. `2026-12-02T08:00`), höchstens 7 Tage; außerhalb sperrt die Sperre |
| `max_runden`, `zeitbudget_stunden` | Ende des Dauerangriffs spätestens hier |
| `notfall_stopp` | wie man sofort anhält. Technisch: Datei `.dev-team/angriff-stopp` anlegen – dann sperrt der Hook jedes Netzwerkzeug |
| `testkonten` | `{"rolle", "benutzer", "passwort_aus": "env:NAME"}` – **nie das Passwort selbst** |
| `erlaubt` | `docker_netz` (Standard true), `privates_netz` (false), `sqlmap_tief` (false; erlaubt `--level 5`/`--risk 3`), `max_rate` (Anfragen/Sekunde), `max_parallel` (gleichzeitige Verbindungen), `max_schleife` (Wiederholungen in Schleifen) |

Prüfen: `python3 "<Plugin-Ordner>/scripts/angriff_scope.py" pruefen` (zeigt den Scope in einfachen Worten). Einen Befehl vorab testen: `… angriff_scope.py befehl "<Befehl>"`.

## Die Sperre (Hook `scripts/angriff-sperre.sh`)
- **Aktiv**, solange `.dev-team/angriff-laeuft` existiert, bei Notfall-Stopp und **immer für den Angreifer selbst** (auch in einem neuen Cloud-Container ohne Marke).
- **Sperrt** (mit Begründung): jedes Ziel außerhalb des Scopes in Befehlen von curl, wget, nuclei, sqlmap, ZAP, Strix, nmap, ffuf, httpx, hydra, nc und weiteren (auch in `docker run …`, `bash -c …`, `$( … )`, Proxy-Variablen, `--resolve`, Ziellisten-Dateien, Python-/Node-Einzeilern); Cloud-Metadaten-Adressen (169.254.169.254); Zahlenformen wie `2130706433`; Ziele in Variablen, die sie nicht auflösen kann; Lastwerkzeuge (hping3, slowloris, ab, wrk, siege …) immer; Raten und Parallelität über der Grenze; Endlosschleifen; sqlmap-Optionen, die Daten verändern oder den Rechner übernehmen; Werkzeuge, die fremde Dienste nach dem Ziel fragen (gau, subfinder, shodan …).
- **Angreifer zusätzlich:** schreibt nur in `docs/angriff/` (auch Umleitungen `>` und `tee`), kein Löschen, kein `git push`/`reset --hard`, kein `DROP TABLE`/`DELETE FROM`. Der Sicherheitsprüfer schreibt nur in `docs/sicherheit/`.
- **Ehrliche Grenze:** Die Sperre liest Befehle, sie ist keine Firewall. Ein Programm, das seine Adresse erst beim Laufen zusammenbaut, sieht sie nicht. Darum zusätzlich: nur lokale Testkopie, Scope, Zeitfenster, Notfall-Stopp. Eine Zielliste muss existieren, *bevor* der Befehl läuft, der sie liest (erst schreiben, dann im nächsten Befehl benutzen).
- SSRF-Tests: interne Adressen als **Nutzlast** (z. B. `curl -d '{"url":"http://169.254.169.254/"}' http://localhost:3000/fetch` oder in der Adresse als Parameter) sind erlaubt – die Verbindung geht ja an die eigene Anwendung.

## Werkzeuge (kostenlos) – nur wenn installiert, sonst „nicht geprüft“ mit Installationsbefehl
Versionen festschreiben (Lieferkette). Ausgaben nach `docs/sicherheit/` bzw. `docs/angriff/`.

| Werkzeug | Wofür | Aufruf (Beispiel) | Installieren |
|---|---|---|---|
| gitleaks | Geheimnisse in Code und Git-Historie | `gitleaks detect --source . --redact --no-banner --report-format json --report-path docs/sicherheit/gitleaks.json` | `brew install gitleaks` oder Docker `zricethezav/gitleaks` |
| osv-scanner | bekannte Lücken in Abhängigkeiten (Lockfiles) | `osv-scanner scan source -r . --format json > docs/sicherheit/osv.json` (Version 1: `osv-scanner -r .`) | `brew install osv-scanner` oder `go install github.com/google/osv-scanner/v2/cmd/osv-scanner@<Version>` |
| semgrep | gefährliche Code-Muster | `semgrep scan --config p/default --metrics=off --json -o docs/sicherheit/semgrep.json` | `pipx install semgrep` oder `brew install semgrep` |
| OWASP ZAP Baseline | passive Prüfung der laufenden App (Header, Cookies, Infos) | `docker run --rm --network host -v "$PWD/docs/sicherheit:/zap/wrk:rw" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://localhost:3000 -J zap-baseline.json -r zap-baseline.html -I` (Mac/Windows: `host.docker.internal` statt `localhost`, ohne `--network host`) | Docker |
| OWASP ZAP Full-Scan | aktive Angriffe (nur Angreifer, nur Testkopie) | wie oben mit `zap-full-scan.py` | Docker |
| nuclei | bekannte Schwachstellen-Muster | `nuclei -u http://localhost:3000 -rl 10 -c 5 -etags dos -jsonl -o docs/angriff/nuclei.jsonl` | `brew install nuclei` oder `go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@<Version>` |
| sqlmap | SQL-Injection gezielt an einem verdächtigen Parameter | `sqlmap -u "http://localhost:3000/api/x?id=1" --batch --level 1 --risk 1 --cookie "<Testkonto>"` | `pipx install sqlmap` |
| Strix | KI-Angreifer auf Code und laufende App (Apache-2.0, lokal mit Docker) | `strix -n --target ./` bzw. `strix -n --target http://localhost:3000` (`-n` = ohne Rückfragen) | `pipx install strix-agent`; braucht Docker und ein Sprachmodell (siehe CVP oben) |
| trivy | Container-Abbilder, Konfiguration | `trivy fs --scanners vuln,secret,misconfig .` | **nur eine feste, geprüfte Version** mit Prüfsumme der offiziellen Veröffentlichung; nie 0.69.4 (im März 2026 Schadsoftware) |

Nicht kopieren, nur nutzen: **Shannon** ist AGPL – nur als eigenes, getrenntes Programm laufen lassen, nie Code übernehmen. **trailofbits/skills** sind CC-BY-SA – installieren statt kopieren.

## Prüfraster: häufige Funde → WSTG / ASVS
WSTG-Kennungen sind genau (Version 4.2). Bei ASVS 5.0 die genaueste Anforderung nennen, die du im ASVS-Dokument nachgesehen hast; sonst das Kapitel (z. B. `V8`) – nie eine Nummer raten.

| Fund | WSTG | ASVS 5.0 (Kapitel) |
|---|---|---|
| Fremde ID → fremde Daten (IDOR) | WSTG-ATHZ-04 | V8 Autorisierung |
| Rechte umgehen / Admin-Funktion als Nutzer | WSTG-ATHZ-02 / WSTG-ATHZ-03 | V8 |
| Anmeldung umgehen, Zugriff ohne Anmeldung | WSTG-ATHN-04 | V6 Authentifizierung |
| Keine Sperre nach vielen Fehlversuchen | WSTG-ATHN-03 | V6 |
| Cookie ohne HttpOnly/Secure/SameSite | WSTG-SESS-02 | V7 Sitzungen / V3 Web-Frontend |
| CSRF | WSTG-SESS-05 | V3 |
| Abmelden / Sitzungsende wirkt nicht | WSTG-SESS-06 / WSTG-SESS-07 | V7 |
| Reflektiertes / gespeichertes XSS | WSTG-INPV-01 / WSTG-INPV-02 | V1 Kodierung und Bereinigung |
| SQL-Injection | WSTG-INPV-05 | V1 |
| Befehls-Injection | WSTG-INPV-12 | V1 |
| SSRF | WSTG-INPV-19 | V1 / V15 |
| Pfad-Traversal (`../`) | WSTG-ATHZ-01 | V5 Dateien |
| Fehlerseiten mit Stacktrace | WSTG-ERRH-01 | V16 Protokolle und Fehler |
| Fehlende Sicherheits-Header (HSTS / CSP) | WSTG-CONF-07 / WSTG-CONF-12 | V3 |
| Geschäftslogik (Preis, Menge, Reihenfolge) | WSTG-BUSL-01 … 09 | V2 Validierung und Logik |
| Geheimnis im Code / in der Historie | `keine` | V13 Konfiguration |
| Abhängigkeit mit bekannter Lücke | `keine` | V15 Sichere Programmierung und Architektur |
| Prompt-Injection in KI-Funktion | `keine` | V1 / V15 (zusätzlich OWASP Top 10 für LLM nennen) |

## Fundliste `funde.json` (Schema `dev-team-funde/1`)
Sicherheitsprüfer: `docs/sicherheit/funde.json` (Runde 0). Angreifer: `docs/angriff/funde.json` (wird über die Runden fortgeschrieben, nie neu angefangen). Prüfen: `python3 "<Plugin-Ordner>/scripts/angriff_scope.py" funde <Datei>`.

```json
{
  "schema": "dev-team-funde/1",
  "projekt": "Mein Projekt (Testkopie)",
  "quelle": "angreifer",
  "stand": "2026-12-02T14:00",
  "runden": [{"nr": 1, "beginn": "2026-12-02T08:05", "ende": "2026-12-02T10:40"}],
  "funde": [
    {
      "id": "A-001",
      "titel": "Rechnung eines fremden Nutzers lesbar",
      "schwere": "hoch",
      "sicherheit": 95,
      "wstg": "WSTG-ATHZ-04",
      "asvs": "V8",
      "ziel": "GET http://localhost:3000/api/rechnungen/{id}",
      "nachweis": {
        "schritte": ["Als Testkonto A anmelden", "GET /api/rechnungen/17 (gehört Testkonto B)", "Antwort 200 mit Daten von B"],
        "anfrage": "GET /api/rechnungen/17 HTTP/1.1\nCookie: sitzung=<Testkonto A>",
        "antwort": "HTTP/1.1 200 OK\n{\"id\":17,\"kunde\":\"Test B\", …}"
      },
      "werkzeug": "curl (Handtest)",
      "abhilfe": "Rechteprüfung serverseitig an einer Stelle: gehört der Datensatz dem angemeldeten Nutzer?",
      "status": "offen",
      "runde": 1,
      "nachtest": null
    }
  ],
  "nicht_geprueft": [
    {"pruefung": "ZAP Full-Scan", "grund": "Docker nicht installiert", "installieren": "Docker Desktop installieren"},
    {"pruefung": "Befehls-Injection im Upload", "grund": "Claude hat den Schritt abgelehnt (kein CVP)"}
  ]
}
```

| Feld | Pflicht | Werte |
|---|---|---|
| `id` | ja | eindeutig, `S-001` (Sicherheitsprüfer) bzw. `A-001` (Angreifer) |
| `titel` | ja | ein Satz in einfacher Sprache |
| `schwere` | ja | `kritisch` / `hoch` / `mittel` / `niedrig` / `info` |
| `wstg` | ja | `WSTG-XXXX-NN` oder `keine` (dann trägt `asvs` die Zuordnung) |
| `asvs` | ja | `V8`, `V8.2` oder `V8.2.1` |
| `ziel` | ja | Adresse bzw. Datei:Zeile |
| `nachweis` | ja | `schritte` (Liste, Pflicht), `anfrage` und `antwort` gekürzt (je höchstens 4000 Zeichen, **keine echten Passwörter oder Tokens** – durch `<Testkonto A>` ersetzen) |
| `status` | ja | `offen` → `behoben` (Entwickler) → `nachgetestet` (Angriff scheitert jetzt) oder `abgelehnt` (mit `grund`, z. B. Fehlalarm belegt) |
| `runde` | ja | Runde, in der er gefunden wurde (0 = Sicherheitsprüfer) |
| `nachtest` | nein | `null` oder `{"runde": 2, "ergebnis": "gescheitert" \| "noch_moeglich", "beleg": "…"}`; `nachgetestet` verlangt `ergebnis: "gescheitert"` |
| `sicherheit`, `werkzeug`, `abhilfe`, `grund` | nein | wie im Bericht |

## Dauerangriff: Ende und Stand
`python3 "<Plugin-Ordner>/scripts/angriff_scope.py" stand` sagt `WEITER: …` (Exit 0) oder `FERTIG: …` (Exit 3). Fertig ist er bei: zwei abgeschlossenen Runden in Folge ohne neuen Fund „hoch“/„kritisch“ und keinem offenen; oder Höchstzahl Runden; oder Zeitbudget verbraucht; oder Zeitfenster vorbei; oder Notfall-Stopp. Ablauf im Skill `sicherheit`, Abschnitt „Modus dauerangriff“.
