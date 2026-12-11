"""Realistische Menschen für Blender-Szenen: MakeHuman-Systemdaten (CC0) über die Blender-Erweiterung MPFB.

Nur innerhalb von Blender (bpy) benutzen, im Szenen-Skript unter video/<name>/arbeit/:

    import sys; sys.path.insert(0, "<Plugin>/fach/video/scripts"); import mensch
    rig, koerper = mensch.mensch(x=1.0, y=0.2, rz=-25, kleidung=("male_casualsuit01", "shoes02"))

Beim ersten Aufruf werden MPFB 2.0.18 (von extensions.blender.org) und das CC0-Paket der MakeHuman-Systemdaten
geladen, gegen feste SHA-256-Summen geprüft und eingerichtet. Kostenlos, nichts wird hochgeladen (Simon, 11.12.2026:
kostenlose Werkzeuge ohne Einzelabfrage). Gut für Halbtotale und mittlere Entfernung; Gesichter in Nahaufnahme wirken
noch nach Computerspiel – vermeiden.

Kleidung ohne Aufdruck: male_casualsuit01 (Hemd, Jeans), male_casualsuit03/05, male_worksuit01 (Latzhose, Monteur),
male_elegantsuit01 (Anzug); Frauen: female_casualsuit01/02, female_elegantsuit01. Haut: <alter>_<herkunft>_<geschlecht>,
z. B. young_caucasian_male, middleage_caucasian_female. Haar: short01–04, bob01/02, long01, ponytail01, braid01.
"""
import hashlib
import math
import os
import urllib.request
import zipfile

MPFB_URL = ("https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/"
            "add-on-mpfb-v2.0.18.zip")
MPFB_SHA = "c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad"
DATEN_URL = "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip"
DATEN_SHA = "b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107"
CACHE = os.environ.get("MENSCH_CACHE", os.path.expanduser("~/.cache/dev-team/mensch"))
MODUL = "bl_ext.user_default.mpfb"


def _lade(url, ziel, sha):
    if not (os.path.exists(ziel) and _sha(ziel) == sha):
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "dev-team-video/1.0"})
        with urllib.request.urlopen(req, timeout=900) as r, open(ziel + ".teil", "wb") as d:
            while True:
                block = r.read(1 << 20)
                if not block:
                    break
                d.write(block)
        os.replace(ziel + ".teil", ziel)
    if _sha(ziel) != sha:
        raise SystemExit("Prüfsumme falsch: %s" % url)
    return ziel


