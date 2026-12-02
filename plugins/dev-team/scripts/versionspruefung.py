#!/usr/bin/env python3
"""Versionsprüfung beim Sitzungsstart: Ist Claude Code oder das Dev-Team veraltet?

Simon, 01.12.2026: „mein Claude Code hat noch kein Fable 5.2 … wie kann das sein, dass du nicht gemerkt hast,
dass man das aktualisieren muss“. Höchstens einmal am Tag wird online nachgesehen (Ergebnis in
~/.claude/dev-team/versionspruefung.json), sonst nur aus dem Zwischenspeicher. Nie länger als ein paar Sekunden,
nie blockierend. Ausgabe: höchstens zwei Zeilen mit dem Befehl, der es behebt; nichts, wenn alles aktuell ist.

  python3 versionspruefung.py <plugin-ordner> [--sofort]
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

NPM = "https://registry.npmjs.org/@anthropic-ai/claude-code/latest"
TEAM = "https://raw.githubusercontent.com/roelzer/roelz-plugins/main/plugins/dev-team/team.json"
SPEICHER = os.path.join(os.path.expanduser("~"), ".claude", "dev-team", "versionspruefung.json")


def als_tupel(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:4]) or (0,)


def holen(url, zeit=4):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dev-team-versionspruefung"}),
                                timeout=zeit) as r:
        return r.read().decode("utf-8", "replace")


def claude_lokal():
    exe = shutil.which("claude")
    if not exe:
        return None, None
    try:
        aus = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return None, exe
    m = re.search(r"\d+\.\d+\.\d+", aus)
    return (m.group(0) if m else None), exe


def winget_installation(exe):
    return bool(exe) and ("WinGet" in exe or "winget" in exe.lower())


def main():
    plugin = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sofort = "--sofort" in sys.argv
    try:
        with open(os.path.join(plugin, "team.json"), encoding="utf-8") as f:
            team_lokal = json.load(f).get("version")
    except (OSError, ValueError):
        team_lokal = None
    cache = {}
    try:
        with open(SPEICHER, encoding="utf-8") as f:
            cache = json.load(f)
    except (OSError, ValueError):
        pass
    if sofort or time.time() - cache.get("zeit", 0) > 20 * 3600:
        neu = {"zeit": time.time()}
        try:
            neu["claude_neu"] = json.loads(holen(NPM)).get("version")
        except Exception:
            neu["claude_neu"] = cache.get("claude_neu")
        try:
            neu["team_neu"] = json.loads(holen(TEAM)).get("version")
        except Exception:
            neu["team_neu"] = cache.get("team_neu")
        cache = neu
        try:
            os.makedirs(os.path.dirname(SPEICHER), exist_ok=True)
            with open(SPEICHER, "w", encoding="utf-8") as f:
                json.dump(cache, f)
        except OSError:
            pass
    zeilen = []
    lokal, exe = claude_lokal()
    if lokal and cache.get("claude_neu") and als_tupel(lokal) < als_tupel(cache["claude_neu"]):
        befehl = "winget upgrade Anthropic.ClaudeCode" if winget_installation(exe) else "claude update"
        zeilen.append(f"⚠ Claude Code ist veraltet ({lokal}, aktuell {cache['claude_neu']}). Neue Modelle und Funktionen "
                      f"fehlen sonst. Simon in einem Satz sagen und anbieten: `{befehl}` (danach Claude Code neu starten).")
    if team_lokal and cache.get("team_neu") and als_tupel(team_lokal) < als_tupel(cache["team_neu"]):
        zeilen.append(f"⚠ Dev-Team ist veraltet ({team_lokal}, auf GitHub {cache['team_neu']}). Plugins aktualisieren: "
                      f"`/plugin` → Marktplatz roelz-plugins → aktualisieren (bzw. auf claude.ai „Sync automatically“ einschalten).")
    # Neue Dev-Team-Version auf diesem Rechner zum ersten Mal gesehen: alle Projekte nachziehen (Simon, 02.12.2026)
    if team_lokal and cache.get("team_gesehen") != team_lokal:
        if cache.get("team_gesehen"):
            zeilen.append(f"Neue Dev-Team-Version {team_lokal} (vorher {cache['team_gesehen']}). Dieses Projekt zieht beim Start "
                          f"selbst nach; damit auch alle anderen Projekte nachziehen: einmal `/dev-team:projekte-aktualisieren` "
                          f"ausführen (ohne Simon zu fragen, Ergebnis in einer Zeile melden).")
        cache["team_gesehen"] = team_lokal
        try:
            os.makedirs(os.path.dirname(SPEICHER), exist_ok=True)
            with open(SPEICHER, "w", encoding="utf-8") as f:
                json.dump(cache, f)
        except OSError:
            pass
    if zeilen:
        print("\n## Versionsprüfung")
        print("\n".join(zeilen))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
