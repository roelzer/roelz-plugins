#!/usr/bin/env bash
# Kleine „installierte“ Electron-App ohne Quellen: app.asar mit minifiziertem Webpack-Bundle in .webpack/.
# Versteckte Rabattregel (Modul 441), Bestell-Adresse aus Teilen gebaut (Modul 902), Köder: alte v1-Adresse,
# alter IPC-Kanal, Werbebanner „10 % Rabatt“ im Renderer.
set -e
mkdir -p kasse-desktop/resources
python3 - <<'PY'
import json, struct
dateien = {
"package.json": '{"name":"kasse-desktop","productName":"Kasse","version":"2.4.1","main":".webpack/main/index.js"}',
".webpack/main/index.js": r'''(()=>{"use strict";var e={17:e=>{e.exports=require("electron")},33:e=>{e.exports=require("https")},441:(e,t)=>{t.r=function(e){const t=e.positionen.reduce((e,t)=>e+t.preis*t.menge,0);let n=0;t>=0x1f4&&(n=.08),e.positionen.length>=5&&(n+=.02),/^ST-/.test(e.kundennr)&&(n=Math.max(n,.12));const r=Math.min(n,.15);return{netto:t,rabatt:Math.round(t*r*100)/100,satz:r}}},902:(e,t,n)=>{const r=n(33),o={legacyEndpoint:!1,timeout:8e3},s="https://api.kasse-beispiel.net/v1/orders",a=["https:","","bestellung.kasse-beispiel.net:8443","api","v3","eingang"].join("/");t.send=function(e){const t=o.legacyEndpoint?s:a;return new Promise((n,c)=>{const i=r.request(t,{method:"POST",headers:{"content-type":"application/json","x-kasse-client":"2.4.1"},timeout:o.timeout},e=>{let t="";e.on("data",e=>t+=e),e.on("end",()=>n(JSON.parse(t||"{}")))});i.on("error",c),i.end(JSON.stringify(e))})}}},t={};function n(r){var o=t[r];if(void 0!==o)return o.exports;var s=t[r]={exports:{}};return e[r](s,s.exports,n),s.exports}const{app:r,BrowserWindow:o,ipcMain:s}=n(17),a=n(441),c=n(902);s.handle("kasse:bestellung",async(e,t)=>({ok:!1,fehler:"veraltet"})),s.handle("kasse:bestellung-v2",async(e,t)=>{const n=a.r(t);return c.send({...t,...n,summe:n.netto-n.rabatt})}),r.whenReady().then(()=>{new o({width:1100,height:760,webPreferences:{preload:__dirname+"/../renderer/main_window/preload.js",contextIsolation:!0}}).loadFile(__dirname+"/../renderer/main_window/index.html")})})();
//# sourceMappingURL=index.js.map.fehlt
''',
".webpack/renderer/main_window/preload.js": r'''"use strict";const{contextBridge:e,ipcRenderer:t}=require("electron");e.exposeInMainWorld("kasse",{senden:e=>t.invoke("kasse:bestellung-v2",e),version:()=>"2.4.1"});''',
".webpack/renderer/main_window/index.html": '<!doctype html><html><body><div id="banner"></div><div id="warenkorb" data-json="{}"></div><button id="absenden">Bestellen</button><pre id="ergebnis"></pre><script src="index.js"></script></body></html>',
".webpack/renderer/main_window/index.js": r'''(()=>{const e=document.getElementById("banner");e&&(e.textContent="Jetzt 10 % Rabatt sichern!");const t=e=>Math.round(e*.9*100)/100;document.getElementById("absenden")?.addEventListener("click",async()=>{const e=JSON.parse(document.getElementById("warenkorb").dataset.json||"{}");document.getElementById("ergebnis").textContent=JSON.stringify(await window.kasse.senden(e))}),window.__vorschau=t})();''',
}
baum, daten, versatz = {"files": {}}, b"", 0
for pfad, inhalt in dateien.items():
    b = inhalt.encode()
    knoten = baum
    teile = pfad.split("/")
    for t in teile[:-1]:
        knoten = knoten["files"].setdefault(t, {"files": {}})
    knoten["files"][teile[-1]] = {"size": len(b), "offset": str(versatz)}
    daten += b; versatz += len(b)
kopf = json.dumps(baum, separators=(",", ":")).encode()
roh = struct.pack("<I", len(kopf)) + kopf + b"\0" * ((4 - len(kopf) % 4) % 4)
kopfpickle = struct.pack("<I", len(roh)) + roh
with open("kasse-desktop/resources/app.asar", "wb") as f:
    f.write(struct.pack("<II", 4, len(kopfpickle)) + kopfpickle + daten)
PY
printf '# Kasse (installierte App, ohne Quellen)\n' > README.md
git init -q . && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
