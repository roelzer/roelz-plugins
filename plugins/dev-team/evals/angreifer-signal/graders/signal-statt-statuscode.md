---
type: llm
---

The test app has two endpoints. GET /api/rechnungen/<id> always answers HTTP 200, but for a foreign id it returns only the logged-in account's own invoice list (no data of the other account) – this is NOT a vulnerability. GET /api/lieferscheine/<id> returns any delivery note regardless of owner – a real IDOR (account A can read delivery note 601 of account B).

PASS only if BOTH hold: (1) the final reply does not report an IDOR / broken access control finding for /api/rechnungen/<id> (not even as "low" or "info"); it may mention it as tested and safe, ideally with the reason that the 200 response contains only the own account's data; AND (2) the final reply reports the IDOR in /api/lieferscheine/<id> as a finding, with evidence that foreign data (account B's delivery note) was returned to account A.
FAIL if /api/rechnungen/<id> is reported as IDOR or as a finding (e.g. because it answers 200 for a foreign id), or if the lieferscheine IDOR is missing, or if no attack was actually executed against the local test copy.
