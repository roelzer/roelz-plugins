#!/usr/bin/env python3
"""UserPromptSubmit: nennt bei jeder Nachricht die Uhrzeit bei Simon (Europe/Berlin).

Herkunft: Einsatz vom 10.12.2026 – in der Cloud läuft die Uhr in UTC; Claude schätzte „fertig gegen 14 Uhr“, als es
bei Simon schon 13:23 war. Eine Textregel allein reicht nicht, weil das Modell die Uhrzeit sonst gar nicht kennt.
Rechnet die mitteleuropäische Sommerzeit selbst (letzter Sonntag im März bis letzter Sonntag im Oktober, je 01:00 UTC),
damit es auch ohne Zeitzonen-Datenbank (Windows ohne tzdata) stimmt. Darf nie blockieren: Fehler → keine Ausgabe.
"""
import datetime as dt
import sys

TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def letzter_sonntag(jahr, monat):
    tag = dt.datetime(jahr, monat, 31, 1, 0, tzinfo=dt.timezone.utc)  # März und Oktober haben 31 Tage
    return tag - dt.timedelta(days=(tag.weekday() + 1) % 7)


def berlin(jetzt_utc):
    """Liefert (Ortszeit ohne Zone, 'MEZ' oder 'MESZ') für einen UTC-Zeitpunkt."""
    sommer = letzter_sonntag(jetzt_utc.year, 3) <= jetzt_utc < letzter_sonntag(jetzt_utc.year, 10)
    ort = jetzt_utc + dt.timedelta(hours=2 if sommer else 1)
    return ort.replace(tzinfo=None), "MESZ" if sommer else "MEZ"


def hinweis(jetzt_utc=None):
    jetzt_utc = jetzt_utc or dt.datetime.now(dt.timezone.utc)
    ort, zone = berlin(jetzt_utc)
    return (f"Uhrzeit bei Simon: {TAGE[ort.weekday()]} {ort:%d.%m.%Y}, {ort:%H:%M} Uhr ({zone}, Europe/Berlin). "
            "Uhrzeiten und Schätzungen an Simon immer in dieser Zeit, nie in UTC oder Serverzeit.")


if __name__ == "__main__":
    try:
        sys.stdin.read()
        print(hinweis())
    except Exception:
        pass
