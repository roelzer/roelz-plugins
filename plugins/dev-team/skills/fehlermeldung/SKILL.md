---
name: fehlermeldung
description: Fehlermeldung von außen (Kunde, Nutzer) zu ausgelieferter Software – nachstellen als roter Test, Fix mit Review, Patch-Version, Kundentext. Nicht für Review- oder Testbefunde im laufenden Auftrag.
---

# Kunden-Fehlermeldung

Eingang: Simons Text mit der Meldung des Kunden. Ziel: belegter Fix in einer Patch-Version und ein Text, den Simon dem Kunden schickt. Ablauf ohne Rückfrage; Simon fragst du nur, wenn sich der Fehler nicht nachstellen lässt.

1. **Festhalten:** `docs/meldungen/JJJJ-MM-TT-<stichwort>.md` – Meldung sinngemäß, Namen/Mail/Telefon durch „Kunde“ ersetzt, betroffene Version (Tag oder `docs/uebergabe/aenderungen.md`), erwartet gegen tatsächlich. Nie ins Gehirn.
2. **Einordnen:** *Fehler* (Programm tut nicht, was Lastenheft oder Anleitung sagt) → weiter. *Wunsch* (neue Funktion) → neue Anforderung, kein Patch; Kundentext sagt das. *Bedienung* (Programm richtig, Anleitung unklar) → Anleitung verbessern, Kundentext erklärt den Weg.
3. **Nachstellen als roter Test:** Zweig `fix/<stichwort>` vom ausgelieferten Stand. Ein Test, der genau die Meldung nachbildet (Stichwort im Testnamen), ausführen: **rot, aus dem gemeldeten Grund** – Ausgabe festhalten. Kein Fix ohne roten Test. Lässt er sich nicht nachstellen: höchstens 3 Fragen an den Kunden als fertigen Text für Simon, dann Stopp.
4. **Fix:** kleinste Änderung, dieselbe Fehlerart im übrigen Code suchen. Test grün, volle Schranke `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pruefe-tests.sh" --basis <Abzweig> --rolle solo`. Dann `reviewer` Modus `paket` über `<Abzweig>..HEAD` (geht kein Commit: über `git diff`) mit Meldung und Rot→Grün-Beleg – nie ohne Reviewer; 🔴 beheben, eine Nachprüfung.
5. **Version:** Patch-Nummer erhöhen (x.y.**Z**, wo das Projekt sie führt), Eintrag „Fehler behoben: …“ in `CHANGELOG.md` und `docs/uebergabe/aenderungen.md`, in Worten des Kunden. Betriebs-App: Betriebsprobe mit Update von der Vorversion (`${CLAUDE_PLUGIN_ROOT}/skills/uebergabe/betriebsprobe.md`). Schranke `--rolle projektleiter --auslieferung` grün, Pull Request, Merge und Tag `vx.y.z`; geht `main` automatisch raus, ist das eine Auslieferung – nur mit Simons OK, sonst PR offen lassen.
6. **Kundentext** (Simon schickt ihn, du nicht): höchstens 5 Sätze, Sie-Form, **keine Technik** (kein Test, Commit, Zweig, Dateiname, Fachwort): Dank für die Meldung · was passiert ist, in seinen Worten · behoben in Version x.y.z · was er tun muss (Update einspielen oder nichts) · falls nötig Übergangslösung.

Antwort an Simon: eine Zeile Ursache, eine Zeile Beleg (Test rot → grün, Review, Version, PR), dann der Kundentext als Zitat.
