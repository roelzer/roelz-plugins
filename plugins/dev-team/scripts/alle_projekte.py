#!/usr/bin/env python3
"""Listet alle Repos von Simon, die das Dev-Team nutzen (.claude/dev-team.json), mit ihrem Plugin-Stand.

  python3 alle_projekte.py [--besitzer roelzer] [--json]
Braucht gh (angemeldet bzw. über den Proxy der Cloud-Sitzung). Nur lesen.
"""
import base64
import json
import subprocess
import sys


def gh(pfad):
    r = subprocess.run(["gh", "api", pfad], capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def main():
    besitzer = "roelzer"
    if "--besitzer" in sys.argv:
        besitzer = sys.argv[sys.argv.index("--besitzer") + 1]
    repos = []
    for seite in range(1, 6):
        teil = gh(f"user/repos?per_page=100&page={seite}&affiliation=owner") or []
        repos += [r for r in teil if r.get("owner", {}).get("login") == besitzer and not r.get("archived")]
        if len(teil) < 100:
            break
    funde = []
    for r in repos:
        inhalt = gh(f"repos/{r['full_name']}/contents/.claude/dev-team.json")
        if not inhalt or "content" not in inhalt:
            continue
        try:
            dt = json.loads(base64.b64decode(inhalt["content"]).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            dt = {}
        funde.append({"repo": r["full_name"], "privat": r.get("private"), "stand": dt.get("plugin_version") or "unbekannt",
                      "standardzweig": r.get("default_branch", "main")})
    if "--json" in sys.argv:
        print(json.dumps(funde, ensure_ascii=False, indent=1))
    else:
        for f in funde:
            print(f"{f['repo']}: Stand {f['stand']} (Zweig {f['standardzweig']})")
        print(f"{len(funde)} Projekte mit Dev-Team.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
