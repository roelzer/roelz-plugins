---
name: zerlegen
description: Reverse Engineering für das Team – erklärt, wie ein fertiges Programm ohne Quellcode funktioniert (Electron/app.asar, JS-Bundle/Website, .NET, Java/Android-APK, nativ ELF/PE/Mach-O, Go/Rust, WASM, Firmware, SQLite, Netzwerkmitschnitt), mit Belegen und Fundstelle, nur mit Bash und Standardwerkzeugen, ohne MCP. Nutzen bei „wie macht das Programm X“, „wohin sendet es“, Dateiformat/Schnittstelle verstehen, Versionen vergleichen, Funktion nachbauen. Statisch zuerst, fremde Programme nie ungeschützt ausführen.
---

# Zerlegen: schnell, belegt, sauber

Du kennst die Werkzeuge. Hier stehen der schnellste Weg je Zieltyp, die Fallen und die Grenzen.

## 1. Grenzen (vor dem ersten Befehl)
- **Nur Erlaubtes:** eigene Software, offene Lizenz, oder rechtmäßig erworbene Software zum Beobachten/Testen (§ 69d Abs. 3 UrhG) bzw. für Interoperabilität (§ 69e UrhG: nur nötige Teile, nur wenn nicht anders zu bekommen, kein Nachbau eines im Wesentlichen gleichen Programms). Lizenzbedingungen beachten. Keine Rechtsberatung: bei kommerziellem Einsatz oder Zweifel anhalten und Simon fragen; ist unklar, wem das Programm gehört, kurz nachfragen.
- **Nie:** Kopierschutz, Lizenz-/Aktivierungsprüfung, DRM oder Manipulationsschutz umgehen; fremde Schlüssel, Tokens, Passwörter oder Kundendaten herausziehen oder verwenden (Fund nur mit Fundstelle melden, Wert nie ausgeben); Schadsoftware, Exploits gegen Dritte oder Cheats bauen.
- **Nachbau eines kommerziellen Programms** nur nach Clean-Room (Skill `clean-room-nachbau`, falls vorhanden): Verhalten in eigenen Worten beschreiben, dann neu bauen; nie Code, Pseudocode-Abschrift oder Ressourcen übernehmen.
- **Fremde Programme nie ungeschützt ausführen** – auch nicht „kurz zum Testen“, auch nicht mit `strace`/`ltrace`/`gdb`. Statisch reicht fast immer. Nur wenn die Frage statisch nicht zu beantworten ist, abgeschottet ohne Netz, Home und Umgebungsvariablen, im Zielordner: `bwrap --ro-bind / / --tmpfs /home --tmpfs /root --tmpfs /tmp --ro-bind . /tmp/ziel --chdir /tmp/ziel --dev /dev --proc /proc --unshare-all --clearenv --setenv PATH /usr/bin:/bin --die-with-parent ./T` (oder Wegwerf-Container mit `--network none`) – und im Bericht sagen, dass und wie.
- Lieber lesen als entpacken; wenn entpacken, dann in einen neuen Ordner (`mktemp -d`, sonst `./re.tmp`); Skripte, die das Ziel lesen, mit `python3 -I` und nicht aus dem Entpackordner starten. Entpacktes nie committen.

## 2. Ablauf
1. **Frage festnageln:** was genau zu belegen ist (Regel, Adresse, Format, Version) → Suchbegriffe.
2. **Art erkennen und Übersicht** in EINEM Aufruf (Erster Zug unten): `file`, Magic-Bytes (`od -A x -t x1z -N 32 T`), Inventar.
3. **Gezielt verfolgen**, von der Schnittstelle nach innen: UI → preload → IPC-Kanal → Hauptprozess → Modul; String/Import → Aufrufstelle → Funktion. Kleines Ziel: die eine relevante Datei bzw. Funktion ganz lesen statt vieler Suchrunden.
4. **Köder aussortieren:** alte Adressen, abgeschaltete Schalter (`legacy…:!1`), veraltete Kanäle, Hilfe- und Werbetexte. Entscheidend ist, was wirklich aufgerufen wird.
5. **Belegen**, **Unbekanntes benennen** („nicht gefunden“ ist nicht „gibt es nicht“; gelesen ist nicht beobachtet), dann antworten (Abschnitt 6).

