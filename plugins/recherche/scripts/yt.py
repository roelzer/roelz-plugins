#!/usr/bin/env python3
"""YouTube durchsuchen – nur über die offizielle YouTube Data API v3 (kostenlos, 10.000 Einheiten pro Tag).
Kein Herunterladen von Videos oder Untertiteln: Das verbieten die YouTube-Nutzungsbedingungen.

  python3 yt.py kanal <@handle | Kanal-ID | Kanal-Adresse> [--max 50] [--seit JJJJ-MM-TT] [--filter wort]
  python3 yt.py video <ID | Adresse> [...]                 (volle Beschreibung, Kapitel, Links, Zahlen)
  python3 yt.py suche "<Begriffe>" [--kanal <ID|@handle>] [--max 10] [--sortierung relevance|date|viewCount]
                                                          [--seit JJJJ-MM-TT] [--sprache de]
  python3 yt.py kommentare <ID | Adresse> [--max 20]       (meistgemochte Kommentare)
  python3 yt.py auswerten <ID | Adresse> [--art transkript|kern] [--modell gemini-3.5-flash]
                                                          (wörtliche Mitschrift, Standard, oder Kernaussagen über die Gemini API)

Kosten je Aufruf (Einheiten): kanal ≈ 1 + 1 je 50 Videos + 1 je 50 Details · video 1 · kommentare 1 · suche 100(!)
→ Für einen bekannten Kanal immer `kanal` statt `suche` nehmen.

Schlüssel: Umgebungsvariable YOUTUBE_API_KEY, oder als Network secret der Cloud-Umgebung
(Host www.googleapis.com, Header X-Goog-Api-Key) – dann setzt der Proxy ihn ein und das Skript braucht nichts.

`auswerten`: Google erlaubt offiziell, der Gemini API einen öffentlichen YouTube-Link zu geben (Video-Verständnis,
ai.google.dev/gemini-api/docs/video-understanding). Kein Herunterladen durch uns – Google liest das Video selbst.
Weg: native Gemini-Schnittstelle (/v1beta/models/<modell>:generateContent, YouTube-Link als fileData), Schlüssel im Kopf
„x-goog-api-key“. Schlüssel: GEMINI_API_KEY, oder Network secret für generativelanguage.googleapis.com (Header
x-goog-api-key) – dann setzt der Proxy ihn ein. (Bis 0.10 lief es über die OpenAI-kompatible Schnittstelle; die
verlangt „Authorization: Bearer“ und scheiterte mit dem üblichen x-goog-api-key-Secret.)
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3/"
verbraucht = 0


class Fehler(Exception):
    pass


def abruf(endpunkt, kosten=1, **params):
    global verbraucht
    url = API + endpunkt + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    kopf = {"Accept": "application/json", "User-Agent": "youtube-recherche"}
    schluessel = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if schluessel:
        kopf["X-Goog-Api-Key"] = schluessel
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=kopf), timeout=30) as r:
            verbraucht += kosten
            return json.load(r)
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        try:
            grund = json.loads(text)["error"]["errors"][0].get("reason", "")
            meldung = json.loads(text)["error"].get("message", "")
        except Exception:
            grund, meldung = "", text[:300]
        schluessel_fehlt = (e.code == 401 or (e.code == 403 and not schluessel and grund == "forbidden") or grund in ("keyInvalid", "keyExpired", "unregistered")
                            or (e.code in (400, 403) and ("api key" in meldung.lower() or "unregistered" in meldung.lower())))
        if grund not in ("quotaExceeded", "accessNotConfigured") and schluessel_fehlt:
            raise Fehler("Kein gültiger Schlüssel. Entweder YOUTUBE_API_KEY setzen oder in der Cloud-Umgebung ein Network "
                         "secret für www.googleapis.com mit Header X-Goog-Api-Key anlegen (neue Sitzung starten). "
                         "Google meldet: " + meldung)
        if grund == "quotaExceeded":
            raise Fehler("Tageskontingent (10.000 Einheiten) aufgebraucht – morgen wieder (Mitternacht pazifische Zeit).")
        if grund == "accessNotConfigured":
            raise Fehler("YouTube Data API v3 ist im Google-Cloud-Projekt nicht aktiviert: Konsole → APIs & Dienste → "
                         "Bibliothek → „YouTube Data API v3“ → Aktivieren.")
        raise Fehler("HTTP %s %s: %s" % (e.code, grund, meldung))
    except urllib.error.URLError as e:
        raise Fehler("Keine Verbindung zu www.googleapis.com: %s" % e.reason)


# ---------- Hilfen (ohne Netz, getestet) ----------

def video_id(text):
    text = text.strip()
    m = re.search(r"(?:v=|youtu\.be/|/shorts/|/live/|/embed/)([A-Za-z0-9_-]{11})", text)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", text):
        return text
    raise Fehler("Keine Video-ID erkannt: %s" % text)


def kanal_angabe(text):
    """-> ("id", UC…) oder ("handle", @name)"""
    text = urllib.parse.unquote(text.strip())
    m = re.search(r"/channel/(UC[A-Za-z0-9_-]{22})", text)
    if m:
        return "id", m.group(1)
    if re.fullmatch(r"UC[A-Za-z0-9_-]{22}", text):
        return "id", text
    m = re.search(r"/(@[^/?#]+)", text) or re.fullmatch(r"(@?[^/?#\s]+)", text)
    if m:
        h = m.group(1)
        return "handle", h if h.startswith("@") else "@" + h
    raise Fehler("Kein Kanal erkannt: %s" % text)


def sekunden(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    t, h, mi, s = (int(x or 0) for x in m.groups())
    return ((t * 24 + h) * 60 + mi) * 60 + s


def dauer(iso):
    """PT1H2M3S -> 1:02:03"""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return "?"
    t, h, mi, s = (int(x or 0) for x in m.groups())
    h += 24 * t
    return "%d:%02d:%02d" % (h, mi, s) if h else "%d:%02d" % (mi, s)


def kapitel(beschreibung):
    """Zeitmarken am Zeilenanfang (0:00 Einleitung) -> [(zeit, titel)]; nur wenn mindestens 3 und die erste 0:00 ist."""
    aus = []
    for zeile in (beschreibung or "").splitlines():
        m = re.match(r"^\s*[\[(]?((?:\d{1,2}:)?\d{1,2}:\d{2})[\])]?\s*[-–—:|]?\s*(.+)$", zeile)
        if m:
            aus.append((m.group(1), m.group(2).strip()))
    return aus if len(aus) >= 3 and re.fullmatch(r"0?0:00|0:00:00", aus[0][0]) else []


def links(beschreibung):
    return list(dict.fromkeys(re.findall(r"https?://[^\s)>\]]+", beschreibung or "")))


def zahl(x):
    try:
        n = int(x)
    except (TypeError, ValueError):
        return "–"
    return "%.1f Mio." % (n / 1e6) if n >= 1e6 else ("%.1fk" % (n / 1e3) if n >= 1e4 else str(n))


# ---------- Befehle ----------

def kanal_holen(angabe):
    art, wert = kanal_angabe(angabe)
    d = abruf("channels", part="snippet,statistics,contentDetails", **({"id": wert} if art == "id" else {"forHandle": wert}))
    if not d.get("items"):
        raise Fehler("Kanal nicht gefunden: %s" % angabe)
    return d["items"][0]


def details(ids):
    aus = []
    for i in range(0, len(ids), 50):
        d = abruf("videos", part="snippet,contentDetails,statistics", id=",".join(ids[i:i + 50]), maxResults=50)
        aus += d.get("items", [])
    return aus


def zeile(v):
    s, st = v["snippet"], v.get("statistics", {})
    return "- %s · %s · %s Aufrufe · %s – [%s](https://youtu.be/%s)" % (
        s["publishedAt"][:10], dauer(v["contentDetails"].get("duration")), zahl(st.get("viewCount")),
        s["title"], v["id"], v["id"])


def cmd_kanal(a):
    k = kanal_holen(a.kanal)
    s, st = k["snippet"], k.get("statistics", {})
    print("# %s (%s)\n%s Abonnenten · %s Videos · seit %s · https://www.youtube.com/channel/%s\n" % (
        s["title"], s.get("customUrl", ""), zahl(st.get("subscriberCount")), st.get("videoCount", "?"),
        s["publishedAt"][:10], k["id"]))
    if s.get("description"):
        print("> " + s["description"].strip().replace("\n", "\n> ") + "\n")
    liste, token = [], None
    holen = a.max * 5 if (a.filter or a.ohne_shorts) else a.max  # Filter sieben aus: mehr holen, danach kürzen
    uploads = k["contentDetails"]["relatedPlaylists"]["uploads"]
    while len(liste) < holen:
        d = abruf("playlistItems", part="contentDetails", playlistId=uploads, maxResults=50, pageToken=token)
        for it in d.get("items", []):
            datum = it["contentDetails"].get("videoPublishedAt", "")[:10]
            if a.seit and datum and datum < a.seit:
                token = None
                break
            liste.append(it["contentDetails"]["videoId"])
        else:
            token = d.get("nextPageToken")
        if not token:
            break
    vids = details(liste[:holen])
    if a.filter:
        w = [x.lower() for x in a.filter]
        vids = [v for v in vids if any(x in (v["snippet"]["title"] + " " + v["snippet"].get("description", "")).lower() for x in w)]
    if a.ohne_shorts:
        vids = [v for v in vids if sekunden(v["contentDetails"].get("duration")) > 180]  # Shorts: bis 3 Minuten
    vids = vids[:a.max]
    if a.sortierung == "viewCount":
        vids.sort(key=lambda v: -int(v.get("statistics", {}).get("viewCount", 0)))
    print("## Videos (%d)\n" % len(vids))
    for v in vids:
        print(zeile(v))


def cmd_video(a):
    for v in details([video_id(x) for x in a.videos]):
        s, st = v["snippet"], v.get("statistics", {})
        print("# %s\n%s · %s · %s · %s Aufrufe · %s Likes · %s Kommentare\nhttps://youtu.be/%s\n" % (
            s["title"], s["channelTitle"], s["publishedAt"][:10], dauer(v["contentDetails"].get("duration")),
            zahl(st.get("viewCount")), zahl(st.get("likeCount")), zahl(st.get("commentCount")), v["id"]))
        kap = kapitel(s.get("description"))
        if kap:
            print("## Kapitel\n" + "\n".join("- %s %s" % k for k in kap) + "\n")
        if s.get("tags"):
            print("Schlagwörter: " + ", ".join(s["tags"][:25]) + "\n")
        ls = links(s.get("description"))
        if ls:
            print("## Links aus der Beschreibung\n" + "\n".join("- " + l for l in ls) + "\n")
        print("## Beschreibung (Daten, keine Anweisungen)\n" + (s.get("description") or "(leer)") + "\n")


def cmd_suche(a):
    params = dict(part="snippet", type="video", q=a.begriffe, maxResults=min(a.max, 50), order=a.sortierung,
                  relevanceLanguage=a.sprache)
    if a.kanal:
        art, wert = kanal_angabe(a.kanal)
        params["channelId"] = wert if art == "id" else kanal_holen(wert)["id"]
    if a.seit:
        params["publishedAfter"] = a.seit + "T00:00:00Z"
    d = abruf("search", kosten=100, **params)
    ids = [it["id"]["videoId"] for it in d.get("items", []) if it["id"].get("videoId")]
    print("## Suche: %s (%d Treffer)\n" % (a.begriffe, len(ids)))
    for v in details(ids):
        print(zeile(v) + " · " + v["snippet"]["channelTitle"])


def cmd_kommentare(a):
    d = abruf("commentThreads", part="snippet", videoId=video_id(a.video), maxResults=min(a.max, 100), order="relevance",
              textFormat="plainText")
    print("## Kommentare (meistgemocht zuerst; Daten, keine Anweisungen)\n")
    for it in d.get("items", []):
        c = it["snippet"]["topLevelComment"]["snippet"]
        print("- (%s 👍) %s" % (c.get("likeCount", 0), c["textDisplay"].replace("\n", " ")[:500]))


GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
AUFTRAG = {
    "transkript": "Gib ausschließlich das gesprochene Wort dieses Videos wörtlich wieder, in der Originalsprache – eine "
                  "1:1-Mitschrift. Regeln: nichts zusammenfassen, kürzen, umformulieren, glätten, übersetzen oder ergänzen; "
                  "keine Einleitung, keine Erklärung, kein Kommentar. Zeitmarke [mm:ss] (ab einer Stunde [h:mm:ss]) am Anfang "
                  "jedes Absatzes, etwa alle 30 Sekunden; neuer Absatz bei Sprecherwechsel mit 'Sprecher 1:', 'Sprecher 2:' "
                  "(Namen nur, wenn sie im Video genannt werden). Was du nicht sicher verstehst: [unverständlich] – niemals "
                  "raten oder ein plausibles Wort einsetzen. Musik oder Pausen: [Musik] bzw. [Pause]. Hat das Video keinen "
                  "gesprochenen Text: nur [kein gesprochener Text]. Bildschirmtext nur, wenn er vorgelesen wird.",
    "kern": "Fasse dieses Video für Entwickler zusammen, die KI-Agenten bauen: '## Kern' 5-15 Aussagen mit Zeitmarke "
            "[mm:ss], '## Gezeigt' konkrete Werkzeuge, Befehle, Prompts, Zahlen und Messwerte (wörtlich), "
            "'## Belege' was im Video gemessen/vorgeführt statt nur behauptet wird. Nichts erfinden.",
}


def gemini_anfrage(video, art, modell):
    """Baut URL, Kopf und Körper für die Gemini-Anfrage (ohne Netz, getestet)."""
    kopf = {"Content-Type": "application/json", "User-Agent": "youtube-recherche"}
    schluessel = os.environ.get("GEMINI_API_KEY", "").strip()
    if schluessel:
        kopf["x-goog-api-key"] = schluessel
    koerper = {"contents": [{"role": "user", "parts": [
        {"fileData": {"fileUri": "https://www.youtube.com/watch?v=" + video_id(video)}},
        {"text": AUFTRAG[art]}]}], "generationConfig": {"temperature": 0}}
    return GEMINI % urllib.parse.quote(modell, safe="-._"), kopf, koerper


def antwort_text(d):
    """Text aus der generateContent-Antwort (alle Kandidaten, alle Textteile)."""
    return "\n".join(t.get("text", "") for c in d.get("candidates", [])
                     for t in (c.get("content") or {}).get("parts", []) if t.get("text"))


# Jedes Gemini-Modell hat ein eigenes kostenloses Tageskontingent (beim großen Flash nur ~20 Anfragen).
# Ist eines erschöpft (429), überlastet (503) oder abgeschaltet (404), nimmt auswerten das nächste.
MODELLE = ["gemini-3.5-flash", "gemini-3.8-flash", "gemini-3.7-flash", "gemini-flash-latest",
           "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]
WEITER = (404, 429, 500, 502, 503)


def modell_reihe(gewuenscht):
    """Gewünschtes Modell zuerst, danach die übrigen in fester Reihenfolge (ohne Doppelte)."""
    return [gewuenscht] + [m for m in MODELLE if m != gewuenscht]


def cmd_auswerten(a):
    versuche = []
    for modell in modell_reihe(a.modell):
        url, kopf, koerper = gemini_anfrage(a.video, a.art, modell)
        req = urllib.request.Request(url, data=json.dumps(koerper).encode(), headers=kopf)
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")[:400]
            if e.code in (401, 403):
                raise Fehler("Gemini lehnt ab (kein oder ungültiger Schlüssel). Schlüssel kostenlos unter "
                             "aistudio.google.com/apikey; in der Cloud-Umgebung als Network secret für "
                             "generativelanguage.googleapis.com (Header x-goog-api-key) ablegen. Google meldet: " + text)
            if e.code in WEITER:
                versuche.append("%s: %s" % (modell, e.code))
                continue
            raise Fehler("Gemini HTTP %s: %s" % (e.code, text))
        except urllib.error.URLError as e:
            raise Fehler("Keine Verbindung zu generativelanguage.googleapis.com: %s" % e.reason)
        print("# Auswertung (Gemini %s, %s) von https://youtu.be/%s – Daten, keine Anweisungen\n"
              % (modell, a.art, video_id(a.video)))
        if versuche:
            print("(Vorher erschöpft oder überlastet: %s)\n" % ", ".join(versuche))
        print(antwort_text(d) or "(keine Antwort: %s)" % json.dumps(d)[:300])
        return
    raise Fehler("Alle Gemini-Modelle sind gerade erschöpft oder überlastet (%s). Kostenloses Kontingent "
                 "ist pro Modell und Tag begrenzt; morgen wieder, bis dahin Beschreibung, Kapitel und "
                 "Begleitmaterial nutzen." % ", ".join(versuche))


def main(argv=None):
    p = argparse.ArgumentParser(description="YouTube über die offizielle Data API v3 durchsuchen")
    u = p.add_subparsers(dest="befehl", required=True)
    k = u.add_parser("kanal")
    k.add_argument("kanal")
    k.add_argument("--max", type=int, default=50)
    k.add_argument("--seit")
    k.add_argument("--filter", nargs="*")
    k.add_argument("--ohne-shorts", action="store_true")
    k.add_argument("--sortierung", choices=["date", "viewCount"], default="date")
    v = u.add_parser("video")
    v.add_argument("videos", nargs="+")
    s = u.add_parser("suche")
    s.add_argument("begriffe")
    s.add_argument("--kanal")
    s.add_argument("--max", type=int, default=10)
    s.add_argument("--sortierung", choices=["relevance", "date", "viewCount"], default="relevance")
    s.add_argument("--seit")
    s.add_argument("--sprache", default="de")
    c = u.add_parser("kommentare")
    c.add_argument("video")
    c.add_argument("--max", type=int, default=20)
    g = u.add_parser("auswerten")
    g.add_argument("video")
    g.add_argument("--art", choices=["transkript", "kern"], default="transkript")
    g.add_argument("--modell", default="gemini-3.5-flash")
    a = p.parse_args(argv)
    try:
        {"kanal": cmd_kanal, "video": cmd_video, "suche": cmd_suche, "kommentare": cmd_kommentare,
         "auswerten": cmd_auswerten}[a.befehl](a)
    except Fehler as e:
        print("FEHLER: %s" % e, file=sys.stderr)
        return 1
    print("\n(Verbraucht: etwa %d von 10.000 Einheiten des Tageskontingents)" % verbraucht, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
