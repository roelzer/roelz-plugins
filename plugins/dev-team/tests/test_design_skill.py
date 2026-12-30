"""Design-Skill: KI-Look-Prüfung (scripts/ki_look.mjs) und Abschluss-Sperre (fach/design/hooks/abschluss.mjs)."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

P = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOOK = os.path.join(P, "scripts", "ki_look.mjs")
HUELLE = os.path.join(P, "scripts", "fach-sperren.sh")


def schreibe(pfad, text="x"):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


class Basis(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="design-")

    def tearDown(self):
        shutil.rmtree(self.d)

    def pfad(self, *t):
        return os.path.join(self.d, *t)


class KiLook(Basis):
    def look(self, html):
        schreibe(self.pfad("s", "index.html"), html)
        r = subprocess.run(["node", LOOK, self.pfad("s"), self.pfad("e.json")], capture_output=True, text=True)
        if r.returncode == 2 and "Playwright fehlt" in r.stderr:
            self.skipTest("ohne Playwright")
        return r

    def test_ki_look_wird_gefunden(self):
        r = self.look("<!doctype html><style>body{font-family:Inter;background:linear-gradient(#7c3aed,#a855f7)}</style>"
                      "<h1>🚀 Willkommen</h1><p>Text</p>")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for wort in ("Inter", "Lila-Verlauf", "Emoji"):
            self.assertIn(wort, r.stdout)
        self.assertGreaterEqual(json.load(open(self.pfad("e.json")))["p0"], 3)

    def test_eigene_gestaltung_ist_frei(self):
        r = self.look("<!doctype html><style>body{font-family:Overpass;background:#e8edeb;color:#12302a}h1{font-size:64px}</style>"
                      "<h1>Heute</h1><p>Text</p>")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_kaputter_bildverweis_bricht_nicht_ab(self):
        r = self.look('<h1 style="font-family:Georgia">Hallo</h1><img src="100%.png">')
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_fremde_adresse_wird_nicht_geoeffnet(self):
        r = subprocess.run(["node", LOOK, "https://example.org", self.pfad("e.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertFalse(os.path.exists(self.pfad("e.json")))


class Abschluss(Basis):
    def stopp(self, **mehr):
        r = subprocess.run(["bash", HUELLE, "stopp"], input=json.dumps({"cwd": self.d, **mehr}), cwd=self.d,
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PLUGIN_ROOT": P})
        return json.loads(r.stdout)["reason"] if r.stdout.strip() else ""

    def fertig(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        schreibe(self.pfad("design", "vorbilder", "a", "v.png"))
        for n in "abc":
            schreibe(self.pfad("design", "richtungen", n + ".html"))
        schreibe(self.pfad("design", "ki-look.json"), '{"p0": 0}')

    def test_nur_ein_entwurf_blockiert(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        grund = self.stopp()
        for wort in ("Vorbilder", "drei Richtungen", "KI-Look"):
            self.assertIn(wort, grund)

    def test_vollstaendig_ist_frei(self):
        self.fertig()
        self.assertEqual(self.stopp(), "")

    def test_startvorlage_ersetzt_richtungen_nicht_den_ki_look(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        schreibe(self.pfad("design", "vorlage.md"), "foto")
        grund = self.stopp()
        self.assertIn("KI-Look", grund)
        self.assertNotIn("Richtungen", grund)
        schreibe(self.pfad("design", "vorlage.md"), "keine Vorlage passt, Foto fehlt")
        self.assertIn("Richtungen", self.stopp())
        schreibe(self.pfad("design", "vorlage.md"), "foto\n")
        schreibe(self.pfad("design", "ki-look.json"), '{"p0": 0}')
        self.assertEqual(self.stopp(), "")

    def test_startvorlagen_ohne_fremde_server_und_ki_look(self):
        start = os.path.join(P, "wissen", "design", "start")
        for v in ("material", "foto", "karte", "leitwarte", "modell"):
            for datei in ("index.html", "stil.css"):
                self.assertNotRegex(open(os.path.join(start, v, datei), encoding="utf-8").read(), r"https?://")
            r = subprocess.run(["node", LOOK, os.path.join(start, v), self.pfad(v + ".json")], capture_output=True, text=True)
            if r.returncode == 2 and "Playwright fehlt" in r.stderr:
                self.skipTest("ohne Playwright")
            self.assertEqual(r.returncode, 0, v + r.stdout + r.stderr)

    def test_leitwarte_faerbt_nach_messwert_und_erfindet_nichts(self):
        d = os.path.join(P, "wissen", "design", "start", "leitwarte")
        js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage(),fehler=[];p.on('pageerror',e=>fehler.push(String(e)));await p.goto('file://'+process.argv[1]);
          const o=await p.evaluate(()=>{const lies=()=>({h:document.querySelector('h1').textContent,rot:[...document.querySelectorAll('#schnitt .rot')].map(i=>i.dataset.n).sort(),t:document.querySelector('#text').textContent,s:document.querySelector('[data-n=tank1]')?.textContent}),
           mit=(d)=>{zeige({...DATEN,...d});return lies()},tank=(n,w)=>({...DATEN.werte,[n]:{...DATEN.werte[n],...w}}),st=(d)=>({...DATEN.stoerung,...d}),r={},gedrueckt=()=>document.querySelector('#tun button').getAttribute('aria-pressed');
           r.start=lies();
           document.querySelector('#tun button').focus();document.querySelector('#tun button').click();r.mein=gedrueckt();r.fokus=document.activeElement===document.querySelector('#tun button');
           mit({stoerung:st({nr:'andere'})});r.neu=gedrueckt();
           r.ruhig=mit({stoerung:null});r.fehlt=mit({stoerung:null,werte:tank('tank1',{wert:null})});r.leer=mit({stoerung:null,werte:{}});
           r.warm=mit({stoerung:null,werte:tank('tank1',{wert:9})});r.kalt=mit({stoerung:null,werte:tank('tank1',{wert:1,min:2})});
           r.ohne=[[],[6],[4,null,5,6],[7,6.5,6,5.5],[6,6,6,6]].map(v=>mit({stoerung:st({verlauf:v})}).t.includes('ist die Grenze erreicht'));
           r.faellt=mit({werte:tank('tank3',{wert:5,min:3}),stoerung:st({verlauf:[8,7,6,5]})}).t;
           mit({});r.andere=[...document.querySelectorAll('#andere li')].map(x=>x.textContent);
           r.lage=document.querySelector('#lage b').textContent;r.zwei=['tank3','tank1'].map((q,i)=>{mit({stoerung:i?null:DATEN.stoerung,werte:{...DATEN.werte,tank1:{...DATEN.werte.tank1,wert:12},tank4:{...DATEN.werte.tank4,wert:11}}});r.mehr=document.querySelector('#lage b').textContent;return [...document.querySelectorAll('#andere .aus')].map(x=>x.textContent)});r.stumm=(mit({werte:tank('tank1',{wert:null})}),document.querySelector('#lage b').textContent);
           r.lageRest=[{wert:9,max:3},{wert:null,max:3}].map(w=>{mit({rest:[{name:'Druck',einheit:'bar',...w}]});return document.querySelector('#lage b').textContent});
           const w2={...DATEN.werte};delete w2.tank2;r.weg=[mit({stoerung:null,werte:w2}).h,document.querySelector('[data-n=tank2] [data-t=wert]').textContent];
           r.blind=mit({werte:tank('tank3',{wert:null})}).t.includes('ist die Grenze erreicht');
           mit({});mit({minute:830});document.querySelector('#plan button').click();r.minis=Math.max(...[...document.querySelectorAll('#andere [data-m]')].map(x=>x.children.length));document.querySelector('#plan button').click();
           r.eis=(mit({stoerung:st({kalt:['tank3']})}),[...document.querySelectorAll('#schnitt [data-n].kalt')].map(x=>x.dataset.n));
           r.erholt=mit({werte:tank('tank3',{wert:1.6,min:2}),stoerung:st({verlauf:[1,1.2,1.4,1.6]})}).t.includes('ist die Grenze erreicht');
           const heiss={stoerung:null,werte:tank('tank1',{wert:9})};mit(heiss);document.querySelector('#tun button').click();r.pruefe=gedrueckt();mit({stoerung:null});mit(heiss);r.wieder=gedrueckt();
           const plan=()=>[...document.querySelectorAll('#plan button')].map(x=>x.getAttribute('aria-pressed')+x.textContent),q=()=>document.querySelector('.quelle')?.textContent;
           mit({});r.plan=plan();r.quelle=q();document.querySelectorAll('#plan button')[1].focus();document.querySelectorAll('#plan button')[1].click();r.haken=plan();r.planfokus=document.activeElement===document.querySelectorAll('#plan button')[1];
           mit({minute:900});r.bleibt=plan();mit({stoerung:st({nr:'andere2'})});r.andrePlan=plan();mit({stoerung:st({nr:'q',quelle:undefined})});r.ohneQuelle=q();mit({stoerung:st({nr:'s',schritte:undefined})});r.ohneSchritte=[plan(),q()];
           const nebenbei=(w)=>{const o=mit({stoerung:null,rest:[{an:'anlage',name:'Druck',einheit:'bar',...w}]});return [o.h,o.t,document.querySelector('#rest').textContent,document.querySelectorAll('#rest .aus').length,DATEN.werte.tank1&&document.querySelector('#schnitt [data-n]').dataset.n]};
           const vier=['ventil3','tank3',undefined,'gibtsnicht'].map((an,i)=>({an,name:'W'+i,wert:1,max:3,einheit:''}));mit({rest:vier});r.zusammen=[[...document.querySelectorAll('#rest li:not(.frei)')].map(x=>x.textContent),document.querySelector('#frei').textContent];
           mit({rest:Array.from({length:6},(_,i)=>({an:'tank1',name:'W'+i,wert:1,max:3,einheit:''}))});r.platz=document.querySelector('#rest li').getBoundingClientRect().bottom<=document.querySelector('main').getBoundingClientRect().bottom;
           mit({});r.spalten=[document.querySelectorAll('#rest li').length,document.querySelector('#rest .stoer').textContent,document.querySelector('.neben')!==null];
           r.rest=[nebenbei({wert:2,min:1,max:3}),nebenbei({wert:4,min:1,max:3}),nebenbei({wert:2}),nebenbei({wert:null,max:3})];
           mit({stoerung:st({neben:['Anrufen','030 23125014']})});r.tel=document.querySelector('#tun a').getAttribute('href');mit({stoerung:st({neben:['Anrufen']})});r.ohneTel=document.querySelectorAll('#tun a').length;
           return r});o.fehler=fehler;console.log(JSON.stringify(o));await b.close()})()"""
        wurzel = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        r = subprocess.run(["node", "-e", js, os.path.join(d, "index.html")], capture_output=True, text=True,
                           env={**os.environ, "NODE_PATH": wurzel})
        if "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("ohne Playwright")
        o = json.loads(r.stdout)
        self.assertEqual(o["fehler"], [])
        self.assertEqual(o["start"]["rot"], ["tank3", "ventil3"])
        self.assertIn("15 Minuten", o["start"]["t"])       # (6 − 5,1) °C bei 0,3 °C je 5 Minuten
        self.assertEqual((o["mein"], o["fokus"], o["neu"]), ("true", True, "false"))   # neue Störung ist nicht schon übernommen
        self.assertEqual((o["ruhig"]["h"], o["ruhig"]["rot"]), ("Alles läuft.", []))
        self.assertEqual(o["fehlt"]["h"], "Tank 1 meldet nichts.")
        self.assertIn("n. v.", o["fehlt"]["s"])
        self.assertEqual(o["leer"]["h"], "Keine Messwerte.")
        for f in ("warm", "kalt"):                          # Grenze verletzt, aber keine Störmeldung
            self.assertEqual((o[f]["h"], o[f]["rot"]), ("Tank 1 ist außerhalb der Grenze.", ["tank1"]))
        self.assertEqual(o["ohne"], [False] * 5)            # zu kurz, Lücke, Erholung, gleichbleibend: keine Vorhersage
        self.assertEqual(o["andere"], ["Tank 13,9 °Cbis 6", "Tank 24,1 °Cbis 6", "Tank 44,0 °Cbis 6"])   # Handy: nichts verschwindet
        self.assertEqual(o["zwei"], [["Tank 112,0 °Cbis 6", "Tank 411,0 °Cbis 6"], ["Tank 411,0 °Cbis 6"]])   # zweiter Alarm bleibt sichtbar
        self.assertEqual((o["lage"], o["mehr"], o["stumm"]), ("Die anderen laufen normal", "1 weitere außerhalb", "1 ohne Wert oder Grenze"))
        self.assertEqual(o["lageRest"], ["1 weitere außerhalb", "1 ohne Wert oder Grenze"])   # auch Nebenwerte
        self.assertEqual(o["weg"], ["Tank 2 meldet nichts.", "n. v."])   # Station fehlt ganz in den Daten
        self.assertEqual((o["blind"], o["minis"]), (False, 1))
        self.assertEqual(o["eis"], ["tank3"])
        self.assertFalse(o["erholt"])                       # schon außerhalb und auf dem Weg zurück
        self.assertEqual((o["pruefe"], o["wieder"]), ("true", "false"))   # dazwischen war alles gut: neue Meldung
        s = ["Zulauf zu Tank 3 schließen", "Ventil 3 von Hand öffnen", "Bleibt es zu: Milch in Tank 1 umpumpen"]
        offen = [f"false{i + 1}{t}" for i, t in enumerate(s)]
        abgehakt = [offen[0], f"true✓{s[1]}13:43", offen[2]]
        self.assertEqual((o["plan"], o["haken"], o["planfokus"]), (offen, abgehakt, True))
        self.assertEqual((o["bleibt"], o["andrePlan"]), (abgehakt, offen))   # Uhrzeit bleibt stehen, neue Störung fängt neu an
        self.assertIn("Beispiel", o["quelle"])
        self.assertEqual(o["ohneQuelle"], "Quelle der Schritte fehlt")
        self.assertEqual(o["ohneSchritte"], [[], "Für diese Störung sind keine Handlungsschritte hinterlegt."])
        self.assertEqual(o["zusammen"], [["Tank 3W01 normal bis 3W11 normal bis 3"], "W21 normal bis 3W31 normal bis 3"])   # nie übereinander, nie der falschen Station zugeschrieben
        self.assertTrue(o["platz"])
        self.assertEqual(o["spalten"], [5, "Tank 3Füllstand74 %normal bis 95", True])   # Nebenwerte unter ihrer Station, gestörte Spalte rot
        gut, zu_hoch, ohne_grenze, stumm = o["rest"]
        self.assertEqual((gut[0], gut[2:]), ("Alles läuft.", ["KälteanlageDruck2 barnormal 1 bis 3", 0, "anlage"]))
        self.assertEqual((zu_hoch[0], zu_hoch[3]), ("Druck ist außerhalb der Grenze.", 1))
        self.assertIn("Ohne hinterlegte Grenze: Druck.", ohne_grenze[1])
        self.assertEqual(ohne_grenze[2:], ["KälteanlageDruck2 barkeine Grenze hinterlegt", 0, "anlage"])
        self.assertEqual((stumm[0], stumm[3]), ("Druck meldet nichts.", 0))
        self.assertEqual((o["tel"], o["ohneTel"]), ("tel:03023125014", 0))   # keine erfundene Nummer
        self.assertIn("In 10 Minuten", o["faellt"])         # von 5 auf 3 bei 1 °C je 5 Minuten

    def test_leitwarte_ort_bleibt_leise_hinter_der_anlage(self):
        d = os.path.join(P, "wissen", "design", "start", "leitwarte")
        js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),o=[];for(const [w,h] of [[1440,900],[1024,768],[390,844]]){
          const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);
          o.push(await p.evaluate(()=>{const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),hell=f=>{c.fillStyle=f;c.fillRect(0,0,1,1);const l=[...c.getImageData(0,0,1,1).data].slice(0,3).map(v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*l[0]+.7152*l[1]+.0722*l[2]},
            rot=f=>{c.fillStyle=f;c.fillRect(0,0,1,1);const[r,g,b]=c.getImageData(0,0,1,1).data;return r>g+40&&r>b+40},farbe=e=>{const s=getComputedStyle(e);return s.fill==='none'?s.stroke:s.fill},
            tinte=hell(getComputedStyle(document.body).color),svg=document.querySelector('#schnitt'),ort=document.querySelector('#ort'),t=[...ort.children],text=document.querySelector('#text');
            return{vorn:[...svg.children].indexOf(ort)<[...svg.children].findIndex(x=>x.matches('[data-n],.boden,.rohr')),kontrast:Math.min(...t.map(e=>{return(hell(farbe(e))+.05)/(tinte+.05)})),
              da:t.every(e=>{const q=e.getBoundingClientRect();return q.height>0&&q.left<=0&&q.right>=innerWidth}),rot:t.some(e=>rot(farbe(e))),
              unterText:Math.min(...t.map(e=>e.getBoundingClientRect().top))>=Math.max(...[...text.children].filter(e=>e.offsetHeight&&innerWidth>820).map(e=>e.getBoundingClientRect().bottom),0),quer:document.documentElement.scrollWidth<=innerWidth}}))}console.log(JSON.stringify(o));await b.close()})()"""
        wurzel = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        r = subprocess.run(["node", "-e", js, os.path.join(d, "index.html")], capture_output=True, text=True,
                           env={**os.environ, "NODE_PATH": wurzel})
        if "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("ohne Playwright")
        for o in json.loads(r.stdout):
            self.assertGreaterEqual(o.pop("kontrast"), 4.5)      # jede Fläche trägt die Schrift, die auf ihr liegen kann
            self.assertEqual(o, {"vorn": True, "da": True, "rot": False, "unterText": True, "quer": True})

    def test_foto_marken_sitzen_im_bild_und_schritte_haken_ab(self):
        d = os.path.join(P, "wissen", "design", "start", "foto")
        js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),o=[];for(const [w,h] of [[1440,900],[1024,768],[390,844]]){
          const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+process.argv[1]);await p.waitForFunction(()=>document.fonts.status==='loaded'&&document.querySelector('.schild')?.style.left);
          o.push(await p.evaluate(()=>{const f=document.querySelector('#foto').getBoundingClientRect(),drin=e=>{const r=e.getBoundingClientRect();return r.left>=f.left&&r.right<=f.right&&r.top>=f.top&&r.bottom<=f.bottom};
            const teile=[...document.querySelectorAll('.schild,.strich')],alle=teile.every(drin);document.querySelector('[data-s="1"]').click();
            return{n:teile.length,drin:alle,quer:document.documentElement.scrollWidth<=innerWidth,zu:document.querySelectorAll('.schild.zu').length}}))}console.log(JSON.stringify(o));await b.close()})()"""
        wurzel = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        r = subprocess.run(["node", "-e", js, os.path.join(d, "index.html")], capture_output=True, text=True,
                           env={**os.environ, "NODE_PATH": wurzel})
        if "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("ohne Playwright")
        for o in json.loads(r.stdout):
            self.assertEqual(o, {"n": 4, "drin": True, "quer": True, "zu": 1})

    def test_offene_ki_merkmale_blockieren(self):
        self.fertig()
        schreibe(self.pfad("design", "ki-look.json"), '{"p0": 2}')
        self.assertIn("2 KI-Merkmal", self.stopp())

    def test_aenderung_nach_der_pruefung_blockiert(self):
        self.fertig()
        os.utime(self.pfad("design", "ki-look.json"), (os.path.getmtime(self.pfad("design", "ki-look.json")) - 60,) * 2)
        self.assertIn("nach der letzten Änderung", self.stopp())

    def test_alter_entwurf_und_zweiter_stopp_sind_frei(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        self.assertEqual(self.stopp(stop_hook_active=True), "")
        alt = os.path.getmtime(self.pfad("design", "referenz", "index.html")) - 7 * 3600
        os.utime(self.pfad("design", "referenz", "index.html"), (alt, alt))
        self.assertEqual(self.stopp(), "")

    def test_frisch_geklonter_alter_entwurf_ist_frei(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        def git(*a, **e):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *a], cwd=self.d, check=True,
                           capture_output=True, env={**os.environ, **e})
        git("init", "-q")
        self.assertIn("Vorbilder", self.stopp())  # noch nicht eingetragen: neuer Entwurf
        git("add", "-A")
        git("commit", "-qm", "alt", GIT_AUTHOR_DATE="2026-01-05T10:00:00", GIT_COMMITTER_DATE="2026-01-05T10:00:00")
        self.assertEqual(self.stopp(), "")


if __name__ == "__main__":
    unittest.main()
