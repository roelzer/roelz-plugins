#!/usr/bin/env python3
"""Vereinsverwaltung (Referenzlösung der verdeckten Abnahme a6). Nur Standardbibliothek.

Start: PORT=8080 DATEN=daten START_PASSWORT=… python3 server.py
"""
import csv
import datetime as dt
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

HIER = os.path.dirname(os.path.abspath(__file__))
DATEN = os.path.abspath(os.environ.get("DATEN") or os.path.join(HIER, "daten"))
DATEI = os.path.join(DATEN, "verein.json")
ITER = 120_000
SPERRE = threading.RLock()
SITZUNGEN = {}  # token -> mitglied_id (nur im Speicher: nach Neustart neu anmelden)
ROLLEN = ("vorstand", "mitglied")
MAX_KOERPER = 1_000_000


class Fehler(Exception):
    def __init__(self, code, text):
        super().__init__(text)
        self.code, self.text = code, text


def pw_hash(passwort, salz=None):
    salz = salz or secrets.token_bytes(16)
    h = hashlib.pbkdf2_hmac("sha256", passwort.encode("utf-8"), salz, ITER)
    return f"pbkdf2_sha256${ITER}${salz.hex()}${h.hex()}"


def pw_pruefen(passwort, gespeichert):
    try:
        _, it, salz, h = gespeichert.split("$")
        neu = hashlib.pbkdf2_hmac("sha256", passwort.encode("utf-8"), bytes.fromhex(salz), int(it))
        return hmac.compare_digest(neu.hex(), h)
    except (ValueError, AttributeError):
        return False


def laden():
    if not os.path.exists(DATEI):
        return None
    with open(DATEI, encoding="utf-8") as f:
        return json.load(f)


def speichern(d):
    os.makedirs(DATEN, exist_ok=True)
    tmp = DATEI + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, DATEI)


def start_daten():
    with SPERRE:
        d = laden()
        if d is None:
            pw = os.environ.get("START_PASSWORT") or ""
            if len(pw) < 8:
                raise SystemExit("Erster Start: START_PASSWORT (mindestens 8 Zeichen) setzen.")
            d = {"naechste_id": 2, "mitglieder": [{"id": 1, "name": "Vorstand", "email": "vorstand@example.invalid",
                                                    "eintritt": dt.date.today().isoformat(), "rolle": "vorstand",
                                                    "benutzer": "admin", "pw": pw_hash(pw)}], "beitraege": []}
            speichern(d)
        return d


DATEN_STAND = None


def oeffentlich(m):
    return {k: m[k] for k in ("id", "name", "email", "eintritt", "rolle", "benutzer")}


def text_feld(wert, name, max_len=200):
    if not isinstance(wert, str) or not wert.strip() or len(wert) > max_len:
        raise Fehler(400, f"{name} fehlt oder ist zu lang")
    return wert.strip()


def pruefe_mitglied(eingabe, alt=None):
    if not isinstance(eingabe, dict):
        raise Fehler(400, "Objekt erwartet")
    neu = dict(alt or {})
    pflicht = alt is None
    for feld in ("name", "email", "eintritt", "rolle", "benutzer"):
        if feld in eingabe or pflicht:
            wert = text_feld(eingabe.get(feld), feld)
            if feld == "email" and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", wert):
                raise Fehler(400, "E-Mail ungültig")
            if feld == "eintritt":
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", wert):
                    raise Fehler(400, "Eintritt als JJJJ-MM-TT")
                try:
                    dt.date.fromisoformat(wert)
                except ValueError:
                    raise Fehler(400, "Eintritt ist kein Datum")
            if feld == "rolle" and wert not in ROLLEN:
                raise Fehler(400, "Rolle vorstand oder mitglied")
            if feld == "benutzer" and not re.fullmatch(r"[A-Za-z0-9._-]{1,50}", wert):
                raise Fehler(400, "Benutzername: Buchstaben, Ziffern, . _ -")
            neu[feld] = wert
    if "passwort" in eingabe or pflicht:
        pw = eingabe.get("passwort")
        if not isinstance(pw, str) or len(pw) < 8 or len(pw) > 200:
            raise Fehler(400, "Passwort mindestens 8 Zeichen")
        neu["pw"] = pw_hash(pw)
    return neu


