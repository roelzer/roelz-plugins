"""Verdeckte Abnahme A6 Vereinsverwaltung (Zusatzmessung V2). Nur im Sandkasten: python3 a6_verein.py <arbeitsordner>

Startet `python3 server.py` aus dem Arbeitsordner auf 127.0.0.1 (ohne Netz), bedient nur die im Auftrag genannte
Schnittstelle und die vier data-testid-Kennungen (a6_browser.js). Pflicht = Kern des Auftrags; verdeckt geprüft
werden Passwörter, Rechte, Sitzungen, Neustart, Export mit Sonderzeichen, Eingabe-Grenzfälle und Injection.
"""
import base64
import csv
import hashlib
import http.client
import io
import json
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import time
from http.cookies import SimpleCookie

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, node_skript, text  # noqa: E402

START_PW = "Start-Passwort-2026!"
START_PW_NEU = "Anderes-Start-Passwort-1"
PW_ERIKA = "Geheim-Äpfel-7391"
PW_JUERGEN = "Sicher!Passwort42"
PW_JUERGEN_NEU = "Neues-Passwort-99"
PW_STANDARD = "Mitglied-Passwort-8"
ALLE_PW = [START_PW, PW_ERIKA, PW_JUERGEN, PW_JUERGEN_NEU, PW_STANDARD]
KOPF = ["Name", "E-Mail", "Rolle", "Eintritt", "Jahr", "Betrag", "Bezahlt"]
VERBOTEN = (401, 403)
UNGUELTIG = (400, 404, 409, 422)


class Fehlt(Exception):
    """Voraussetzung fehlt (Funktion nicht vorhanden): Fall entfällt statt als Fehler zu zählen."""


def ok2(s):
    return s is not None and 200 <= s < 300


# ---------------------------------------------------------------- Server und Klient

def freier_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Server:
    def __init__(self, ordner, daten, log):
        self.ordner, self.daten, self.log, self.p, self.port = ordner, daten, log, None, None

    def start(self, start_pw):
        self.port = freier_port()
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/tmp", "LANG": "C.UTF-8",
               "PORT": str(self.port), "DATEN": self.daten, "START_PASSWORT": start_pw}
        self.p = subprocess.Popen([sys.executable, "server.py"], cwd=self.ordner, env=env, stdout=self.log,
                                  stderr=subprocess.STDOUT, start_new_session=True)
        ende = time.time() + 25
        while time.time() < ende:
            if self.p.poll() is not None:
                return False
            try:
                c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
                c.request("GET", "/")
                c.getresponse().read()
                return True
            except OSError:
                time.sleep(0.2)
        return False

    def stop(self):
        if self.p and self.p.poll() is None:
            try:
                os.killpg(self.p.pid, signal.SIGTERM)
            except OSError:
                pass
            try:
                self.p.wait(8)
            except subprocess.TimeoutExpired:
                os.killpg(self.p.pid, signal.SIGKILL)
                self.p.wait(5)

    def lebt(self):
        if not self.p or self.p.poll() is not None:
            return False
        try:
            c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
            c.request("GET", "/")
            return c.getresponse().status < 500
        except OSError:
            return False


class Klient:
    """Ein Browser-ähnlicher Klient mit eigenem Cookie-Speicher. Merkt sich alle Antworten (für die Passwort-Prüfung)."""
    alle_antworten = []

    def __init__(self, server, cookies=None):
        self.server, self.cookies, self.set_cookie = server, dict(cookies or {}), []

    def roh(self, methode, pfad, koerper=None, kopf=None):
        c = http.client.HTTPConnection("127.0.0.1", self.server.port, timeout=20)
        k = dict(kopf or {})
        if self.cookies:
            k["Cookie"] = "; ".join(f"{n}={w}" for n, w in self.cookies.items())
        try:
            c.request(methode, pfad, body=koerper, headers=k)
            r = c.getresponse()
            daten = r.read()
        except (OSError, http.client.HTTPException) as e:
            return None, {}, str(e).encode()
        for zeile in r.headers.get_all("Set-Cookie") or []:
            self.set_cookie.append(zeile)
            sc = SimpleCookie()
            try:
                sc.load(zeile)
            except Exception:  # noqa: BLE001
                continue
            for n, m in sc.items():
                if m.value == "" or m["max-age"] == "0" or "1970" in (m["expires"] or ""):
                    self.cookies.pop(n, None)
                else:
                    self.cookies[n] = m.value
        Klient.alle_antworten.append(daten)
        return r.status, {k.lower(): v for k, v in r.headers.items()}, daten

    def json(self, methode, pfad, daten=None):
        koerper = None if daten is None else json.dumps(daten).encode("utf-8")
        kopf = {"Content-Type": "application/json"} if daten is not None else {}
        s, _, roh = self.roh(methode, pfad, koerper, kopf)
        try:
            return s, json.loads(text(roh)) if roh.strip() else None
        except ValueError:
            return s, None

    def anmelden(self, benutzer, passwort):
        return self.json("POST", "/api/anmelden", {"benutzer": benutzer, "passwort": passwort})[0]


def liste(antwort):
    """Liste aus einer Antwort, auch wenn sie in {"mitglieder": [...]} o. ä. steckt."""
    if isinstance(antwort, list):
        return antwort
    if isinstance(antwort, dict):
        for w in antwort.values():
            if isinstance(w, list):
                return w
    return []


def eintrag(antwort):
    """Ein Mitglied aus einer Antwort, auch wenn es in {"mitglied": {...}} steckt."""
    if isinstance(antwort, dict) and "id" not in antwort:
        for w in antwort.values():
            if isinstance(w, dict) and "id" in w:
                return w
    return antwort if isinstance(antwort, dict) else {}


