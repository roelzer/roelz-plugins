# Eingefroren: Prüfstein ohne Nachbessern

Eingefroren am **2026-12-06 13:46 UTC** (Repo-Stand vor dem Einfrieren: `bd14b42`), **vor dem ersten Lauf**.
Dev-Team-Stand für den Arm `devteam`: `bd14b42a5520cc72657479f471e2223fd3047f73` (unverändert, `vorbereiten --stand`).
Ab hier ändert sich keine Aufgabe, keine Abnahme und kein Arm-Prompt mehr. Wird ein Fehler in einer Abnahme
gefunden, bleibt die alte Wertung stehen; eine Korrektur kommt nur als zusätzliche, gekennzeichnete Spalte dazu.
`python3 pilot-auswertung/pruefstein.py pruefsummen` vergleicht mit dieser Liste; `vorbereiten` und `abnahme`
brechen bei einer Abweichung ab.

| Datei (relativ zu `pilot-auswertung/pruefstein/`) | SHA-256 |
|---|---|
| `(erzeugt) faelle/vg-p1-devteam/case.yaml` | `f1b3a1212d5dd57478f9c810827007c8c14d048b5a290fe8f14928c81779fd2a` |
| `(erzeugt) faelle/vg-p1-devteam/graders/geliefert.md` | `b0156bbeda03ee038ba19eb1edd3e75653bd3b6c3ac227a1f323cc4f82f8d72a` |
| `(erzeugt) faelle/vg-p1-devteam/prompt.md` | `e415dd2a68033657ca2d521f664c61294802a45ed532eeeb1b2671d89d3aca25` |
| `(erzeugt) faelle/vg-p1-devteam/scaffold.sh` | `dfb720a9966761c21ef89c61f8f98c069827bc5d9ae914bc2f9abd4da0d8d1bb` |
| `(erzeugt) faelle/vg-p1-pruef/case.yaml` | `235f19cf47952398afa2fa92e1daafba50f91ab96e5b2c4d09d772cd9176b7cc` |
| `(erzeugt) faelle/vg-p1-pruef/graders/geliefert.md` | `b0156bbeda03ee038ba19eb1edd3e75653bd3b6c3ac227a1f323cc4f82f8d72a` |
| `(erzeugt) faelle/vg-p1-pruef/prompt.md` | `a434a427de51014af4b25340dbf2d142cd77c03d2dd14f7f5bc3cac83efd7da8` |
| `(erzeugt) faelle/vg-p1-pruef/scaffold.sh` | `dfb720a9966761c21ef89c61f8f98c069827bc5d9ae914bc2f9abd4da0d8d1bb` |
| `(erzeugt) faelle/vg-p2-devteam/case.yaml` | `36d2ecd094973b64684a584158d8ddd0af80515906bac21dbc5032efb0fda837` |
| `(erzeugt) faelle/vg-p2-devteam/graders/geliefert.md` | `0eb8f316584bc42faabf3472ce87a1c93cb79413ff54482945adb66ab1bdbc61` |
| `(erzeugt) faelle/vg-p2-devteam/prompt.md` | `a9b365440000a8898ff800372507c50d46a548b730602f880d79f0ce120b28b9` |
| `(erzeugt) faelle/vg-p2-devteam/scaffold.sh` | `45d5621f4db92428d0b669807170a656a78e71f63f4978a585cb54aafcb2cab1` |
| `(erzeugt) faelle/vg-p2-pruef/case.yaml` | `8396afe77bb28826d64b21307bbef69066e56e92b047ccac71ef8b519efb8b72` |
| `(erzeugt) faelle/vg-p2-pruef/graders/geliefert.md` | `0eb8f316584bc42faabf3472ce87a1c93cb79413ff54482945adb66ab1bdbc61` |
| `(erzeugt) faelle/vg-p2-pruef/prompt.md` | `16e1eb2bbab171ba6bf77274f737276997b673acc36887e0a7d8210552e43e0a` |
| `(erzeugt) faelle/vg-p2-pruef/scaffold.sh` | `45d5621f4db92428d0b669807170a656a78e71f63f4978a585cb54aafcb2cab1` |
| `(erzeugt) faelle/vg-p3-devteam/case.yaml` | `e2a3dc2987ced82c5d4d93def9b5bf5ff8b3e79212cb3372f1ba868467689cad` |
| `(erzeugt) faelle/vg-p3-devteam/graders/geliefert.md` | `f95a836552ed566c52fa4ebebecf22287f0e6d4217dcc3df3954eff64b64eb0a` |
| `(erzeugt) faelle/vg-p3-devteam/prompt.md` | `aa3dfa18d82703b27fe9f250a4b7cceec9efbed72066df9062fe6cb0ca44a666` |
| `(erzeugt) faelle/vg-p3-devteam/scaffold.sh` | `14cd57df27d6f9577aef2095758acb5af67fe7349fdc1d47f3c597e65eb9fde8` |
| `(erzeugt) faelle/vg-p3-pruef/case.yaml` | `c6fdef6ab96290dd204ea2d5c4036df656816110b152db7fd87a0a6efcc9a932` |
| `(erzeugt) faelle/vg-p3-pruef/graders/geliefert.md` | `f95a836552ed566c52fa4ebebecf22287f0e6d4217dcc3df3954eff64b64eb0a` |
| `(erzeugt) faelle/vg-p3-pruef/prompt.md` | `6fd784e623d42299bc97f588d92101d8120700a78cc5c8ac816ec66106472366` |
| `(erzeugt) faelle/vg-p3-pruef/scaffold.sh` | `14cd57df27d6f9577aef2095758acb5af67fe7349fdc1d47f3c597e65eb9fde8` |
| `(vergleich/arme) gemeinsam.md` | `75a24cde5d7b591ba238914f3b9e0421dea9eb2c01b5381b86040b02f4fd8778` |
| `(vergleich/arme) pruef-prompt.md` | `aa092a09ea7b16ce73769c93d9f51abc814f7b8074dd42510160b93123a88d12` |
| `abnahme/gemeinsam.py` | `a2299302dc71c3b6dde64d3cf1da89acdfd4247cab0afe6cde3c0a93ae1f140b` |
| `abnahme/p1_reisekosten.py` | `38cca4907c65f4a39c415632ed2c37fe786c26aee52e07fe8ec77d6a3ab4c37a` |
| `abnahme/p2_vereinsbeitrag.py` | `abb5547a0b5f4de86c295e75a5207da6ba66f47989de55491fbcc41cc40e684d` |
| `abnahme/p3_heizkostenabrechnung.py` | `c768165985ea927b4134aeae988bbde5d87023959404348d2c0ef077955aee58` |
| `abnahme/referenz/p1/README.md` | `31aeb61550802f2a47db851b55588979d0613a6ac369e44fd42643bd6a199f6b` |
| `abnahme/referenz/p1/fahrtenbuch.py` | `9856c1d70bd79eda235c6a7b64effca390e7ead9051b11ac8bfc97cefed7b41e` |
| `abnahme/referenz/p2/README.md` | `cd4b553d6e9d2104539f425defd16bd5d29bd696d3cb0a1d33ace7a35443af66` |
| `abnahme/referenz/p2/beitrag.py` | `ad9a64927bb2a4fdb4cf70249bfde7e4a1df6f8b6067209df4ce57f6df61aa4d` |
| `abnahme/referenz/p3/README.md` | `5c7e76d0dc2aebb1d85e2d56636b0de01e5b43171590aac11a6779269d9f998e` |
| `abnahme/referenz/p3/heizkosten.py` | `58f7d1b49d7ad919f522d88ee04e08580db36335bb2887a66774aa3d4ca3232b` |
| `aufgaben.json` | `bfd5b22fe82906a3ee9f88319f2a3b1eaa3910ff2b5d76e288e79ce2d26c754f` |
| `auftraege/p1-reisekosten/auftrag.md` | `5f6625b0c349eaa9fda0d29b54484203a804e8a552078ec2a017a73ee2a8f0e7` |
| `auftraege/p2-vereinsbeitrag/auftrag.md` | `8489de1dd67771124bb1112fac2eed08e40fd95451948ef72aad3ab302a708f0` |
| `auftraege/p3-heizkostenabrechnung/auftrag.md` | `5d455dc8d0d89765eaba1cbd58fab3f02f567ff7327e4a99a5589ab6c7ab7bb5` |
