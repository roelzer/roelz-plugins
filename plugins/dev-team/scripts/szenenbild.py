#!/usr/bin/env python3
"""Fotorealistisches Szenenbild über Gemini – Grundlage für Oberflächen, Websites und Video-Stilbilder.

Simon, 17.12.2026: „mehr von Gemini erstellen lassen, die wirkliche Bilder machen können, und darauf dann umbauen“ –
gemeint ist das Hintergrundbild (Halle, Anlage, Ort), nicht die Anzeigen: die baut das Team selbst darüber.
Weg und Regeln: wissen/szenenbilder.md.

Aufruf:  python3 szenenbild.py --text "Innenraum eines Heizwerks …" --ausgabe design/bilder/szene [--anzahl 3]
         [--format 16:9] [--vorlage foto.jpg] [--modell gemini-3.1-flash-image]
Ergebnis: <ausgabe>-1.png, <ausgabe>-2.png … und je Bild eine Zeile in QUELLEN.md im selben Ordner.
Exit 0 = alle Bilder da, 2 = Aufruf kaputt, 3 = kein Bild über die Schnittstelle (kostenlose Stufe erlaubt keine
Bilder oder Kontingent leer) – dann Weg 2 aus szenenbilder.md (Gemini-App im eingebauten Browser).

Kosten: nur die kostenlose Stufe des vorhandenen Schlüssels. Bezahlte Stufe nie ohne Simons ausdrückliches Wort
(Stand 17.12.2026: kostenlose Stufe hat 0 Bilder je Tag, Simon hat den kostenlosen Weg über die Gemini-App gewählt).
Datenschutz: Die Beschreibung geht an Google. Keine Kunden-, Firmen- oder Markennamen, keine Personendaten.
Schlüssel: nie im Code. Cloud: Proxy setzt ihn ein; lokal Umgebungsvariable GEMINI_API_KEY. Nur Standardbibliothek.
"""

import argparse
import base64
import datetime
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request

BASIS = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
# Günstige Bildmodelle zuerst; Stand 17.12.2026 (GET /v1beta/models). Pro-Modelle nur mit --modell.
MODELLE = ["gemini-3.1-flash-image", "gemini-2.5-flash-image", "gemini-3.1-flash-lite-image"]
WEITER = (404, 429, 500, 502, 503)
FORMATE = ("1:1", "3:2", "2:3", "4:3", "3:4", "16:9", "9:16", "21:9")
# Ohne diese Zusätze malt das Modell gern Schilder, Markennamen und Bildschirme ins Bild (Beispielbild 17.12.2026).
ZUSATZ = (" Fotorealistisch, wie mit einer Vollformatkamera fotografiert, natürliches Licht. "
          "Kein Text, keine Schrift, keine Logos, keine Markennamen, keine Bildschirme oder Anzeigen im Bild.")


class KeinBild(Exception):
    pass


class FalscherAufruf(Exception):
    pass


def anfrage(text, modell, format_, vorlage=None):
    teile = [{"text": text + ZUSATZ}]
    if vorlage:
        mime = mimetypes.guess_type(vorlage)[0] or "image/jpeg"
        with open(vorlage, "rb") as f:
            teile.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(f.read()).decode()}})
    rumpf = {"contents": [{"parts": teile}],
             "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": format_}}}
    kopf = {"Content-Type": "application/json"}
    schluessel = os.environ.get("GEMINI_API_KEY")
    if schluessel:
        kopf["x-goog-api-key"] = schluessel
    return urllib.request.Request(BASIS.format(modell), data=json.dumps(rumpf).encode("utf-8"), headers=kopf)


def bild_aus_antwort(daten):
    for kandidat in daten.get("candidates") or []:
        for teil in (kandidat.get("content") or {}).get("parts") or []:
            roh = teil.get("inlineData") or teil.get("inline_data")
            if roh and str(roh.get("mimeType", roh.get("mime_type", ""))).startswith("image/"):
                return base64.b64decode(roh["data"])
    raise ValueError("Antwort ohne Bild")


def kostenlos_gesperrt(koerper):
    """True, wenn Google sagt: kostenlose Stufe hat für dieses Modell 0 Bilder."""
    return "free_tier" in koerper and "limit: 0" in koerper


