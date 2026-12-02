#!/usr/bin/env python3
"""Einrichtungs-Check: Was fehlt, damit autonomes Arbeiten überall klappt? Ändert nichts.

Simon, 01.12.2026: „ich erwarte, dass wenn ich das anlege, das in ganz Claude dann auch funktioniert“.
Prüft auf diesem Rechner: Claude Code aktuell, Autonom-Einstellungen (Standardmodus, autoMode, Deploy-Regeln),
Plugins nicht doppelt installiert, Werkzeuge (git, gh, Python, Node/npx, wrangler, ffmpeg, yt-dlp, faster-whisper).
Was sich von hier nicht prüfen lässt (Claude in Chrome, claude.ai-Abgleich, Cloud-Umgebung), steht als Erinnerung da.

  python3 einrichtung_pruefen.py [--json]
Ausgabe: je Punkt ✅ / ⚠ / ❔ mit dem Befehl oder Ort, der es behebt.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import versionspruefung  # noqa: E402

HOME = os.path.expanduser("~")


def lauf(*befehl, zeit=8):
    try:
        r = subprocess.run(list(befehl), capture_output=True, text=True, timeout=zeit)
        return r.returncode, (r.stdout or r.stderr).strip()
    except (OSError, subprocess.SubprocessError):
        return None, ""


def einstellungen():
    try:
        with open(os.path.join(HOME, ".claude", "settings.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def punkte():
    p = []
    add = lambda zustand, was, tun="": p.append({"zustand": zustand, "was": was, "tun": tun})

    lokal, exe = versionspruefung.claude_lokal()
    neu = None
    try:
        neu = json.loads(versionspruefung.holen(versionspruefung.NPM)).get("version")
    except Exception:
        pass
    if not lokal:
        add("⚠", "Claude Code nicht gefunden", "Installieren: https://code.claude.com/docs/en/setup")
    elif neu and versionspruefung.als_tupel(lokal) < versionspruefung.als_tupel(neu):
        befehl = "winget upgrade Anthropic.ClaudeCode" if versionspruefung.winget_installation(exe) else "claude update"
        add("⚠", f"Claude Code veraltet ({lokal}, aktuell {neu})", befehl)
    else:
        add("✅", f"Claude Code aktuell ({lokal})")

    s = einstellungen()
    perm = s.get("permissions", {})
    vorlage = "python3 <dev-team>/scripts/settings_zusammenfuehren.py --vorlage <dev-team>/vorlagen/benutzer-autonom.json --ziel ~/.claude/settings.json"
    if perm.get("defaultMode") == "auto":
        add("✅", "Standardmodus: auto")
    else:
        add("⚠", f"Standardmodus ist {perm.get('defaultMode') or 'nicht gesetzt (ab v2.1.283 trotzdem auto)'}", vorlage)
    if "$defaults" in (s.get("autoMode", {}).get("environment") or []):
        add("✅", "autoMode kennt deine Umgebung (GitHub, Cloudflare)")
    else:
        add("⚠", "autoMode ohne eigene Umgebung – Deploys werden als Produktion blockiert", vorlage)
    allow = " ".join(perm.get("allow", []))
    if "wrangler deploy" in allow:
        add("✅", "Eigene Cloudflare-Deploys ohne Rückfrage erlaubt (Deploy-Sperre prüft die Schranke)")
    else:
        add("⚠", "Cloudflare-Deploys fragen jedes Mal nach", vorlage)

    caches = glob.glob(os.path.join(HOME, ".claude", "plugins", "cache", "*", "dev-team"))
    if len(caches) > 1:
        add("⚠", "Dev-Team ist mehrfach installiert: " + ", ".join(os.path.basename(os.path.dirname(c)) for c in caches),
            "Lokale Kopie entfernen, wenn der claude.ai-Abgleich aktiv ist (`/plugin` → deinstallieren), sonst gewinnt die alte Kopie")
    elif caches:
        add("✅", "Dev-Team einmal installiert (" + os.path.basename(os.path.dirname(caches[0])) + ")")
    else:
        add("❔", "Plugin-Zwischenspeicher nicht gefunden (Cloud-Sitzung oder anderer Ort)")

    werkzeuge = [
        ("git", "git", "https://git-scm.com"),
        ("gh", "gh", "winget install GitHub.cli, danach gh auth login"),
        ("python3", "python3" if shutil.which("python3") else "python", "python.org (Add to PATH)"),
        ("node/npx", "npx", "winget install OpenJS.NodeJS.LTS"),
        ("ffmpeg (Videos ansehen)", "ffmpeg", "winget install Gyan.FFmpeg"),
        ("yt-dlp (Videos ansehen)", "yt-dlp", "pip install yt-dlp"),
    ]
    for name, exe_name, tun in werkzeuge:
        add("✅" if shutil.which(exe_name) else "⚠", name + (" vorhanden" if shutil.which(exe_name) else " fehlt"),
            "" if shutil.which(exe_name) else tun)
    try:
        import faster_whisper  # noqa: F401
        add("✅", "faster-whisper vorhanden (Abschrift für Videos)")
    except ImportError:
        add("⚠", "faster-whisper fehlt (Abschrift für Videos)", "pip install faster-whisper")
    if shutil.which("gh"):
        rc, _ = lauf("gh", "auth", "status")
        add("✅" if rc == 0 else "⚠", "GitHub-Anmeldung " + ("aktiv" if rc == 0 else "fehlt"), "" if rc == 0 else "gh auth login")

    add("❔", "Claude in Chrome (Browser mit deiner Anmeldung, z. B. LinkedIn)",
        "Erweiterung aus dem Chrome Web Store, gleiches Konto, in Claude Code `/chrome` dauerhaft einschalten (nativ unter Windows, nicht WSL)")
    add("❔", "Plugins überall gleich (Chat, Cloud, Laptop)",
        "claude.ai → Customize → Plugins → Marktplatz roelzer/roelz-plugins → „Sync automatically“")
    add("❔", "Remote Control (Laptop-Sitzung von unterwegs steuern)", "In Claude Code: /remote-control")
    return p


def main():
    p = punkte()
    if "--json" in sys.argv:
        print(json.dumps(p, ensure_ascii=False, indent=1))
        return 0
    print("Einrichtungs-Check (ändert nichts)\n")
    for x in p:
        print(f"{x['zustand']} {x['was']}" + (f"\n     → {x['tun']}" if x["tun"] else ""))
    offen = sum(1 for x in p if x["zustand"] == "⚠")
    print(f"\n{offen} Punkte offen." if offen else "\nAlles Prüfbare ist eingerichtet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