def _sha(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _entpacke_sicher(zip_pfad, ziel):
    basis = os.path.realpath(ziel)
    with zipfile.ZipFile(zip_pfad) as z:
        for n in z.namelist():
            p = os.path.realpath(os.path.join(basis, n))
            if not p.startswith(basis + os.sep) and p != basis:
                raise SystemExit("Unsicherer Pfad im Paket: %r" % n)
        z.extractall(basis)


def einrichten():
    """MPFB installieren und aktivieren, CC0-Daten in MPFBs Datenordner legen. Gibt (HumanService, Datenordner) zurück."""
    import addon_utils
    import bpy
    try:
        addon_utils.enable(MODUL, default_set=True)
        __import__(MODUL)
    except Exception:
        zipdatei = _lade(MPFB_URL, os.path.join(CACHE, "mpfb-2.0.18.zip"), MPFB_SHA)
        bpy.ops.extensions.package_install_files(filepath=zipdatei, repo="user_default", enable_on_install=True)
        addon_utils.enable(MODUL, default_set=True)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.locationservice import LocationService
    daten = LocationService.get_user_data()
    if not os.path.isdir(os.path.join(daten, "skins", "young_caucasian_male")):
        paket = _lade(DATEN_URL, os.path.join(CACHE, "makehuman_system_assets_cc0.zip"), DATEN_SHA)
        _entpacke_sicher(paket, daten)
    return HumanService, daten


def ellbogen_fehler(schulter, ellbogen, abstand=0.035):
    """Wie weit der Ellbogen von der gewünschten Lage weg ist; None, wenn die Lage verboten ist.

    Gewünscht: unter der Schulter, `abstand` Meter außen neben ihr, nicht vor oder hinter dem Körper. Verboten: auf oder
    über Schulterhöhe und jede Lage zur Körpermitte hin (dort steckt der Arm im Rumpf). Koordinaten (x, y, z) im Rig-Raum,
    x zeigt von der Körpermitte zur Seite.
    """
    aussen = 1 if schulter[0] > 0 else -1
    if ellbogen[2] >= schulter[2] or aussen * (ellbogen[0] - schulter[0]) < 0.0:
        return None
    return abs(ellbogen[0] - (schulter[0] + aussen * abstand)) + abs(ellbogen[1] - schulter[1])


def arme_runter(rig):
    """Arme aus der A-Haltung des MPFB-Rigs locker an den Körper legen.

    Der Ellbogen soll knapp außen neben der Schulter hängen: je Seite werden Achse, Richtung und Winkel gesucht, bei
    denen der Ellbogen dort liegt. (Lektion 11.12.2026: ein fester Winkel von 75° drehte die Oberarme in den Körper –
    die Figuren hatten scheinbar keine Arme.)
    """
    import bpy
    pb = rig.pose.bones
    for seite in ("L", "R"):
        ober, unter = pb.get("upperarm01.%s" % seite), pb.get("lowerarm01.%s" % seite)
        if not ober or not unter:
            raise SystemExit("Rig ohne Armknochen upperarm01/lowerarm01.%s – Arme lassen sich nicht senken" % seite)
        ober.rotation_mode = "XYZ"
        ober.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        schulter = ober.head.copy()                          # im Rig-Raum
        beste = None
        for achse in (0, 1, 2):
            for vz in (1, -1):
                for w in range(0, 65, 5):
                    r = [0.0, 0.0, 0.0]
                    r[achse] = math.radians(vz * w)
                    ober.rotation_euler = r
                    bpy.context.view_layer.update()
                    fehler = ellbogen_fehler(schulter, unter.head)
                    if fehler is None:
                        continue                              # nie über die Schulter, nie in den Rumpf
                    if beste is None or fehler < beste[0]:
                        beste = (fehler, list(r))
        if beste is None:
            raise SystemExit("Armhaltung %s: keine Lage gefunden, Ellbogen bliebe im Rumpf oder über der Schulter" % seite)
        ober.rotation_euler = beste[1]
    bpy.context.view_layer.update()


def mensch(x=0.0, y=0.0, rz=0.0, z=0.0, mann=True, alter=0.5, kleidung=("male_casualsuit01", "shoes02"),
           haar="short02", haut="middleage_caucasian_male", groesse=0.55):
    """Legt eine bekleidete Person mit Standard-Rig an, Arme gesenkt. Gibt (rig, koerper) zurück."""
    import bpy
    hs, daten = einrichten()
    macro = {"gender": 1.0 if mann else 0.0, "age": alter, "muscle": 0.5, "weight": 0.55, "proportions": 0.6,
             "height": groesse, "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
    koerper = hs.create_human(macro_detail_dict=macro)
    hs.set_character_skin(os.path.join(daten, "skins", haut, haut + ".mhmat"), koerper)
    rig = hs.add_builtin_rig(koerper, "default")             # vor Augen und Haar, sonst bewegen sie sich nicht mit
    for teil, rel in (("Eyes", "eyes/high-poly/high-poly.mhclo"), ("Eyebrows", "eyebrows/eyebrow001/eyebrow001.mhclo"),
                      ("Eyelashes", "eyelashes/eyelashes01/eyelashes01.mhclo"), ("Hair", "hair/%s/%s.mhclo" % (haar, haar))):
        hs.add_mhclo_asset(os.path.join(daten, rel), koerper, asset_type=teil, subdiv_levels=1)
    for k in kleidung:
        hs.add_mhclo_asset(os.path.join(daten, "clothes", k, k + ".mhclo"), koerper, asset_type="Clothes", subdiv_levels=1)
    bpy.context.view_layer.objects.active = rig
    arme_runter(rig)
    rig.location = (x, y, z)
    rig.rotation_euler[2] = math.radians(rz)
    return rig, koerper
