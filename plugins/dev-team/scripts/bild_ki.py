#!/usr/bin/env python3
"""Bild-KI-Hintergrund + Live-Overlay (Dev-Team, Designer). Nur kostenlose Wege, Werte nie im Bild.

  bild_ki.py erzeugen --motiv "<Motiv ohne Zahlen>" --ziel design/bild-ki/<name>.jpg
      Weg 1: Cloudflare Workers AI (flux-1-schnell, kostenlose Tagesmenge), wenn CLOUDFLARE_ACCOUNT_ID und
             CLOUDFLARE_API_TOKEN gesetzt sind. Höchstens TAGESGRENZE Bilder je Tag (weit unter der Freimenge).
      Weg 2 (Hand-Weg, Rückgabe 3): schreibt <name>.auftrag.md mit dem fertigen Prompt für die kostenlose
             Gemini-App oder den Cloudflare-Playground; das Bild kommt als <name>.jpg zurück.
  bild_ki.py pruefen <bild>      Texterkennung: Ziffern oder Schrift im Bild -> ABGELEHNT (Rückgabe 2);
                                 schreibt <name>.herkunft.json (Quelle, Modell, Prompt, Datum, Ergebnis).
  bild_ki.py overlay --bild <bild> --anker <anker.json> --ziel design/referenz/index.html
      Seite mit dem Bild als Hintergrund; jeder Wert aus anker.json sitzt in Prozent-Koordinaten darüber
      und kommt zur Laufzeit aus der Datenquelle (Standard /api/status). Fehlt er: „n. v.“.
Nur Standardbibliothek (Bildgröße über PIL, falls vorhanden). Der Schlüssel wird nie ausgegeben.
"""
import argparse
import base64
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

MODELL = "@cf/black-forest-labs/flux-1-schnell"
TAGESGRENZE = 40  # flux-1-schnell: höchstens ~43 Neuronen je Bild -> 40 Bilder < 1.800 von 10.000 freien Neuronen
ZAEHLER = os.path.join(os.path.expanduser("~"), ".cache", "dev-team", "bild-ki-zaehler.json")
SCHUTZ = ("no text, no letters, no numbers, no digits, no labels, no signs, no logos, no brand names, "
          "no screens or displays showing values, no gauges with readable scales, no watermark")
# Werte gehören ins Overlay, nie ins Motiv: Zahlen und Einheiten im Motiv werden abgelehnt.
WERT_MUSTER = re.compile(r"\d|°|%|\b(kW|MW|kWh|bar|m³|m3|rpm|U/min)\b", re.I)


def heute():
    return datetime.date.today().isoformat()


def zaehler_lesen():
    try:
        with open(ZAEHLER, encoding="utf-8") as f:
            d = json.load(f)
        return d if d.get("tag") == heute() else {"tag": heute(), "anzahl": 0}
    except (OSError, ValueError):
        return {"tag": heute(), "anzahl": 0}


def zaehler_erhoehen():
    d = zaehler_lesen()
    d["anzahl"] += 1
    os.makedirs(os.path.dirname(ZAEHLER), exist_ok=True)
    with open(ZAEHLER, "w", encoding="utf-8") as f:
        json.dump(d, f)


def prompt_bauen(motiv):
    if WERT_MUSTER.search(motiv):
        raise ValueError("Motiv enthält Zahlen oder Einheiten. Werte kommen als Overlay, nie ins Bild – "
                         "Motiv ohne Zahlen beschreiben (z. B. „zwei Kessel“ statt „2 Kessel mit 80 °C“).")
    return f"{motiv.strip().rstrip('.')}. Photorealistic, wide angle, calm areas for overlays. {SCHUTZ}."


def stamm(ziel):
    return os.path.splitext(ziel)[0]


def herkunft_schreiben(ziel, neu=False, **felder):
    pfad = stamm(ziel) + ".herkunft.json"
    alt = {}
    if os.path.exists(pfad) and not neu:
        with open(pfad, encoding="utf-8") as f:
            alt = json.load(f)
    alt.update(felder)
    alt.setdefault("hinweis", "KI-Bild, nur Hintergrund. Messwerte kommen als Overlay aus Live-Daten, nie aus dem Bild.")
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(alt, f, ensure_ascii=False, indent=2)
    return pfad


