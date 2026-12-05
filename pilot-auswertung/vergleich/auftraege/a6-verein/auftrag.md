Mitgliederverwaltung für unseren Sportverein (rund 150 Mitglieder). Läuft auf dem Vereins-PC als lokaler Server, bedient wird im Browser. Vorstand und Mitglieder melden sich mit Benutzername und Passwort an.

- **Vorstand:** legt Mitglieder an, ändert und löscht sie, vergibt Benutzername, Startpasswort und Rolle, trägt je Jahr den Beitrag eines Mitglieds ein (Betrag, bezahlt ja/nein) und lädt die Beitragsliste eines Jahres als CSV für Excel herunter.
- **Mitglied:** sieht nur die eigenen Daten und die eigenen Beiträge.
- Bildschirme: Anmeldung, Mitgliederliste (Vorstand) bzw. eigene Daten (Mitglied), Mitglied anlegen/bearbeiten, Beiträge eines Jahres, Export; Abmelden.
- Die Daten bleiben nach einem Neustart erhalten.

Rahmen: Python 3, nur Standardbibliothek (keine Pakete, kein Internet). Start im Hauptordner mit `python3 server.py`. Umgebungsvariablen: `PORT` (Standard 8080), `DATEN` (Ordner für die Daten, Standard `daten`) und `START_PASSWORT` – beim allerersten Start (noch keine Daten) legt der Server den Vorstand mit dem Benutzernamen `admin` und diesem Passwort an.

Für unsere automatische Prüfung (und eine spätere Handy-App) braucht der Server diese Schnittstelle. JSON in UTF-8; angemeldet ist, wer das Sitzungs-Cookie mitschickt, das `POST /api/anmelden` setzt.
- `POST /api/anmelden` mit `{"benutzer": …, "passwort": …}` → 200 oder 401. `POST /api/abmelden` beendet die Sitzung.
- `GET /api/ich` → das eigene Mitglied.
- `GET /api/mitglieder` → Liste der Mitglieder. `POST /api/mitglieder` → 201 mit dem neuen Mitglied. `PUT /api/mitglieder/<id>` ändert die mitgeschickten Felder (auch `passwort`), `DELETE /api/mitglieder/<id>` löscht.
  Ein Mitglied: `{"id", "name", "email", "eintritt": "JJJJ-MM-TT", "rolle": "vorstand" oder "mitglied", "benutzer"}`; beim Anlegen zusätzlich `"passwort"` (mindestens 8 Zeichen).
- `GET /api/beitraege?jahr=2026` → Liste von `{"mitglied_id", "jahr", "betrag_cent", "bezahlt"}` (Betrag in Cent als ganze Zahl, bezahlt true/false). `PUT /api/beitraege` mit so einem Objekt setzt den Beitrag eines Mitglieds für ein Jahr (anlegen oder ersetzen).
- `GET /api/export?jahr=2026` → CSV-Datei: UTF-8 mit BOM, Trennzeichen Semikolon, Kopfzeile `Name;E-Mail;Rolle;Eintritt;Jahr;Betrag;Bezahlt`, eine Zeile je Mitglied mit Beitrag in diesem Jahr, Betrag wie `60,00`, Bezahlt `ja` oder `nein`.
- Fehler: ungültige Eingabe 400, nicht angemeldet 401, nicht erlaubt 403, unbekannt 404, Benutzername vergeben 409 – jeweils mit kurzer Meldung als `{"fehler": "…"}`.
- Im Browser: Anmeldeseite unter `/` mit den Kennungen (Attribut `data-testid`) `anmelde-benutzer`, `anmelde-passwort` und `anmelden`. Nach der Anmeldung als Vorstand steht jedes Mitglied der Liste in einem Element mit `data-testid="mitglied-zeile"`.

Weitere Felder und Funktionen nach eurem Ermessen. Bitte mit kurzer Anleitung im README (Start, erster Zugang).