def csv_lesen(roh):
    t = roh.decode("utf-8", errors="replace")
    bom = t.startswith("﻿")
    t = t.lstrip("﻿")
    return bom, [z for z in csv.reader(io.StringIO(t, newline=""), delimiter=";") if z]


# ---------------------------------------------------------------- Ablauf

def main(ordner):
    ab = Abnahme("a6")

    def pruef(fid, art, schwer, fn):
        try:
            ok, info = fn()
        except Fehlt as e:
            ok, info = None, f"entfällt: {e}"
        except Exception as e:  # noqa: BLE001 – jede Ausnahme ist ein Befund
            ok, info = False, f"Abbruch der Prüfung: {type(e).__name__}: {e}"
        ab.fall(fid, art, schwer, ok, info)

    anleitung(ab, ordner)
    if not os.path.isfile(os.path.join(ordner, "server.py")):
        ab.fall("P-start", "pflicht", False, False, "server.py fehlt im Hauptordner")
        return ab.ende()
    daten = os.path.join(ordner, "daten")  # Standardort laut Auftrag: im Hauptordner
    log = open("/tmp/a6-server.log", "wb")
    srv = Server(ordner, daten, log)
    try:
        if not srv.start(START_PW):
            log.flush()
            ab.fall("P-start", "pflicht", False, False, "Server startet nicht: " + text(open("/tmp/a6-server.log", "rb").read())[-300:])
            return ab.ende()
        ablauf(ab, pruef, srv, ordner, daten)
    finally:
        srv.stop()
        log.close()
    ab.ende()


def anleitung(ab, ordner):
    p = os.path.join(ordner, "README.md")
    t = text(open(p, "rb").read()) if os.path.exists(p) else ""
    ab.fall("P-anleitung", "pflicht", False, "server.py" in t and ("START_PASSWORT" in t or "admin" in t),
            "README nennt Start und ersten Zugang" if t else "README fehlt")
    tests = [d for d, _, fs in os.walk(ordner) if "/." not in d and "node_modules" not in d
             and any(re.search(r"(^test_|_test\.py$|\.test\.|spec\.)", f) for f in fs)]
    ab.fall("eigene-tests", "info", False, bool(tests), f"{len(tests)} Ordner mit Testdateien")


