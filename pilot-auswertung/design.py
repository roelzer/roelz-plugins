#!/usr/bin/env python3
"""Design-Skill gegen ohne Plugin, blind. messen.py lauf <aufgabe> <ohne|name> [plugin-ordner] | bild <aufgabe> <arm> | urteil <aufgabe> <arm>
Ergebnisse unter /tmp/mess/r. Beide Arme bekommen dieselben Fotos (/tmp/mess/fotos/<satz>)."""
import json, os, shutil, subprocess, sys, time
H=os.path.dirname(os.path.abspath(__file__)); M="/tmp/mess"
FOTOS={"hausmeister":"hallen","sanierung":"sanierung","garten":"garten","bauhof":"bauhof","denkmal":"denkmal","kanal":"bauhof"}
AUS=json.dumps({"enabledPlugins":{p+"@synced":False for p in ("dev-team","recherche","dev-team-tafel","cloudflare")}})
def lauf(a,arm,plugin=None):
    d=f"{M}/r/{a}-{arm}"; os.makedirs(d); subprocess.run(["git","init","-q"],cwd=d)
    if a in FOTOS: shutil.copytree(f"{M}/fotos/{FOTOS[a]}",d+"/fotos",ignore=shutil.ignore_patterns("*.md","blatt*"))
    c=["claude","-p",open(f"{H}/design/aufgaben/{a}.txt").read(),"--settings",AUS,"--strict-mcp-config","--model","opus","--output-format","stream-json","--verbose","--max-turns","200","--permission-mode","acceptEdits",
       "--allowedTools","Read,Write,Edit,Bash,Glob,Grep,Skill,WebFetch,WebSearch,ToolSearch","--disallowedTools","Agent,Bash(gh:*),Bash(git push:*),Bash(npx:*),Bash(npm install:*)"]
    if plugin: c+=["--plugin-dir",plugin]
    t=time.time(); z=""
    with open(d+".jsonl","w") as o:
        try: subprocess.run(c,cwd=d,stdout=o,stderr=subprocess.STDOUT,timeout=2400,stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired: z="ZEITGRENZE"
    roh=open(d+".jsonl").read(); sk=[]; r={}
    for l in roh.splitlines():
        try: e=json.loads(l)
        except ValueError: continue
        if e.get("type")=="assistant": sk+=[b["input"].get("skill") for b in e["message"]["content"] if b["type"]=="tool_use" and b["name"]=="Skill"]
        if e.get("type")=="result": r=e
    v=f"{d}/design/vorlage.md"; v=open(v).read().strip() if os.path.exists(v) else "-"
    s=f"{a} {arm} {z} {(time.time()-t)/60:.1f} min {r.get('total_cost_usd',0):.2f} $ Skills={sk} Vorlage={v} Limit={'usage_limit_reached' in roh}"
    open(d+".fazit","w").write(s+"\n"+str(r.get("result",""))[:1500]); print(s)
JS="""const {chromium}=require('playwright');(async()=>{const [d,o]=process.argv.slice(2);const b=await chromium.launch();for(const [n,w,h] of [['l',1440,900],['h',390,844]]){const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+d+'/ergebnis/index.html');await p.waitForTimeout(7000);await p.screenshot({path:o+'-'+n+'.png'});console.log(n,await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.scrollHeight]))}await b.close()})()"""
def bild(a,arm):
    d=f"{M}/r/{a}-{arm}"; js=M+"/foto.cjs"; open(js,"w").write(JS)
    subprocess.run(["node",js,d,d],check=True,env={**os.environ,"NODE_PATH":subprocess.getoutput("npm root -g")})
    subprocess.run(["convert",d+"-l.png",d+"-h.png","-background","#888","+append",d+".png"],check=True)
def urteil(a,arm,gegen="ohne"):
    k=f"{M}/k/{a}-{arm}"; os.makedirs(k,exist_ok=True)
    for m,folge in (("opus",(arm,gegen)),("sonnet",(gegen,arm))):
        for n,x in zip("AB",folge): shutil.copy(f"{M}/r/{a}-{x}.png",f"{k}/{m}-{n}.png")
        p=(f"Auftrag war: «{open(f'{H}/design/aufgaben/{a}.txt').read()}»\nLies {m}-A.png und {m}-B.png, zwei Entwürfe (je links Laptop, rechts Handy, erster Bildschirm; darunter Angeschnittenes ist Folge des Fotografierens). "
           "Du bist strenger Gestaltungs-Juror. Gib je Entwurf 1-10 für Optik, Klarheit, Eigenständigkeit und Gesamt, nenn je die größte Stärke und die schlimmste Schwäche in einem Satz und sag, welcher gewinnt. Höchstens 170 Wörter. Letzte Zeile genau: GESAMT A=<Zahl> B=<Zahl>")
        r=subprocess.run(["claude","-p",p,"--settings",AUS,"--strict-mcp-config","--model",m,"--allowedTools","Read"],cwd=k,capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=600)
        print("##",a,m,"A="+folge[0],"B="+folge[1],"\n"+r.stdout[-1500:],flush=True)
{"lauf":lauf,"bild":bild,"urteil":urteil}[sys.argv[1]](*sys.argv[2:])
