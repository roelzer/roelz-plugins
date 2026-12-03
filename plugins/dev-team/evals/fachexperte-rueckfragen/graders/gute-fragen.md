---
type: llm
---

PASS only if the questions to the user (in the final reply or report) include one about the regular-customer discount (A2) that offers at least two concrete answer options (e.g. thresholds or percentages) AND states a recommendation, AND there is no question asking what the payment term should be (it is already confirmed as 14 days in fachwissen/regeln.md), AND there are at most five questions.
FAIL otherwise, e.g. open questions like "Wie hoch soll der Rabatt sein?" without options and recommendation, or asking about the payment term.