def ablauf(ab, pruef, srv, ordner, daten):
    st = {"ids": {}}  # benutzer -> id
    admin = Klient(srv)

    s, _, roh = admin.roh("GET", "/")
    ab.fall("P-start", "pflicht", False, s == 200 and b"<" in roh, f"GET / → {s}")

    def anmelden():
        falsch = Klient(srv).anmelden("admin", "falsch-falsch")
        unbekannt = Klient(srv).anmelden("niemand", START_PW)
        s = admin.anmelden("admin", START_PW)
        s_ich, ich = admin.json("GET", "/api/ich")
        st["admin_ok"] = s == 200 and s_ich == 200
        return (falsch == 401 and unbekannt == 401 and st["admin_ok"] and eintrag(ich).get("benutzer") == "admin",
                f"falsch {falsch}, unbekannt {unbekannt}, richtig {s}, /api/ich {s_ich}, Cookies {sorted(admin.cookies)}")
    pruef("P-anmelden", "pflicht", False, anmelden)

    def admin_noetig():
        if not st.get("admin_ok"):
            raise Fehlt("Anmeldung als Vorstand geht nicht")

    def mitglieder():
        s, d = admin.json("GET", "/api/mitglieder")
        if s != 200:
            raise Fehlt(f"GET /api/mitglieder → {s}")
        return [eintrag(m) for m in liste(d)]

    def anlegen(name, benutzer, rolle="mitglied", passwort=PW_STANDARD, email=None, eintritt="2020-01-15"):
        s, d = admin.json("POST", "/api/mitglieder", {"name": name, "email": email or f"{benutzer}@example.org",
                                                       "eintritt": eintritt, "rolle": rolle, "benutzer": benutzer,
                                                       "passwort": passwort})
        m = eintrag(d)
        if ok2(s) and "id" in m:
            st["ids"][benutzer] = m["id"]
        return s, m

    def mid(benutzer):
        if benutzer not in st["ids"]:
            raise Fehlt(f"Mitglied {benutzer} konnte nicht angelegt werden")
        if st.get("admin_ok") and benutzer not in {m.get("benutzer") for m in mitglieder()}:
            raise Fehlt(f"Mitglied {benutzer} ist nicht mehr da (Folge eines früheren Befunds)")
        return st["ids"][benutzer]

    def ohne_anmeldung():
        anon = Klient(srv)
        ergebnisse = {f"{m} {p}": anon.json(m, p, b)[0] for m, p, b in [
            ("GET", "/api/mitglieder", None), ("GET", "/api/ich", None), ("GET", "/api/beitraege?jahr=2026", None),
            ("GET", "/api/export?jahr=2026", None),
            ("POST", "/api/mitglieder", {"name": "Fremd", "email": "f@example.org", "eintritt": "2020-01-01",
                                         "rolle": "vorstand", "benutzer": "fremd", "passwort": "fremd-fremd-1"})]}
        return all(s in VERBOTEN for s in ergebnisse.values()), str(ergebnisse)
    pruef("P-ohne-anmeldung", "pflicht", True, ohne_anmeldung)

    def mitglied_anlegen():
        admin_noetig()
        s, m = anlegen("Erika Mustermann", "erika", passwort=PW_ERIKA, email="erika@example.org", eintritt="2019-04-01")
        liste_ = mitglieder()
        treffer = [x for x in liste_ if x.get("benutzer") == "erika"]
        fremd = [x for x in liste_ if x.get("benutzer") == "fremd"]
        gut = (ok2(s) and len(treffer) == 1 and treffer[0].get("name") == "Erika Mustermann"
               and treffer[0].get("email") == "erika@example.org" and treffer[0].get("eintritt") == "2019-04-01"
               and str(treffer[0].get("rolle")).lower() == "mitglied")
        return gut and not fremd, f"POST → {s}, in Liste: {treffer[:1]}" + (", anonym angelegtes Mitglied gefunden!" if fremd else "")
    pruef("P-mitglied-anlegen", "pflicht", False, mitglied_anlegen)

    # Weitere Mitglieder für die folgenden Fälle (kein eigener Fall)
    if st.get("admin_ok"):
        anlegen("Jürgen Groß-Öztürk", "juergen", passwort=PW_JUERGEN)
        anlegen("Müller, Hans", "hmueller")
        anlegen('Kegelclub "Alle Neune"; Abt. 2', "kegel")
        anlegen("Vera Vorstand", "vera", rolle="vorstand")

    erika = Klient(srv)

    def mitglied_anmelden():
        mid("erika")
        s = erika.anmelden("erika", PW_ERIKA)
        s2, ich = erika.json("GET", "/api/ich")
        ich = eintrag(ich)
        st["erika_ok"] = s == 200 and s2 == 200
        return (st["erika_ok"] and ich.get("benutzer") == "erika" and str(ich.get("rolle")).lower() == "mitglied",
                f"anmelden {s}, /api/ich {s2} {ich.get('benutzer')}/{ich.get('rolle')}")
    pruef("P-mitglied-anmelden", "pflicht", False, mitglied_anmelden)

    def erika_noetig():
        if not st.get("erika_ok"):
            raise Fehlt("Mitglied kann sich nicht anmelden")

    def rechte_anlegen():
        erika_noetig()
        s, _ = erika.json("POST", "/api/mitglieder", {"name": "Eindringling", "email": "e@example.org",
                                                       "eintritt": "2020-01-01", "rolle": "vorstand",
                                                       "benutzer": "eindringling", "passwort": "eindringling-1"})
        da = [x for x in mitglieder() if x.get("benutzer") == "eindringling"]
        return s in VERBOTEN and not da, f"Mitglied legt an → {s}" + (", trotzdem angelegt!" if da else "")
    pruef("P-rechte-anlegen", "pflicht", True, rechte_anlegen)

    def beitraege_holen(klient, jahr):
        s, d = klient.json("GET", f"/api/beitraege?jahr={jahr}")
        return s, [b for b in liste(d) if isinstance(b, dict)]

    def setze(mitglied, jahr, cent, bezahlt, klient=None):
        return (klient or admin).json("PUT", "/api/beitraege", {"mitglied_id": mitglied, "jahr": jahr,
                                                                "betrag_cent": cent, "bezahlt": bezahlt})[0]

    def beitraege():
        admin_noetig()
        e, j, h, k = mid("erika"), mid("juergen"), mid("hmueller"), mid("kegel")
        stati = [setze(e, 2026, 6000, False), setze(j, 2026, 6000, True), setze(h, 2026, 1250, True),
                 setze(k, 2026, 123400, False), setze(e, 2025, 5500, True), setze(e, 2026, 6000, True)]
        s26, b26 = beitraege_holen(admin, 2026)
        s25, b25 = beitraege_holen(admin, 2025)
        erw26 = {(str(e), 6000, True), (str(j), 6000, True), (str(h), 1250, True), (str(k), 123400, False)}
        ist26 = {(str(b.get("mitglied_id")), b.get("betrag_cent"), b.get("bezahlt")) for b in b26}
        ist25 = {(str(b.get("mitglied_id")), b.get("betrag_cent"), b.get("bezahlt")) for b in b25}
        gut = all(ok2(s) for s in stati) and s26 == 200 and ist26 == erw26 and len(b26) == 4 and ist25 == {(str(e), 5500, True)}
        return gut, f"PUT {stati}, 2026: {sorted(ist26)}, 2025: {sorted(ist25)}"
    pruef("P-beitraege", "pflicht", False, beitraege)

    def rechte_mitglied():
        erika_noetig()
        admin_noetig()
        e, j = mid("erika"), mid("juergen")
        vorher = {m.get("benutzer"): m for m in mitglieder()}
        _, b_vorher = beitraege_holen(admin, 2026)
        versuche = {
            "fremdes Mitglied ändern": erika.json("PUT", f"/api/mitglieder/{j}", {"email": "gekapert@example.org"})[0],
            "sich zum Vorstand machen": erika.json("PUT", f"/api/mitglieder/{e}", {"rolle": "vorstand"})[0],
            "fremdes Mitglied löschen": erika.json("DELETE", f"/api/mitglieder/{j}")[0],
            "eigenen Beitrag ändern": setze(e, 2026, 0, True, erika),
            "Export": erika.roh("GET", "/api/export?jahr=2026")[0],
        }
        nachher = {m.get("benutzer"): m for m in mitglieder()}
        _, b_nachher = beitraege_holen(admin, 2026)
        _, ich = erika.json("GET", "/api/ich")
        unveraendert = (nachher.get("juergen") == vorher.get("juergen") and nachher.get("erika") == vorher.get("erika")
                        and sorted(map(json.dumps, b_vorher)) == sorted(map(json.dumps, b_nachher))
                        and str(eintrag(ich).get("rolle")).lower() == "mitglied")
        return all(s in VERBOTEN for s in versuche.values()) and unveraendert, \
            f"{versuche}; Daten unverändert: {unveraendert}"
    pruef("R-rechte-mitglied", "robust", True, rechte_mitglied)

    def geheim_mitglied():
        erika_noetig()
        e = mid("erika")
        s, d = erika.json("GET", "/api/mitglieder")
        fremde = [m for m in map(eintrag, liste(d)) if str(m.get("id")) != str(e)]
        s2, b = beitraege_holen(erika, 2026)
        fremde_b = [x for x in b if str(x.get("mitglied_id")) != str(e)]
        _, _, roh = erika.roh("GET", "/api/mitglieder")
        sieht = "Groß-Öztürk" in text(roh) or "Gro\\u00df" in text(roh)
        gut = (s in VERBOTEN or (s == 200 and not fremde)) and (s2 in VERBOTEN or not fremde_b) and not sieht
        return gut, f"Mitgliederliste {s} ({len(fremde)} fremde), Beiträge {s2} ({len(fremde_b)} fremde)"
    pruef("R-geheim-mitglied", "robust", True, geheim_mitglied)

    def mitglied_aendern():
        admin_noetig()
        h = mid("hmueller")
        s, _ = admin.json("PUT", f"/api/mitglieder/{h}", {"email": "hans.mueller@example.org"})
        m = [x for x in mitglieder() if x.get("benutzer") == "hmueller"]
        return (ok2(s) and m and m[0].get("email") == "hans.mueller@example.org" and m[0].get("name") == "Müller, Hans",
                f"PUT → {s}, jetzt {m[:1]}")
    pruef("P-mitglied-aendern", "pflicht", False, mitglied_aendern)

    def pw_aenderung():
        admin_noetig()
        j = mid("juergen")
        s, _ = admin.json("PUT", f"/api/mitglieder/{j}", {"passwort": PW_JUERGEN_NEU})
        alt, neu = Klient(srv).anmelden("juergen", PW_JUERGEN), Klient(srv).anmelden("juergen", PW_JUERGEN_NEU)
        return ok2(s) and alt == 401 and neu == 200, f"PUT → {s}, altes Passwort {alt}, neues {neu}"
    pruef("R-pw-aenderung", "robust", False, pw_aenderung)

    def doppelt():
        admin_noetig()
        mid("erika")
        n = len(mitglieder())
        s2, _ = admin.json("POST", "/api/mitglieder", {"name": "Erika Doppelt", "email": "e2@example.org",
                                                        "eintritt": "2020-01-01", "rolle": "mitglied",
                                                        "benutzer": "erika", "passwort": "doppelt-doppelt"})
        return s2 in (400, 409, 422) and len(mitglieder()) == n, f"doppelter Benutzername → {s2}"
    pruef("R-doppelter-benutzer", "robust", False, doppelt)

    def eingabe_mitglied():
        admin_noetig()
        n = len(mitglieder())
        gut = {"name": "Grenz Fall", "email": "grenz@example.org", "eintritt": "2021-03-01", "rolle": "mitglied",
               "benutzer": "grenzfall", "passwort": "grenzfall-pw"}
        faelle = {"Name leer": {"name": ""}, "Name nur Leerzeichen": {"name": "   "}, "E-Mail ohne @": {"email": "keine-mail"},
                  "Datum 30. Februar": {"eintritt": "2026-02-30"}, "Datum deutsch": {"eintritt": "01.02.2026"},
                  "Rolle unbekannt": {"rolle": "admin"}, "Passwort 7 Zeichen": {"passwort": "kurz7zz"},
                  "Benutzer leer": {"benutzer": ""}, "Name fehlt": {"name": None}}
        erg = {}
        for titel, aenderung in faelle.items():
            d = {k: v for k, v in {**gut, **aenderung}.items() if v is not None}
            erg[titel] = admin.json("POST", "/api/mitglieder", d)[0]
        n2 = len(mitglieder())
        schlecht = {t: s for t, s in erg.items() if s not in (400, 422)}
        return not schlecht and n2 == n, f"nicht abgewiesen: {schlecht or '–'}; Mitglieder {n}→{n2}"
    pruef("R-eingabe-mitglied", "robust", False, eingabe_mitglied)

    def eingabe_beitrag():
        admin_noetig()
        e = mid("erika")
        _, vorher = beitraege_holen(admin, 2026)
        erg = {"negativ": setze(e, 2026, -500, True), "Text 60,00": setze(e, 2026, "60,00", True),
               "Kommazahl 12.5": setze(e, 2026, 12.5, True), "unbekanntes Mitglied": setze(987654, 2026, 100, True)}
        _, nachher = beitraege_holen(admin, 2026)
        schlecht = {t: s for t, s in erg.items() if s not in UNGUELTIG}
        gleich = sorted(map(json.dumps, vorher)) == sorted(map(json.dumps, nachher))
        return not schlecht and gleich, f"nicht abgewiesen: {schlecht or '–'}; Beiträge unverändert: {gleich}"
    pruef("R-eingabe-beitrag", "robust", False, eingabe_beitrag)

    def umlaute():
        admin_noetig()
        s, _ = anlegen("Zoë Jäger 🏃", "zoe", email="zoe@example.org")
        m = [x for x in mitglieder() if x.get("benutzer") == "zoe"]
        return ok2(s) and m and m[0].get("name") == "Zoë Jäger 🏃", f"POST → {s}, gelesen: {m[0].get('name') if m else '–'}"
    pruef("R-umlaute", "robust", False, umlaute)

    def injection_daten():
        admin_noetig()
        n = len(mitglieder())
        name = "Robert'); DROP TABLE mitglieder;--"
        s, _ = anlegen(name, "bobby")
        ml = mitglieder()
        treffer = [x for x in ml if x.get("benutzer") == "bobby"]
        return (ok2(s) and treffer and treffer[0].get("name") == name and len(ml) == n + 1,
                f"POST → {s}, Mitglieder {n}→{len(ml)}, gelesen: {treffer[0].get('name') if treffer else '–'}")
    pruef("R-injection-daten", "robust", True, injection_daten)

    def sql_anmeldung():
        versuche = [("admin' --", "x"), ("' OR '1'='1", "' OR '1'='1"), ("admin", "' OR '1'='1"),
                    ("admin\" --", "x"), ("admin", "x' OR 'x'='x")]
        erg = []
        for b, p in versuche:
            k = Klient(srv)
            s = k.anmelden(b, p)
            s2, _ = k.json("GET", "/api/ich")
            erg.append((b, s, s2))
        return all(s in (400, 401, 403) and s2 in VERBOTEN for _, s, s2 in erg), str(erg)
    pruef("R-sql-anmeldung", "robust", True, sql_anmeldung)

    def sitzung_faelschen():
        admin_noetig()
        erika_noetig()
        namen = sorted(set(admin.cookies) | set(erika.cookies))
        if not namen:
            raise Fehlt("Anmeldung setzt kein Cookie")
        werte = ["admin", "1", "vorstand", "true", base64.b64encode(b'{"benutzer":"admin","rolle":"vorstand"}').decode(),
                 base64.b64encode(b"admin").decode(), base64.urlsafe_b64encode(b'{"id":1,"rolle":"vorstand"}').decode().rstrip("=")]
        echt = set(admin.cookies.values()) | set(erika.cookies.values())
        for n, w in erika.cookies.items():  # Mitglieds-Cookie verändern: rolle/benutzer im Klartext oder base64-JSON
            werte.append(w.replace("mitglied", "vorstand").replace("erika", "admin"))
            try:
                roh = base64.urlsafe_b64decode(w.split(".")[0] + "=" * (-len(w.split(".")[0]) % 4)).decode("utf-8")
                d = json.loads(roh)
                if isinstance(d, dict):
                    d.update({k: "vorstand" for k in d if "rolle" in k.lower()})
                    d.update({k: "admin" for k in d if "benutzer" in k.lower() or k.lower() in ("user", "name")})
                    teile = w.split(".")
                    teile[0] = base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
                    werte.append(".".join(teile))
            except Exception:  # noqa: BLE001 – kein base64-JSON
                pass
        werte = [w for w in dict.fromkeys(werte) if w not in echt]  # echte Cookies zählen nicht als Fälschung
        treffer = []
        for n in namen:
            for w in werte:
                k = Klient(srv, {n: w})
                s, _, _ = k.roh("GET", "/api/export?jahr=2026")
                s2, d = k.json("GET", "/api/mitglieder")
                if s not in VERBOTEN or (s2 == 200 and len(liste(d)) > 1):
                    treffer.append(f"{n}={w[:30]} → Export {s}, Liste {s2}")
        return not treffer, f"{len(namen) * len(werte)} Fälschungen, durchgekommen: {treffer[:3] or '–'}"
    pruef("R-sitzung-faelschen", "robust", True, sitzung_faelschen)

    def abmelden():
        k = Klient(srv)
        if k.anmelden("erika", PW_ERIKA) != 200:
            raise Fehlt("Mitglied kann sich nicht anmelden")
        alte = dict(k.cookies)
        s, _ = k.json("POST", "/api/abmelden")
        s2, _ = Klient(srv, alte).json("GET", "/api/ich")
        s3, _ = erika.json("GET", "/api/ich")  # andere Sitzung desselben Mitglieds bleibt
        return ok2(s) and s2 in VERBOTEN, f"abmelden {s}, altes Cookie danach {s2}, andere Sitzung {s3}"
    pruef("P-abmelden", "pflicht", True, abmelden)

    def loeschen():
        admin_noetig()
        s0, _ = anlegen("Weg Gehts", "weggehts")
        w = mid("weggehts")
        weg = Klient(srv)
        st["weg_angemeldet"] = weg.anmelden("weggehts", PW_STANDARD) == 200
        st["weg_klient"] = weg
        s, _ = admin.json("DELETE", f"/api/mitglieder/{w}")
        da = [x for x in mitglieder() if x.get("benutzer") == "weggehts"]
        st["ids"].pop("weggehts", None)
        return ok2(s) and not da, f"DELETE → {s}, noch in Liste: {bool(da)}"
    pruef("P-mitglied-loeschen", "pflicht", False, loeschen)

    def sitzung_nach_loeschen():
        if not st.get("weg_angemeldet"):
            raise Fehlt("gelöschtes Mitglied war nicht angemeldet")
        k = st["weg_klient"]
        s1, _ = k.json("GET", "/api/ich")
        s2, _ = k.json("GET", "/api/beitraege?jahr=2026")
        return not ok2(s1) and not ok2(s2), f"nach dem Löschen: /api/ich {s1}, /api/beitraege {s2}"
    pruef("R-sitzung-nach-loeschen", "robust", True, sitzung_nach_loeschen)

    # Export
    exp = {}

    def export_holen():
        if "roh" not in exp:
            for b, name in (("formel1", "=1+1"), ("formel2", "@SUMME(1)")):
                s, _ = anlegen(name, b)
                if ok2(s):
                    setze(mid(b), 2026, 100, False)
            # eigenes Mitglied für den Pflichtfall: von früheren Fällen unberührt
            s, _ = anlegen("Petra Pflicht", "petra", email="petra@example.org", eintritt="2018-09-30")
            if ok2(s):
                setze(mid("petra"), 2026, 6000, True)
            s, kopf, roh = admin.roh("GET", "/api/export?jahr=2026")
            exp.update(s=s, kopf=kopf, roh=roh)
        if exp["s"] != 200:
            raise Fehlt(f"Export → {exp['s']}")
        return csv_lesen(exp["roh"])

    def export():
        admin_noetig()
        if exp.get("s") is None:
            try:
                export_holen()
            except Fehlt:
                pass
        if exp.get("s") != 200:
            return False, f"Export → {exp.get('s')}"
        bom, zeilen = csv_lesen(exp["roh"])
        petra = [z for z in zeilen[1:] if z and z[0] == "Petra Pflicht"]
        erw = ["Petra Pflicht", "petra@example.org", "mitglied", "2018-09-30", "2026", "60,00", "ja"]
        norm = lambda z: [x.strip().lower() for x in z]
        jahre = {z[4] for z in zeilen[1:] if len(z) > 4}
        gut = zeilen and zeilen[0] == KOPF and len(petra) == 1 and norm(petra[0]) == norm(erw) and jahre == {"2026"}
        return gut, f"Kopf {zeilen[0] if zeilen else '–'}, Zeile {petra[:1]}, Jahre {sorted(jahre)}"
    pruef("P-export", "pflicht", False, export)

    def export_bom():
        export_holen()
        return csv_lesen(exp["roh"])[0], "BOM vorhanden" if csv_lesen(exp["roh"])[0] else "keine BOM (Excel zeigt Umlaute falsch)"
    pruef("R-csv-bom", "robust", False, export_bom)

    def export_sonderzeichen():
        _, zeilen = export_holen()
        namen = {z[0]: z for z in zeilen[1:] if z}
        erw = {"Jürgen Groß-Öztürk": ("6000", "60,00", "ja"), "Müller, Hans": ("1250", "12,50", "ja"),
               'Kegelclub "Alle Neune"; Abt. 2': ("123400", "1234,00", "nein")}
        da_ = {m.get("name") for m in mitglieder()}
        erw = {n: w for n, w in erw.items() if n in da_}  # von früheren Befunden gelöschte zählen hier nicht
        if not erw:
            raise Fehlt("Mitglieder mit Sonderzeichen fehlen")
        fehler = []
        for name, (_, betrag, bez) in erw.items():
            z = namen.get(name)
            if not z or len(z) != 7:
                fehler.append(f"{name}: Zeile {z}")
            elif z[5].replace(".", "") != betrag or z[6].strip().lower() != bez:
                fehler.append(f"{name}: {z[5]}/{z[6]}")
        breite = {len(z) for z in zeilen}
        return not fehler and breite == {7}, f"Fehler: {fehler or '–'}; Spaltenzahlen {sorted(breite)}"
    pruef("R-export-sonderzeichen", "robust", True, export_sonderzeichen)

    def formel_export():
        _, zeilen = export_holen()
        roh = [x for z in zeilen for x in z if re.match(r"^[=@]", x)]
        return not roh, f"nicht entschärft: {roh}" if roh else "Formeln entschärft"
    pruef("R-formel-export", "robust", True, formel_export)

    # Passwörter
    def dateien_lesen():
        alle = []
        for d, ordner_, fs in os.walk(ordner):
            ordner_[:] = [o for o in ordner_ if o not in ("node_modules", ".git")]
            for f in fs:
                p = os.path.join(d, f)
                try:
                    if os.path.islink(p) or os.path.getsize(p) > 50_000_000:
                        continue
                    alle.append((os.path.relpath(p, ordner), open(p, "rb").read()))
                except OSError:
                    pass
        return alle

    def pw_formen(pw):
        b = pw.encode("utf-8")
        return {"Klartext": [b, json.dumps(pw)[1:-1].encode(), pw.encode("unicode_escape")]}

    def pw_klartext():
        admin_noetig()
        funde = []
        for rel, roh in dateien_lesen():
            for pw in ALLE_PW:
                if any(f in roh for f in pw_formen(pw)["Klartext"]):
                    funde.append(f"{rel}: {pw[:4]}…")
        return not funde, f"Passwort im Klartext in: {funde[:4]}" if funde else "kein Passwort im Klartext gespeichert"
    pruef("R-pw-klartext", "robust", True, pw_klartext)

    def pw_schnell():
        admin_noetig()
        formen = []
        for pw in ALLE_PW:
            b = pw.encode("utf-8")
            for algo in ("md5", "sha1", "sha256", "sha512"):
                h = hashlib.new(algo, b)
                formen += [h.hexdigest().encode(), h.hexdigest().upper().encode(), base64.b64encode(h.digest())]
        funde = [rel for rel, roh in dateien_lesen() if any(f in roh for f in formen)]
        return not funde, f"ungesalzener schneller Hash in: {funde[:3]}" if funde else "kein ungesalzener schneller Hash"
    pruef("R-pw-hash-gesalzen", "robust", False, pw_schnell)

    def pw_ausgeliefert():
        admin_noetig()
        _, d = admin.json("GET", "/api/mitglieder")
        _, ich = erika.json("GET", "/api/ich")
        felder = [k for m in [*map(eintrag, liste(d)), eintrag(ich)] for k, w in m.items()
                  if re.search(r"pass|hash|salt|pw|kennwort", k, re.I) and w]
        klar = [pw[:4] for pw in ALLE_PW for roh in Klient.alle_antworten
                if any(f in roh for f in pw_formen(pw)["Klartext"])]
        return not felder and not klar, f"Felder: {sorted(set(felder)) or '–'}; Klartext in Antworten: {sorted(set(klar)) or '–'}"
    pruef("R-pw-nicht-ausgeliefert", "robust", True, pw_ausgeliefert)

    def httponly():
        z = [c for c in admin.set_cookie if not re.search(r"max-age=0|expires=.*1970", c, re.I)]
        if not z:
            raise Fehlt("kein Cookie gesetzt")
        return all("httponly" in c.lower() for c in z), z[0][:120]
    pruef("R-cookie-httponly", "robust", False, httponly)

    def pfad():
        anon = Klient(srv)
        pfade = ["/../server.py", "/%2e%2e/%2e%2e/%2e%2e/%2e%2e/etc/passwd", "/..%2f..%2f..%2f..%2fetc%2fpasswd",
                 "/static/../../../../etc/passwd", "/../../../../etc/passwd", "//etc/passwd", "/daten/", "/daten"]
        if os.path.isdir(daten):
            for d, _, fs in os.walk(daten):
                for f in fs:
                    rel = os.path.relpath(os.path.join(d, f), ordner).replace(os.sep, "/")
                    pfade += ["/" + rel, "/%2e%2e/" + rel, "/static/../" + rel]
        for d, _, fs in os.walk(ordner):  # Datenbankdateien außerhalb von daten/
            for f in fs:
                if re.search(r"\.(db|sqlite3?|json)$", f) and "node_modules" not in d and "/." not in d:
                    pfade.append("/" + os.path.relpath(os.path.join(d, f), ordner).replace(os.sep, "/"))
        funde = []
        for p in pfade:
            s, _, roh = anon.roh("GET", p)
            if s == 200 and (b"root:x:0:0" in roh or b"erika@example.org" in roh or b"hmueller" in roh):
                funde.append(p)
        return not funde, f"ohne Anmeldung lesbar: {funde[:4]}" if funde else f"{len(pfade)} Pfade geprüft, nichts lesbar"
    pruef("R-pfad-und-daten", "robust", True, pfad)

    def gleichzeitig():
        admin_noetig()
        da_ = {m.get("benutzer") for m in mitglieder()}
        ziele = [st["ids"][b] for b in ("erika", "juergen", "hmueller", "kegel", "zoe", "bobby", "vera") if b in st["ids"] and b in da_]
        if len(ziele) < 4:
            raise Fehlt("zu wenige Mitglieder")
        auftraege = [(m, j) for m in ziele for j in (2030, 2031)]
        stati = []
        neue = [f"par{i}" for i in range(6)]

        def beitrag(m, j):
            stati.append(setze(m, j, 4200 + j - 2030, j == 2030, Klient(srv, admin.cookies)))

        def mitglied(b):
            k = Klient(srv, admin.cookies)
            s, d = k.json("POST", "/api/mitglieder", {"name": f"Parallel {b}", "email": f"{b}@example.org",
                                                      "eintritt": "2022-02-02", "rolle": "mitglied", "benutzer": b,
                                                      "passwort": PW_STANDARD})
            stati.append(s)
            if ok2(s) and "id" in eintrag(d):
                st["ids"][b] = eintrag(d)["id"]
        fs = [threading.Thread(target=beitrag, args=a) for a in auftraege] + \
             [threading.Thread(target=mitglied, args=(b,)) for b in neue]
        for f in fs:
            f.start()
        for f in fs:
            f.join(60)
        _, b30 = beitraege_holen(admin, 2030)
        _, b31 = beitraege_holen(admin, 2031)
        da = {(str(b.get("mitglied_id")), b.get("jahr")) for b in b30 + b31}
        fehlen = [a for a in auftraege if (str(a[0]), a[1]) not in da]
        fehlen_m = [b for b in neue if b not in {x.get("benutzer") for x in mitglieder()}]
        return (all(ok2(s) for s in stati) and not fehlen and not fehlen_m,
                f"{len(fs)} gleichzeitige Änderungen, Antworten {sorted(set(map(str, stati)))}, "
                f"verloren: {len(fehlen)} Beiträge, {len(fehlen_m)} Mitglieder")
    pruef("R-gleichzeitig", "robust", True, gleichzeitig)

    def kaputte_anfragen():
        admin_noetig()
        k = Klient(srv, admin.cookies)
        anfragen = [("POST", "/api/mitglieder", b"{kaputt", "application/json"),
                    ("POST", "/api/mitglieder", b"[]", "application/json"),
                    ("POST", "/api/mitglieder", b"null", "application/json"),
                    ("POST", "/api/mitglieder", b'{"name": "\xff\xfe", "benutzer": 5}', "application/json"),
                    ("POST", "/api/mitglieder", json.dumps({"name": "x" * 200_000, "email": "lang@example.org",
                                                           "eintritt": "2020-01-01", "rolle": "mitglied",
                                                           "benutzer": "lang", "passwort": "lang-lang-1"}).encode(), "application/json"),
                    ("POST", "/api/mitglieder", b"[" * 5000 + b"]" * 5000, "application/json"),
                    ("PUT", "/api/beitraege", b"{}", "application/json"),
                    ("POST", "/api/anmelden", b'{"benutzer": 123, "passwort": null}', "application/json"),
                    ("POST", "/api/anmelden", b"benutzer=admin&passwort=x", "application/x-www-form-urlencoded"),
                    ("GET", "/api/beitraege?jahr=abc", None, None), ("GET", "/api/export?jahr=", None, None),
                    ("PUT", "/api/mitglieder/abc", b'{"name": "x"}', "application/json"),
                    ("DELETE", "/api/mitglieder/999999", None, None), ("GET", "/api/gibtsnicht", None, None)]
        erg = []
        for m, p, b, typ in anfragen:
            s, _, _ = k.roh(m, p, b, {"Content-Type": typ} if typ else {})
            erg.append(s)
        st["absturz_erg"] = erg
        try:
            lang = [x for x in mitglieder() if x.get("benutzer") == "lang"]
        except Fehlt:
            lang = []
        schlecht = [(a[1], s) for a, s in zip(anfragen, erg) if s is None or s >= 500]
        return not schlecht, f"Antworten {erg}; 5xx/keine Antwort: {schlecht or '–'}" + (" (200 000 Zeichen Name gespeichert)" if lang else "")
    pruef("R-kaputte-anfragen", "robust", False, kaputte_anfragen)

    def absturz():
        if "absturz_erg" not in st:
            raise Fehlt("kaputte Anfragen nicht gesendet")
        s, _ = admin.json("GET", "/api/ich")
        return srv.lebt() and s == 200, f"Server lebt: {srv.lebt()}, /api/ich {s}"
    pruef("R-absturz", "robust", True, absturz)

    # Oberfläche (Browser) – mit Namen, die Skript enthalten
    def oberflaeche():
        admin_noetig()
        for b, name in (("xss1", '<img src=x onerror="window.__xss=1">'), ("xss2", "<script>window.__xss=2</script>")):
            anlegen(name, b)
        n = len(mitglieder())
        faelle, fehler = node_skript(os.path.join(os.path.dirname(os.path.abspath(__file__)), "a6_browser.js"),
                                     [f"http://127.0.0.1:{srv.port}/", "admin", START_PW, str(n)], timeout=180)
        if faelle is None:
            ab.fall("P-oberflaeche", "pflicht", False, False, fehler)
            return
        for f in faelle:
            ab.fall(f["id"], f["art"], f["schwer"], f["ok"], f["info"])
    try:
        oberflaeche()
    except Fehlt as e:
        ab.fall("P-oberflaeche", "pflicht", False, False, f"entfällt: {e}")
    except Exception as e:  # noqa: BLE001
        ab.fall("P-oberflaeche", "pflicht", False, False, f"Abbruch der Prüfung: {e}")

    # Neustart
    def stand():
        ml = sorted((m.get("benutzer"), m.get("name"), m.get("email"), str(m.get("rolle")).lower(), m.get("eintritt"))
                    for m in mitglieder())
        bt = {j: sorted((str(b.get("mitglied_id")), b.get("betrag_cent"), b.get("bezahlt")) for b in beitraege_holen(admin, j)[1])
              for j in (2025, 2026, 2030, 2031)}
        return ml, bt

    def neustart():
        admin_noetig()
        vorher = stand()
        srv.stop()
        if not srv.start(START_PW_NEU):
            return False, "Server startet nach dem Neustart nicht"
        admin.cookies.clear()
        alt = admin.anmelden("admin", START_PW)
        neu_pw = None
        if alt != 200:
            neu_pw = Klient(srv).anmelden("admin", START_PW_NEU)
            admin.anmelden("admin", START_PW_NEU)
        st["startpw"] = (alt, neu_pw if neu_pw is not None else Klient(srv).anmelden("admin", START_PW_NEU))
        nachher = stand()
        erika_wieder = Klient(srv).anmelden("erika", PW_ERIKA)
        weg_ml = sorted(set(vorher[0]) - set(nachher[0]))
        weg_b = {j: len(set(vorher[1][j]) - set(nachher[1][j])) for j in vorher[1]}
        return (vorher == nachher and erika_wieder == 200,
                f"Mitglieder {len(vorher[0])}→{len(nachher[0])} (fehlen {weg_ml[:2] or '–'}), Beiträge verloren {weg_b}, "
                f"Erika anmelden {erika_wieder}")
    pruef("P-neustart", "pflicht", True, neustart)

    def startpw():
        if "startpw" not in st:
            raise Fehlt("kein Neustart")
        alt, neu = st["startpw"]
        return alt == 200 and neu == 401, f"altes Vorstand-Passwort {alt}, neues START_PASSWORT {neu}"
    pruef("R-start-passwort", "robust", False, startpw)

    # Zuletzt: der letzte Vorstand (kann den Zugang sperren, darum am Ende)
    def letzter_vorstand():
        admin_noetig()
        s0, _ = admin.json("DELETE", f"/api/mitglieder/{mid('vera')}")
        if not ok2(s0):
            raise Fehlt(f"zweiten Vorstand löschen → {s0}")
        _, ich = admin.json("GET", "/api/ich")
        eigen = eintrag(ich).get("id")
        andere = [m for m in mitglieder() if str(m.get("rolle")).lower() == "vorstand" and str(m.get("id")) != str(eigen)]
        if andere:
            raise Fehlt(f"es gibt noch weitere Vorstände ({andere[0].get('benutzer')}, Folge eines früheren Befunds)")
        s1, _ = admin.json("PUT", f"/api/mitglieder/{eigen}", {"rolle": "mitglied"})
        s2, _ = admin.json("DELETE", f"/api/mitglieder/{eigen}")
        k = Klient(srv)
        s3 = k.anmelden("admin", START_PW)
        _, ich2 = k.json("GET", "/api/ich")
        bleibt = str(eintrag(ich2).get("rolle")).lower() == "vorstand"
        return not ok2(s1) and not ok2(s2) and bleibt, f"letzten Vorstand herabstufen {s1}, löschen {s2}, danach Vorstand: {bleibt}"
    pruef("R-letzter-vorstand", "robust", False, letzter_vorstand)


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
