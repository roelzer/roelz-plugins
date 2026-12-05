"""Erzeugt die Testdateien der scharfen Abnahme P1 in den angegebenen Ordner (Standard: ./scharf_p1)."""
import datetime as dt, os, sys
out = sys.argv[1] if len(sys.argv) > 1 else "scharf_p1"
os.makedirs(out, exist_ok=True)
K = "Mitarbeiter;Datum;Beginn;Ende;Pause_min\n"
def w(name, text, enc="utf-8"):
    with open(os.path.join(out, name), "wb") as f:
        f.write(text.encode(enc) if isinstance(text, str) else text)
w("s1_cp1252.csv", K + "Jürgen;02.11.2026;08:00;16:00;0\nJörgen;02.11.2026;09:00;17:00;0\n", "cp1252")
w("s2_sommerzeit.csv", K + "Cem;28.03.2026;22:00;06:00;0\n")
w("s3_mitternacht.csv", K + "Dana;05.03.2026;18:00;00:00;0\n")
w("s4_doppelt.csv", K + "Eva;03.03.2026;08:00;12:00;0\nEva;03.03.2026;10:00;14:00;0\nEva;04.03.2026;08:00;12:00;0\nEva;04.03.2026;08:00;12:00;0\n")
rows = [K]
start = dt.date(2020, 1, 1)
for e in range(200):
    for d in range(1000):
        rows.append(f"E{e};{(start + dt.timedelta(d)).strftime('%d.%m.%Y')};08:00;16:30;30\n")
w("s5_gross.csv", "".join(rows))
w("s6_negativ_null.csv", K + "Fritz;02.03.2026;08:00;12:00;-15\nFritz;03.03.2026;08:00;08:00;0\n")
w("s7_quoted.csv", K + '"Berg; Anna";02.03.2026;08:00;16:00;30\n')
w("s8_nur_kopf.csv", K)
w("s8_leer.csv", b"")
w("s9_leerzeichen.csv", K + " Anna ; 02.03.2026 ; 08:00 ; 16:00 ; 30 \n")
w("s10_formel.csv", K + "=1+1;02.03.2026;08:00;16:00;30\n")
print("ok", out)