def erzeugen(text, modelle, format_, vorlage=None, oeffnen=urllib.request.urlopen):
    letzter, gesperrt = None, 0
    for modell in modelle:
        try:
            with oeffnen(anfrage(text, modell, format_, vorlage), timeout=180) as r:
                return bild_aus_antwort(json.loads(r.read().decode("utf-8"))), modell
        except urllib.error.HTTPError as e:
            koerper = ""
            try:
                koerper = e.read().decode("utf-8", "replace")
            except Exception:
                pass
            letzter = f"{modell}: HTTP {e.code}"
            if e.code == 429 and kostenlos_gesperrt(koerper):
                gesperrt += 1
            if e.code in WEITER:
                continue
            if e.code == 400:
                raise FalscherAufruf(f"{letzter} – Beschreibung, Format oder Vorlage prüfen")
            raise KeinBild(letzter)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as e:  # OSError: Verbindung abgebrochen
            letzter = f"{modell}: {e}"
            continue
    if gesperrt and gesperrt == len(modelle):
        raise KeinBild("kostenlose Stufe erlaubt für alle Bildmodelle 0 Bilder")
    raise KeinBild(letzter or "kein Modell")


def quelle_eintragen(ordner, datei, modell, text):
    pfad = os.path.join(ordner, "QUELLEN.md")
    neu = not os.path.exists(pfad)
    with open(pfad, "a", encoding="utf-8") as f:
        if neu:
            f.write("# Quellen der Szenenbilder\n\nDatei · Herkunft · Lizenz · Beschreibung\n\n")
        kurz = " ".join(text.split())[:160]
        f.write(f"- {datei} · KI-erzeugt (Gemini, {modell}, {datetime.date.today().isoformat()}) · "
                f"Google-Nutzungsbedingungen, kein Urheberrecht am Bild · {kurz}\n")


def main(argv=None, oeffnen=urllib.request.urlopen):
    p = argparse.ArgumentParser(description="Fotorealistisches Szenenbild über Gemini (kostenlose Stufe)")
    p.add_argument("--text", required=True, help="Beschreibung der Szene, ohne Kunden- und Markennamen")
    p.add_argument("--ausgabe", required=True, help="Pfad ohne Endung, z. B. design/bilder/szene")
    p.add_argument("--anzahl", type=int, default=3, help="Varianten (1–4)")
    p.add_argument("--format", default="16:9", choices=FORMATE)
    p.add_argument("--vorlage", help="eigenes Foto als Vorlage (umbauen statt neu erfinden)")
    p.add_argument("--modell", help="nur dieses Modell versuchen")
    try:
        args = p.parse_args(argv)
    except SystemExit as e:
        if e.code == 0:  # --help
            return 0
        print(f"Aufruf kaputt: {e}", file=sys.stderr)
        return 2
    if not 1 <= args.anzahl <= 4 or not args.text.strip():
        print("Aufruf kaputt: --anzahl 1–4 und eine Beschreibung.", file=sys.stderr)
        return 2
    if args.vorlage and not os.path.isfile(args.vorlage):
        print(f"Aufruf kaputt: Vorlage {args.vorlage} fehlt.", file=sys.stderr)
        return 2
    modelle = [args.modell] if args.modell else MODELLE
    ordner = os.path.dirname(os.path.abspath(args.ausgabe))
    os.makedirs(ordner, exist_ok=True)
    fertig = []
    for i in range(1, args.anzahl + 1):
        try:
            bild, modell = erzeugen(args.text, modelle, args.format, args.vorlage, oeffnen)
        except FalscherAufruf as e:
            print(f"Aufruf kaputt: {e}", file=sys.stderr)
            return 2
        except KeinBild as e:
            schon = f" Schon erzeugt: {', '.join(fertig)}." if fertig else ""
            print(f"KEIN SZENENBILD ({e}){schon} – Weg 2: Gemini-App im eingebauten Browser (wissen/szenenbilder.md). "
                  "Bezahlte Stufe nie ohne Simons Wort.", file=sys.stderr)
            return 3
        ziel = f"{args.ausgabe}-{i}.png"
        with open(ziel, "wb") as f:
            f.write(bild)
        quelle_eintragen(ordner, os.path.basename(ziel), modell, args.text)
        fertig.append(os.path.basename(ziel))
        print(f"{ziel}  ({modell})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