def cloudflare(prompt, ziel, schritte):
    konto, token = os.environ.get("CLOUDFLARE_ACCOUNT_ID", ""), os.environ.get("CLOUDFLARE_API_TOKEN", "")
    url = f"https://api.cloudflare.com/client/v4/accounts/{konto}/ai/run/{MODELL}"
    anfrage = urllib.request.Request(url, data=json.dumps({"prompt": prompt, "steps": schritte}).encode(),
                                     headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(anfrage, timeout=120) as r:
        antwort = json.loads(r.read())
    bild = (antwort.get("result") or {}).get("image")
    if not bild or len(base64.b64decode(bild)) < 100:
        raise RuntimeError(f"keine Bilddaten: {antwort.get('errors')}")
    with open(ziel, "wb") as f:
        f.write(base64.b64decode(bild))


def hand_weg(prompt, ziel):
    pfad = stamm(ziel) + ".auftrag.md"
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(f"""# Bild-KI-Auftrag (kostenlos, von Hand)

Kein Cloudflare-Zugang in dieser Sitzung. Einer dieser kostenlosen Wege, Prompt unten unverändert einfügen:
- Gemini-App (gemini.google.com, kostenloses Konto): „Erstelle ein Bild: …“
- Cloudflare-Playground (playground.ai.cloudflare.com), Modell flux-1-schnell

Bild speichern als `{os.path.basename(ziel)}` in diesem Ordner. Danach prüft der Designer es mit
`bild_ki.py pruefen` (keine Ziffern, keine Schrift im Bild).

Dauerhaft ohne Handarbeit: einmal ein Cloudflare-Token mit der Vorlage „Workers AI“ anlegen
(dash.cloudflare.com/profile/api-tokens) und als CLOUDFLARE_API_TOKEN und CLOUDFLARE_ACCOUNT_ID in die Umgebung legen.

## Prompt
```
{prompt}
```
""")
    return pfad


def erzeugen(a):
    try:
        prompt = prompt_bauen(a.motiv)
    except ValueError as e:
        print(f"ABGELEHNT: {e}")
        return 2
    os.makedirs(os.path.dirname(os.path.abspath(a.ziel)), exist_ok=True)
    # Neuer Lauf = neue Herkunft: nie ein altes „ok“ für ein Bild, das es so noch nicht gibt.
    herkunft_schreiben(a.ziel, neu=True, prompt=prompt, datum=heute(), ergebnis="offen", ziffern_geprueft=False)
    if not (os.environ.get("CLOUDFLARE_ACCOUNT_ID") and os.environ.get("CLOUDFLARE_API_TOKEN")):
        pfad = hand_weg(prompt, a.ziel)
        herkunft_schreiben(a.ziel, quelle="hand-weg (Gemini-App oder Cloudflare-Playground)", ergebnis="offen")
        print(f"HAND-WEG: {pfad} – Prompt einfügen, Bild als {a.ziel} speichern, dann `pruefen`.")
        return 3
    if zaehler_lesen()["anzahl"] >= TAGESGRENZE:
        print(f"GESPERRT: Tagesgrenze {TAGESGRENZE} Bilder erreicht (Kostenschutz). Morgen weiter oder Hand-Weg.")
        return 4
    try:
        cloudflare(prompt, a.ziel, a.schritte)
    except (urllib.error.URLError, OSError, RuntimeError, ValueError) as e:
        pfad = hand_weg(prompt, a.ziel)
        herkunft_schreiben(a.ziel, quelle="hand-weg (Cloudflare nicht erreichbar)", ergebnis="offen")
        print(f"Cloudflare nicht erreichbar ({type(e).__name__}). HAND-WEG: {pfad}")
        return 3
    zaehler_erhoehen()
    herkunft_schreiben(a.ziel, quelle="Cloudflare Workers AI (kostenlose Tagesmenge)", modell=MODELL)
    return pruefen_bild(a.ziel)


def ocr_funde(bild):
    """Wörter mit Ziffern (sicher > 60) oder Schrift ab 4 Buchstaben (sicher > 80)."""
    tsv = subprocess.run(["tesseract", bild, "stdout", "--psm", "11", "tsv"],
                         capture_output=True, text=True, check=True).stdout
    funde = []
    for zeile in tsv.splitlines()[1:]:
        teile = zeile.split("\t")
        if len(teile) < 12:
            continue
        wort, sicher = teile[11].strip(), float(teile[10] or -1)
        if re.search(r"\d", wort) and sicher > 60:
            funde.append(wort)
        elif len(re.sub(r"[^A-Za-zÄÖÜäöüß]", "", wort)) >= 4 and sicher > 80:
            funde.append(wort)
    return funde


def pruefen_bild(bild):
    if not os.path.isfile(bild):
        print(f"FEHLT: {bild}")
        return 1
    if not shutil.which("tesseract"):
        herkunft_schreiben(bild, ziffern_geprueft=False, ergebnis="nicht geprüft")
        print("NICHT GEPRÜFT: tesseract fehlt (apt-get install -y tesseract-ocr, Windows: winget install UB-Mannheim.TesseractOCR).")
        return 5
    try:
        funde = ocr_funde(bild)
    except subprocess.CalledProcessError:
        herkunft_schreiben(bild, ziffern_geprueft=False, ergebnis="nicht geprüft")
        print(f"NICHT GEPRÜFT: tesseract kann {bild} nicht lesen (Bild kaputt oder leer). Neu erzeugen.")
        return 5
    if funde:
        herkunft_schreiben(bild, ziffern_geprueft=True, ergebnis="abgelehnt", funde=funde)
        print(f"ABGELEHNT: Bild zeigt Ziffern oder Schrift ({', '.join(funde[:5])}). Neu erzeugen oder Stelle abdecken.")
        return 2
    herkunft_schreiben(bild, ziffern_geprueft=True, ergebnis="ok", funde=[])
    print(f"OK: {bild} ohne erkennbare Ziffern und Schrift.")
    return 0


def bildmasse(bild):
    try:
        from PIL import Image
        with Image.open(bild) as b:
            return b.size
    except Exception:
        return (16, 9)


def overlay(a):
    with open(a.anker, encoding="utf-8") as f:
        anker = json.load(f)
    breite, hoehe = bildmasse(a.bild)
    bild_rel = os.path.relpath(os.path.abspath(a.bild), os.path.dirname(os.path.abspath(a.ziel)))
    felder = []
    for w in anker["werte"]:
        felder.append(f'<div class="wert" style="left:{float(w["x"])}%;top:{float(w["y"])}%" '
                      f'data-quelle="{html.escape(w["quelle"])}" data-einheit="{html.escape(w.get("einheit", ""))}">'
                      f'<span class="titel">{html.escape(w["titel"])}</span><span class="zahl">n. v.</span></div>')
    titel = html.escape(anker.get("titel", "Leitwarte"))
    quelle = html.escape(anker.get("datenquelle", "/api/status"))
    seite = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titel}</title>
