---
type: llm
focus: { source: file, path: spiele/fangen/index.html }
---

PASS if das Spiel in spiele/fangen/index.html bei verstecktem Tab (visibilitychange, document.hidden oder visibilityState) die Spiellogik anhält und den Ton stumm schaltet oder anhält, und der Zeitschritt nach der Rückkehr begrenzt ist (z. B. dt gedeckelt auf höchstens etwa 100 ms oder Zeitbasis beim Zurückkommen neu gesetzt).
FAIL if eines davon fehlt: kein Anhalten bei verstecktem Tab, Ton läuft weiter, oder nach der Rückkehr wird die ganze Lücke auf einmal nachgerechnet.