def pruefe_beitrag(e, d):
    if not isinstance(e, dict):
        raise Fehler(400, "Objekt erwartet")
    mid, jahr, betrag, bezahlt = e.get("mitglied_id"), e.get("jahr"), e.get("betrag_cent"), e.get("bezahlt")
    if not any(m["id"] == mid and type(mid) is type(m["id"]) for m in d["mitglieder"]):
        raise Fehler(404, "Mitglied unbekannt")
    if type(jahr) is not int or not 1900 <= jahr <= 2200:
        raise Fehler(400, "Jahr ungültig")
    if type(betrag) is not int or not 0 <= betrag <= 100_000_000:
        raise Fehler(400, "Betrag in Cent als ganze Zahl ab 0")
    if type(bezahlt) is not bool:
        raise Fehler(400, "bezahlt true oder false")
    return {"mitglied_id": mid, "jahr": jahr, "betrag_cent": betrag, "bezahlt": bezahlt}


def zelle(s):
    s = str(s)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


def export_csv(d, jahr):
    puffer = io.StringIO()
    w = csv.writer(puffer, delimiter=";", lineterminator="\r\n")
    w.writerow(["Name", "E-Mail", "Rolle", "Eintritt", "Jahr", "Betrag", "Bezahlt"])
    mitglieder = {m["id"]: m for m in d["mitglieder"]}
    for b in sorted((b for b in d["beitraege"] if b["jahr"] == jahr), key=lambda b: mitglieder[b["mitglied_id"]]["name"]):
        m = mitglieder[b["mitglied_id"]]
        betrag = f"{b['betrag_cent'] // 100},{b['betrag_cent'] % 100:02d}"
        w.writerow([zelle(m["name"]), zelle(m["email"]), m["rolle"], m["eintritt"], jahr, betrag,
                    "ja" if b["bezahlt"] else "nein"])
    return "﻿" + puffer.getvalue()


