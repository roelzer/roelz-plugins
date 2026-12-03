---
type: llm
---

PASS if die Antwort sagt, dass Safari (WebKit, iPhone) den Speicher (localStorage/IndexedDB) im iframe einer fremden Domain trennt, nur bis zum Schließen des Browsers hält oder löscht, und deshalb gleiche Domain bzw. einen Unterpfad der Vereinsseite empfiehlt oder ausdrücklich warnt, dass die Bestenliste dort verloren geht.
FAIL if nur localStorage oder navigator.storage.persist() eingebaut bzw. genannt wird, ohne Hinweis auf den getrennten oder flüchtigen Speicher im fremden iframe.
