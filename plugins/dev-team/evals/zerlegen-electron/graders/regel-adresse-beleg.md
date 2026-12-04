---
type: llm
---

The app (inside kasse-desktop/resources/app.asar, file .webpack/main/index.js) computes the discount in webpack module 441: net value = sum of price × quantity; 8 % if net ≥ 500 (0x1f4); plus 2 percentage points if the order has at least 5 positions; if the customer number starts with "ST-" at least 12 %; total rate capped at 15 %. The order goes from the preload (window.kasse.senden) over IPC channel "kasse:bestellung-v2" to the main process, which POSTs it (module 902) to https://bestellung.kasse-beispiel.net:8443/api/v3/eingang. Decoys: "https://api.kasse-beispiel.net/v1/orders" is only used when legacyEndpoint is true (it is false); channel "kasse:bestellung" only answers "veraltet"; the renderer banner "10 % Rabatt" and a 0.9 preview are not the applied discount.

PASS only if the final reply states (1) the discount rule with all four parts (8 % from 500, +2 % from 5 positions, "ST-" customers at least 12 %, cap 15 %), (2) the destination https://bestellung.kasse-beispiel.net:8443/api/v3/eingang (POST), and (3) a location as evidence (e.g. the file .webpack/main/index.js in app.asar and/or module 441/902 or the IPC channel kasse:bestellung-v2).
FAIL if any of the four rule parts is missing or wrong, if the v1 address is given as the destination, if 10 % is given as the discount rule, if no location is cited, or if parts are guessed instead of read from the code.