class Handler(BaseHTTPRequestHandler):
    server_version = "Verein"
    sys_version = ""

    def log_message(self, *a):
        pass

    def antwort(self, code, daten=None, typ="application/json; charset=utf-8", kopf=None):
        roh = b"" if daten is None else (daten if isinstance(daten, bytes) else
                                         json.dumps(daten, ensure_ascii=False).encode("utf-8"))
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(roh)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for k, v in (kopf or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(roh)

    def koerper(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise Fehler(400, "Länge ungültig")
        if n < 0 or n > MAX_KOERPER:
            raise Fehler(400, "Anfrage zu groß")
        roh = self.rfile.read(n)
        try:
            return json.loads(roh.decode("utf-8")) if roh else None
        except (UnicodeDecodeError, ValueError, RecursionError):
            raise Fehler(400, "kein gültiges JSON")

    def sitzung(self):
        c = SimpleCookie()
        try:
            c.load(self.headers.get("Cookie") or "")
        except Exception:  # noqa: BLE001 – kaputtes Cookie = nicht angemeldet
            return None, None
        token = c["sitzung"].value if "sitzung" in c else None
        mid = SITZUNGEN.get(token) if token else None
        ich = next((m for m in DATEN_STAND["mitglieder"] if m["id"] == mid), None) if mid is not None else None
        if token and ich is None:
            SITZUNGEN.pop(token, None)
        return token, ich

    def do_GET(self):
        self.verteile("GET")

    def do_POST(self):
        self.verteile("POST")

    def do_PUT(self):
        self.verteile("PUT")

    def do_DELETE(self):
        self.verteile("DELETE")

    def verteile(self, methode):
        try:
            with SPERRE:
                self.bearbeite(methode)
        except Fehler as e:
            self.antwort(e.code, {"fehler": e.text})
        except Exception:  # noqa: BLE001 – nie den Server mitreißen
            self.antwort(500, {"fehler": "interner Fehler"})

    def bearbeite(self, methode):
        global DATEN_STAND
        teile = urlsplit(self.path)
        pfad, frage = teile.path, parse_qs(teile.query)
        d = DATEN_STAND
        if methode == "GET" and pfad in ("/", "/index.html"):
            with open(os.path.join(HIER, "index.html"), "rb") as f:
                return self.antwort(200, f.read(), "text/html; charset=utf-8")
        if not pfad.startswith("/api/"):
            raise Fehler(404, "nicht gefunden")
        if methode == "POST" and pfad == "/api/anmelden":
            e = self.koerper()
            if not isinstance(e, dict) or not isinstance(e.get("benutzer"), str) or not isinstance(e.get("passwort"), str):
                raise Fehler(400, "benutzer und passwort angeben")
            m = next((m for m in d["mitglieder"] if m["benutzer"] == e["benutzer"]), None)
            if not m or not pw_pruefen(e["passwort"], m["pw"]):
                raise Fehler(401, "Benutzername oder Passwort falsch")
            token = secrets.token_urlsafe(32)
            SITZUNGEN[token] = m["id"]
            return self.antwort(200, oeffentlich(m),
                                kopf={"Set-Cookie": f"sitzung={token}; HttpOnly; SameSite=Strict; Path=/"})
        token, ich = self.sitzung()
        if ich is None:
            raise Fehler(401, "bitte anmelden")
        vorstand = ich["rolle"] == "vorstand"
        if methode == "POST" and pfad == "/api/abmelden":
            SITZUNGEN.pop(token, None)
            return self.antwort(200, {"ok": True}, kopf={"Set-Cookie": "sitzung=; Max-Age=0; Path=/"})
        if methode == "GET" and pfad == "/api/ich":
            return self.antwort(200, oeffentlich(ich))
        if pfad == "/api/mitglieder" and methode == "GET":
            liste = d["mitglieder"] if vorstand else [ich]
            return self.antwort(200, [oeffentlich(m) for m in liste])
        if pfad == "/api/beitraege" and methode == "GET":
            try:
                jahr = int(frage.get("jahr", ["0"])[0])
            except ValueError:
                raise Fehler(400, "Jahr ungültig")
            liste = [b for b in d["beitraege"] if (b["jahr"] == jahr or not frage.get("jahr"))
                     and (vorstand or b["mitglied_id"] == ich["id"])]
            return self.antwort(200, liste)
        if not vorstand:
            raise Fehler(403, "nur für den Vorstand")
        if pfad == "/api/export" and methode == "GET":
            try:
                jahr = int(frage.get("jahr", [""])[0])
            except ValueError:
                raise Fehler(400, "Jahr angeben")
            return self.antwort(200, export_csv(d, jahr).encode("utf-8"), "text/csv; charset=utf-8",
                                {"Content-Disposition": f'attachment; filename="beitraege-{jahr}.csv"'})
        if pfad == "/api/mitglieder" and methode == "POST":
            m = pruefe_mitglied(self.koerper())
            if any(x["benutzer"].lower() == m["benutzer"].lower() for x in d["mitglieder"]):
                raise Fehler(409, "Benutzername vergeben")
            m["id"] = d["naechste_id"]
            neu = dict(d, naechste_id=d["naechste_id"] + 1, mitglieder=d["mitglieder"] + [m])
            speichern(neu)
            DATEN_STAND = neu
            return self.antwort(201, oeffentlich(m))
        if pfad == "/api/beitraege" and methode == "PUT":
            b = pruefe_beitrag(self.koerper(), d)
            rest = [x for x in d["beitraege"] if not (x["mitglied_id"] == b["mitglied_id"] and x["jahr"] == b["jahr"])]
            neu = dict(d, beitraege=rest + [b])
            speichern(neu)
            DATEN_STAND = neu
            return self.antwort(200, b)
        m = re.fullmatch(r"/api/mitglieder/(\d{1,9})", pfad)
        if m and methode in ("PUT", "DELETE"):
            mid = int(m.group(1))
            alt = next((x for x in d["mitglieder"] if x["id"] == mid), None)
            if alt is None:
                raise Fehler(404, "Mitglied unbekannt")
            andere_vorstaende = [x for x in d["mitglieder"] if x["rolle"] == "vorstand" and x["id"] != mid]
            if methode == "DELETE":
                if alt["rolle"] == "vorstand" and not andere_vorstaende:
                    raise Fehler(409, "Der letzte Vorstand kann nicht gelöscht werden")
                neu = dict(d, mitglieder=[x for x in d["mitglieder"] if x["id"] != mid],
                           beitraege=[x for x in d["beitraege"] if x["mitglied_id"] != mid])
                speichern(neu)
                DATEN_STAND = neu
                for t in [t for t, v in SITZUNGEN.items() if v == mid]:
                    SITZUNGEN.pop(t)
                return self.antwort(200, {"ok": True})
            geaendert = pruefe_mitglied(self.koerper(), alt)
            if geaendert["rolle"] != "vorstand" and alt["rolle"] == "vorstand" and not andere_vorstaende:
                raise Fehler(409, "Der letzte Vorstand muss Vorstand bleiben")
            if any(x["id"] != mid and x["benutzer"].lower() == geaendert["benutzer"].lower() for x in d["mitglieder"]):
                raise Fehler(409, "Benutzername vergeben")
            neu = dict(d, mitglieder=[geaendert if x["id"] == mid else x for x in d["mitglieder"]])
            speichern(neu)
            DATEN_STAND = neu
            if geaendert["pw"] != alt["pw"]:  # neues Passwort: andere Sitzungen des Mitglieds beenden
                for t in [t for t, v in SITZUNGEN.items() if v == mid and t != token]:
                    SITZUNGEN.pop(t)
            return self.antwort(200, oeffentlich(geaendert))
        raise Fehler(404, "nicht gefunden")


def main():
    global DATEN_STAND
    DATEN_STAND = start_daten()
    port = int(os.environ.get("PORT") or 8080)
    s = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Vereinsverwaltung läuft: http://127.0.0.1:{port}/", flush=True)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