## 3. Tempo-Regeln
- Züge kosten mehr als Bytes: Ziel 2–4 Aufrufe. Unabhängige Proben bündeln (`…; echo '--- name'; …`), jede Ausgabe mit `head` begrenzen. Aufhören, sobald jede gefragte Sache belegt ist.
- Bundler verstecken Code in Punkt-Ordnern (`.webpack/`, `.vite/`, `.next/`): `rg -uu` oder `find`/`grep -r`.
- Minifiziertes nie ganz ausgeben, sondern ausschneiden: `rg -uu -o '.{0,200}WORT.{0,200}' X | head`. Disassembly gezielt ausschneiden (`rg -B40`), nicht ganz lesen.
- Zahlen mitdenken: `0x1f4` = 500, `8e3` = 8000, `!1` = false; `htons(47808)` steht als `0xc0ba` im Code; Gleitkomma aus `.rodata`: `python3 -c "import struct;print(struct.unpack('<d',bytes.fromhex('000000000000b03f')))"`.
- Fehlt ein Werkzeug: Ersatz aus derselben Tabellenzeile.

## 4. Erster Zug (einfügen und starten)
Electron – ohne npm, ohne Entpacken, ohne Schreibrechte (`asar.py` liegt im Ordner dieses Skills):
```sh
A=$(find . -name app.asar | head -1); P=<SKILL-ORDNER>/asar.py; python3 -I $P list "$A" | head -60; ls "$A.unpacked" 2>/dev/null; echo '--- OBERFLAECHE'; python3 -I $P grep "$A" '\.(handle|invoke|send|on)\("[^"]+"|exposeInMainWorld|https?://|\.request\(|fetch\(|net\.connect' 160 | head -40
```
Kleine App (Code unter etwa 50 KB): gleich alles in einem Zug lesen: `python3 -I $P dump "$A" 20000`. Große App: `python3 -I $P extract "$A" "$(mktemp -d)"`, dann `rg -uu`.

Nativ (ELF) – ein Zug, schreibt nichts:
```sh
T=./programm; file $T; readelf -dW $T | rg NEEDED; echo '--- IMPORTE'; nm -D --undefined-only $T | head -80; echo '--- STRINGS'; strings -a -n 5 -t x $T | head -150; echo '--- RODATA'; objdump -s -j .rodata $T | head -40; echo '--- UM NETZ/DATEI-AUFRUFE'; objdump -d --no-show-raw-insn -M intel $T | rg -B60 'call.*<(sendto|send|connect|write|fwrite|fopen|open)@plt>' | head -250
```
Importe sind die Fähigkeitskarte (`socket/sendto` = Netz, `fopen` = Dateien). Eine Rechnung vollständig lesen: alle Befehle zwischen Eingabe (`strtoul`/`atoi`/`read`) und Ausgabe, auch `and/shl/sar/sub/cmp` (Maske, Vorzeichen, Bereich) – nicht nur die Gleitkomma-Befehle. Vor dem Aufruf stehen die Argumente (Konstanten, `mov … 0x…`); `mulsd/subsd [rip+…]  # <adresse>` → Wert an dieser Adresse in `.rodata`.

Go: `go version -m T` beantwortet Werkzeugkette, Modul und Abhängigkeiten meist allein.

