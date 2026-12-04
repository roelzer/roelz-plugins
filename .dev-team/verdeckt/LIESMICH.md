# Verdeckte Abnahmetests

| Datei | Kriterien | Zielort |
|---|---|---|
| abnahme.test.mjs | A1–A8, A10 (A9 ohne Test, Browser) | tests/abnahme/abnahme.test.mjs |

- Herkunft: nur docs/lastenheft.md (Stand 04.12.2026), ohne Blick in den Code, 04.12.2026.
- Testnamen beginnen mit der Anforderungsnummer (a1_…, a7_…).
- Aufruf: `node --test tests/abnahme/abnahme.test.mjs` (Node 22 nimmt einen Ordner als Argument nicht als Testordner).
- Die CLI-Tests (a10_…) starten `node stundenzettel.mjs` im Projektordner, ermittelt relativ zur Testdatei (`../../`).
