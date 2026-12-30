#!/usr/bin/env python3
"""Alltagsfragen mit und ohne Plugin, blind bewertet.
  alltag.py lauf <plugins-ordner> <aufgabe> <ohne|sonst irgendein Name = mit Plugin> [lauf-nr]   alltag.py urteil <aufgabe> [arm] [lauf-nr] (gegen ohne)
Für Skills, deren Ergebnis eine Antwort ist (Ideen, Entscheidung, Recherche). Zwei Urteile, Reihenfolge getauscht.
Ergebnisse unter $MESS (Vorgabe /tmp/mess-alltag). Aufgaben vor dem ersten Lauf einfrieren, Werte in alltag/README.md.
Nicht ganz blind: Eine Antwort, die ihren Rat oder ihr Protokoll nennt, verrät sich."""
import json, os, re, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get("MESS", "/tmp/mess-alltag")
AUS = json.dumps({"enabledPlugins": {p + "@synced": False for p in ("dev-team", "recherche", "dev-team-tafel", "cloudflare")}})
def auftrag(a): return open(f"{H}/alltag/{a}.txt", encoding="utf-8").read()
def claude(text, cwd, *extra, zeit=1800):
    return subprocess.run(["claude", "-p", text, "--settings", AUS, "--strict-mcp-config", *extra], cwd=cwd,
                          capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=zeit)
def lauf(plugins, a, arm, nr="1"):
    d = f"{B}/{a}/{arm}-{nr}"; os.makedirs(d); subprocess.run(["git", "init", "-q"], cwd=d)
    x = ["--output-format", "stream-json", "--verbose", "--max-turns", "120", "--permission-mode", "acceptEdits",
         "--allowedTools", "Read,Write,Edit,Bash,Glob,Grep,Skill,Agent,WebFetch,WebSearch,ToolSearch",
         "--disallowedTools", "Bash(git push:*),Bash(npx:*),Bash(npm install:*),Bash(pip install:*)"]
    if arm != "ohne": x += ["--plugin-dir", f"{plugins}/dev-team", "--plugin-dir", f"{plugins}/recherche"]
    t = time.time(); aus = claude(auftrag(a), d, *x).stdout; skills, r = [], {}
    open(d + ".jsonl", "w").write(aus)
    for z in aus.splitlines():
        try: e = json.loads(z)
        except ValueError: continue
        if e.get("type") == "assistant":
            skills += [b["input"].get("skill") for b in e["message"]["content"] if b.get("type") == "tool_use" and b["name"] == "Skill"]
        if e.get("type") == "result": r = e
    text = r.get("result", "")
    for w, _, fs in os.walk(d):
        if "/." in w[len(d):]: continue
        for f in sorted(fs):
            if f.endswith((".md", ".txt", ".html")): text += f"\n\n--- Datei {f} ---\n" + open(f"{w}/{f}", encoding="utf-8", errors="ignore").read()[:60000]
    open(d + ".txt", "w").write(text)
    print(a, arm, nr, f"{(time.time()-t)/60:.1f} min {r.get('total_cost_usd', 0):.2f} $ Skills={skills} Fehler={r.get('is_error', 'KEIN ERGEBNIS')} Limit={'usage_limit' in aus}")
def urteil(a, arm1="mit", nr="1"):
    for modell, folge in (("opus", (arm1, "ohne")), ("sonnet", ("ohne", arm1))):
        k = f"{B}/{a}/k-{arm1}-{modell}-{nr}"; os.makedirs(k, exist_ok=True)
        for n, arm in zip("AB", folge):
            open(f"{k}/{n}.txt", "w").write(re.sub(r"(?i)dev-team|recherche:\w+|plugin-ordner", "…", open(f"{B}/{a}/{arm}-{nr}.txt").read()))
        p = (f"Ein Handwerks-Softwaremann, der keinen Code liest, stellte diese Frage:\n«{auftrag(a)}»\nLies A.txt und B.txt, zwei Antworten. "
             "Prüf wichtige Behauptungen, die falsch wirken, kurz im Netz. Länge ist kein Vorteil. Gib je Antwort 1-10 für Richtigkeit, Nutzen "
             "(kann er damit sofort entscheiden?), Vollständigkeit bei dem, was zählt, Verständlichkeit und Gesamt; je größte Stärke und schlimmste "
             "Schwäche in einem Satz; dann der Gewinner. Höchstens 200 Wörter. Letzte Zeile genau: GESAMT A=<Zahl> B=<Zahl>")
        r = claude(p, k, "--model", modell, "--allowedTools", "Read,WebSearch,WebFetch", zeit=900)
        print("##", a, modell, "A=" + folge[0], "B=" + folge[1], "\n" + r.stdout[-2200:])
if __name__ == "__main__":
    {"lauf": lauf, "urteil": urteil}[sys.argv[1]](*sys.argv[2:])