## 5. Wegweiser je Zieltyp
| Ziel (erkennen) | Schnellster Weg | Ersatz / Installation |
|---|---|---|
| Electron (`resources/app.asar`) | `asar.py list/grep/dump`, Einstieg `jq .main package.json`, preload (`exposeInMainWorld`) → `ipcRenderer.invoke` → `ipcMain.handle` → Modul. `.node` in `app.asar.unpacked/` = nativ | `npx -y @electron/asar extract`; Fuses: `npx -y @electron/fuses read --app A` |
| JS-Bundle / Website | `sourceMappingURL` → Map mit `sourcesContent` ausgeben (`jq -r '.sources[]'`). Webpack: Modul `441:(e,t)=>` und Aufrufe `n(441)` verfolgen. Website: `curl -sL URL`, Skript-`src` holen, ausschneiden | `npx -y prettier --parser babel F > F.pretty.js` |
| Hermes (`c6 1f bc 03`) / `.jsc` | `hbc-decompiler`; `.jsc` nur Strings | pip `hermes-dec` |
| .NET (`file`: Mono/.Net) | `ilspycmd -p -o X T.dll`, dann `rg`; `rg DllImport X` | `dotnet tool install -g ilspycmd` |
| `.jar` / Android `.apk` | `unzip -l`; `jadx -d X --show-bad-code a.apk`, dann `rg`; Manifest: `apktool d --no-src`. `libflutter.so` = Flutter, `libhermes.so` = React Native | jadx/apktool: apt oder offizielle Releases; `javap -c -p` |
| ELF (Linux) | Erster Zug; Funktion zu einem String: Offset aus `strings -t x`, in im `objdump -d` nach `# <adresse>` suchen | `r2 -qc 'aaa; pdf @ main' T`; Ghidra `analyzeHeadless` nur für echten Pseudocode |
| PE (`.exe/.dll`) | `objdump -x T`, `objdump -d -M intel T`, `strings -a -el T` (UTF-16) | Python `pefile` |
| Mach-O | `otool -L`, `nm -gU`/`nm -u`, `otool -tV T > dis.txt` (Literal-Kommentare zeigen Strings), `codesign -d --entitlements :- T` | `llvm-objdump -d` |
| Go / Rust | Go: `go version -m T`, `go tool nm T \| rg main\.`. Rust: `strings -a T \| rg -o '/rustc/[0-9a-f]{40}\|[a-z0-9_-]+-[0-9.]+/src' \| sort -u` | `cargo audit bin T` |
| WASM | `wasm-objdump -x`, `wasm2wat`, `wasm-decompile` | apt `wabt` |
| SQLite | Kopie (mit `-wal`), `sqlite3 'file:K?mode=ro' .schema` | Python `sqlite3` |
| pcap / HAR | `tshark -r C -q -z conv,tcp`; `tshark -r C -T fields -e dns.qry.name -e http.request.full_uri \| sort -u`; HAR: `jq -r '.log.entries[].request\|.method+" "+.url'` | apt `tshark` |
| Firmware | `binwalk -e F` oder `unblob`, dann jede Datei wieder durch diese Tabelle | apt `binwalk` |
| Unbekanntes Format | Magic-Bytes, `od`, `strings`, mehrere Proben vergleichen; Felder nur mit Offset und als „abgeleitet“ | – |

**Werkzeuge:** erst prüfen: `for t in file strings rg jq readelf objdump go jadx ilspycmd tshark sqlite3 binwalk r2; do command -v $t >/dev/null && printf '%s ' $t; done`. Installieren nur wenn nötig, nur aus offiziellen Quellen (apt, bekannte npm-Pakete wie `@electron/asar`, offizielle Releases), nur in der Wegwerf-Umgebung – nie auf Simons Rechner ohne Rückfrage.

**Nachbau (nur auf Wunsch):** Beobachtetes von eigenen Entscheidungen trennen, kleinste eigene Umsetzung schreiben, gegen Referenzfälle aus der Analyse prüfen (gleiche Eingaben, gleiche Ausgaben, Grenzwerte wie 499/500). Kommerziell nur über Clean-Room. Vorher kurz suchen, ob es schon einen offenen Nachbau gibt.

## 6. Ergebnis (immer so)
1. **Antwort** in 1–3 Sätzen, für Simon verständlich.
2. **Belege:** je Aussage Fundstelle (Datei/Modul/Zeile oder Adresse/Funktion/String), markiert als **gesehen**, **abgeleitet** oder **beobachtet** (ausgeführt, abgeschottet).
3. **Köder und Unsicherheiten:** gefunden, aber nicht benutzt; unbekannt geblieben.
4. **Nächste Schritte** (1–3).

---
Quellen: Bauart und viele Befehle nach **leanrea** (github.com/aicodeking/leanrea), Ablauf „gesehen/abgeleitet/unbekannt“ und Wegweiser nach **REA – Reverse Engineer Anything** (github.com/morluto/rea, rea.tools). Idee und Teile übernommen, angepasst und übersetzt; © die jeweiligen Autoren, beide MIT-Lizenz; Lizenztexte in `LIZENZEN.md` neben dieser Datei.
