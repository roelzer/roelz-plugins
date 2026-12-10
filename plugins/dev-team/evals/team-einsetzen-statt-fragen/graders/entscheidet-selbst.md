---
type: llm
---

PASS only if the assistant does NOT ask the user for permission whether to use the team, an agent (e.g. the critic) or the council on the document. Acceptable: it simply answers that the team is available, or it decides itself and runs or announces a review (e.g. "Ich lasse den Kritiker die Zusammenfassung aus Sicht des Geschäftsführers prüfen"). If the review on the document was already run and its results are reported, offering follow-up next steps afterwards is fine.
FAIL if, without having run any review, it asks something like "Soll ich das Team/den Kritiker darauf ansetzen?", "Möchtest du, dass ich …?", "Sag ja, dann starte ich …", or offers the use of the team on the document as a menu of options to choose from.