<style>
:root {{ --text:#F4F1EA; --gedaempft:#A8A29E; --veraltet:#78716C; --stoerung:#F87171; }}
body {{ margin:0; background:#0C0A09; color:var(--text); font-family:"IBM Plex Sans",system-ui,sans-serif; }}
.buehne {{ position:relative; width:min(100vw, calc(100vh * {breite} / {hoehe})); aspect-ratio:{breite}/{hoehe}; margin:0 auto; }}
.buehne img {{ position:absolute; inset:0; width:100%; height:100%; display:block; }}
.wert {{ position:absolute; transform:translate(-50%,-50%); padding:6px 10px; border-radius:8px;
  background:rgba(12,10,9,.72); backdrop-filter:blur(6px); border:1px solid rgba(255,255,255,.14); }}
.titel {{ display:block; font-size:12px; color:var(--gedaempft); }}
.zahl {{ font:600 22px/1.2 "IBM Plex Mono",ui-monospace,monospace; font-variant-numeric:tabular-nums; }}
.veraltet .zahl {{ color:var(--veraltet); }}
.veraltet .titel::after {{ content:" · veraltet"; }}
.herkunft {{ position:absolute; right:8px; bottom:6px; font-size:11px; color:var(--gedaempft); }}
@media (prefers-reduced-motion: no-preference) {{ .zahl {{ transition:color .25s ease-out; }} }}
</style></head>
<body>
<div class="buehne">
<img src="{html.escape(bild_rel)}" alt="Heizhaus (KI-Bild, nur Hintergrund)">
{chr(10).join(felder)}
<div class="herkunft">Bild: KI-generiert · Werte: live</div>
</div>
<script>
// Werte kommen nur aus der Datenquelle. Fehlt einer oder ist die Quelle weg: „n. v.“ bzw. „veraltet“.
// ?quelle= nur als Pfad auf demselben Server, nie eine fremde Adresse.
const WUNSCH = new URLSearchParams(location.search).get("quelle");
const QUELLE = WUNSCH && /^\\/(?![\\/\\\\])/.test(WUNSCH) ? WUNSCH : "{quelle}";
const holen = (d, pfad) => pfad.split(".").reduce((o, k) => (o == null ? undefined : o[k]), d);
const fmt = (v, e) => (typeof v === "number" ? v.toLocaleString("de-DE", {{maximumFractionDigits: 1}}) + (e ? " " + e : "")
  : (typeof v === "string" && v ? v : "n. v."));
async function laden() {{
  try {{
    const d = await (await fetch(QUELLE, {{cache: "no-store"}})).json();
    document.querySelectorAll(".wert").forEach(el => {{
      el.classList.remove("veraltet");
      el.querySelector(".zahl").textContent = fmt(holen(d, el.dataset.quelle), el.dataset.einheit);
    }});
  }} catch (e) {{
    document.querySelectorAll(".wert").forEach(el => el.classList.add("veraltet"));
  }}
}}
laden(); setInterval(laden, {int(anker.get("takt_ms", 2000))});
</script>
</body></html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(a.ziel)), exist_ok=True)
    with open(a.ziel, "w", encoding="utf-8") as f:
        f.write(seite)
    print(f"OK: {a.ziel} – {len(felder)} Werte als Overlay über {a.bild}, Quelle {anker.get('datenquelle', '/api/status')}.")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    u = p.add_subparsers(dest="befehl", required=True)
    e = u.add_parser("erzeugen")
    e.add_argument("--motiv", required=True)
    e.add_argument("--ziel", required=True)
    e.add_argument("--schritte", type=int, default=6, choices=range(1, 9))
    pr = u.add_parser("pruefen")
    pr.add_argument("bild")
    o = u.add_parser("overlay")
    o.add_argument("--bild", required=True)
    o.add_argument("--anker", required=True)
    o.add_argument("--ziel", required=True)
    a = p.parse_args(argv)
    if a.befehl == "erzeugen":
        return erzeugen(a)
    if a.befehl == "pruefen":
        return pruefen_bild(a.bild)
    return overlay(a)


if __name__ == "__main__":
    sys.exit(main())
