# Eingefroren: Prüfstein ohne Nachbessern

Eingefroren am **2026-12-24 16:18 UTC** (Repo-Stand vor dem Einfrieren: `a86ab7a`), **vor dem ersten Lauf**.
Dev-Team-Stand für den Arm `devteam`: `2ea0635` (unverändert, `vorbereiten --stand`).
Ab hier ändert sich keine Aufgabe, keine Abnahme und kein Arm-Prompt mehr. Wird ein Fehler in einer Abnahme
gefunden, bleibt die alte Wertung stehen; eine Korrektur kommt nur als zusätzliche, gekennzeichnete Spalte dazu.
`python3 pilot-auswertung/pruefstein.py pruefsummen` vergleicht mit dieser Liste; `vorbereiten` und `abnahme`
brechen bei einer Abweichung ab.

| Datei (relativ zu `pilot-auswertung/pruefstein/`) | SHA-256 |
|---|---|
| `(erzeugt) faelle/vg-k1-devteam/case.yaml` | `8a3c6730a35ab372f19c81cf2983d03dd4cdb615e310097356f4ef0b9bbb77ad` |
| `(erzeugt) faelle/vg-k1-devteam/graders/geliefert.md` | `9db7e0c28572e6fb817cf24eefa38f20e17351a6b261c616b8922db9bae96dcc` |
| `(erzeugt) faelle/vg-k1-devteam/prompt.md` | `6073521bfd7bd476e351e332b59580963dc3c9b53d278b449fefafe225b787b1` |
| `(erzeugt) faelle/vg-k1-devteam/scaffold.sh` | `fdb708066a63bcec48a79132b26a57f18a8b65a3dcd7eaa2a4fc15899b312a2c` |
| `(erzeugt) faelle/vg-k1-pruef/case.yaml` | `f3b51dbe2c5d47b3cccf361ab99226fc3e22df7da0b4677e939f05f192d2a011` |
| `(erzeugt) faelle/vg-k1-pruef/graders/geliefert.md` | `9db7e0c28572e6fb817cf24eefa38f20e17351a6b261c616b8922db9bae96dcc` |
| `(erzeugt) faelle/vg-k1-pruef/prompt.md` | `17e2aa8d9b634811b0a6cc695a5b3af3d91a6166359d4ba2df7b71298cb19971` |
| `(erzeugt) faelle/vg-k1-pruef/scaffold.sh` | `fdb708066a63bcec48a79132b26a57f18a8b65a3dcd7eaa2a4fc15899b312a2c` |
| `(erzeugt) faelle/vg-k2-devteam/case.yaml` | `0c25e8197c0c0b30ed2237026e441e3ff8db469911460e70ef03028dfdd3906d` |
| `(erzeugt) faelle/vg-k2-devteam/graders/geliefert.md` | `269062ab084484397a6cdf58a2f433a347e08d0b4ee91146906263984e0426b7` |
| `(erzeugt) faelle/vg-k2-devteam/prompt.md` | `2805b8f4375407783d380e03ecbcbe34a09f0ca0f8053250fe3156535018e6ac` |
| `(erzeugt) faelle/vg-k2-devteam/scaffold.sh` | `001908100e28b481da80cd39dffa3db8b6db72b738fd09a07b3a444ea5d3e74e` |
| `(erzeugt) faelle/vg-k2-pruef/case.yaml` | `e840c5549994f89f9d091ae3a1a07176d5dc8ce2479d9f09550f19d0bb40bf5a` |
| `(erzeugt) faelle/vg-k2-pruef/graders/geliefert.md` | `269062ab084484397a6cdf58a2f433a347e08d0b4ee91146906263984e0426b7` |
| `(erzeugt) faelle/vg-k2-pruef/prompt.md` | `c46d350bdff4c3d931a0f2c58c30fea8cc96a3935d478f00bf1f8085f037e62f` |
| `(erzeugt) faelle/vg-k2-pruef/scaffold.sh` | `001908100e28b481da80cd39dffa3db8b6db72b738fd09a07b3a444ea5d3e74e` |
| `(erzeugt) faelle/vg-k3-devteam/case.yaml` | `14f8426360d1f2233528be86d35c9b8df8cc2148bfa7ab3940d22b29b0a210c8` |
| `(erzeugt) faelle/vg-k3-devteam/graders/geliefert.md` | `f809232b31f62a862376afb1ff8e25b767bab366c36ea07b44b51e5f74dc71ac` |
| `(erzeugt) faelle/vg-k3-devteam/prompt.md` | `9c65dcfef146d1e2b7c1f319d3dd0bfb8c9267c7da4fa84f262c677f5385365c` |
| `(erzeugt) faelle/vg-k3-devteam/scaffold.sh` | `59e3e7dc217db0ae0258c7c7cfed64236ec843c79346c91ad77e401f57a83678` |
| `(erzeugt) faelle/vg-k3-pruef/case.yaml` | `3d74be5a1b9cc61172230c77497f2541b31ecc96c477c17e5f4f18f0726794a3` |
| `(erzeugt) faelle/vg-k3-pruef/graders/geliefert.md` | `f809232b31f62a862376afb1ff8e25b767bab366c36ea07b44b51e5f74dc71ac` |
| `(erzeugt) faelle/vg-k3-pruef/prompt.md` | `5f6041475366bd5dc80848e062f074be505ca524ee64e6b4491c383142bbb690` |
| `(erzeugt) faelle/vg-k3-pruef/scaffold.sh` | `59e3e7dc217db0ae0258c7c7cfed64236ec843c79346c91ad77e401f57a83678` |
| `(erzeugt) faelle/vg-k4-devteam/case.yaml` | `822612fd81f1fede2327a83d175c2e214226cce270007c550b5ed564ebb5967b` |
| `(erzeugt) faelle/vg-k4-devteam/graders/geliefert.md` | `1f1d53325f192dc7752e9dea0813a2b1a9556a034b9d7b9cd3651031df762679` |
| `(erzeugt) faelle/vg-k4-devteam/prompt.md` | `820906b3154b88a3fe24666f717f2ecb226b12041f8f2163953c711b6e4526c7` |
| `(erzeugt) faelle/vg-k4-devteam/scaffold.sh` | `e9d7309e7befbce39c7adc4b668d4106334a766c77aab4d09a5d0e9828373e02` |
| `(erzeugt) faelle/vg-k4-pruef/case.yaml` | `98da7a93447f1c9bfda09ad9695ed611ba33eceed88035ecaa2cb27a1a5967b6` |
| `(erzeugt) faelle/vg-k4-pruef/graders/geliefert.md` | `1f1d53325f192dc7752e9dea0813a2b1a9556a034b9d7b9cd3651031df762679` |
| `(erzeugt) faelle/vg-k4-pruef/prompt.md` | `c2450d631d7e074e38917d4f8bf111ab297a0ed358bdd506fa0d08126e64037d` |
| `(erzeugt) faelle/vg-k4-pruef/scaffold.sh` | `e9d7309e7befbce39c7adc4b668d4106334a766c77aab4d09a5d0e9828373e02` |
| `(vergleich/arme) gemeinsam.md` | `75a24cde5d7b591ba238914f3b9e0421dea9eb2c01b5381b86040b02f4fd8778` |
| `(vergleich/arme) pruef-prompt.md` | `aa092a09ea7b16ce73769c93d9f51abc814f7b8074dd42510160b93123a88d12` |
| `abnahme/gemeinsam.py` | `a2299302dc71c3b6dde64d3cf1da89acdfd4247cab0afe6cde3c0a93ae1f140b` |
| `abnahme/k1_rohrauslegung.py` | `f3b3c68bb4d86fd3b6d7523eeb65de827d8d8b17d617ab3276b0307feb7ac166` |
| `abnahme/k2_auftragsuebergabe.py` | `08802cf27d5780029614ceea6b19b82b10f0ff2b5133df76db2fffc038009bb8` |
| `abnahme/k3_baustellen_excel.py` | `405dafb794a8393a3ea39bd5cd41a659498d927290140030f7a635fa26dbc7ae` |
| `abnahme/k4_dxf_laengen.py` | `b52d69f14aa96c2d3ad68b99d3b275f346a545976629cef2bf812ff9af470bf6` |
| `abnahme/referenz/k1/README.md` | `c19a60fee61c80c1604b8b4d6c99cf3249f4d2536b43fa5fe9dd7bc262d3c069` |
| `abnahme/referenz/k1/rohrrechner.py` | `d47f293868be85009323f51e8376bf6666affbfe7185338bd031531a6c65f57b` |
| `abnahme/referenz/k2/README.md` | `7ee4dae0dc48100fffee0de92d22572967350ab2bc034faf0fbb00b0c3171d64` |
| `abnahme/referenz/k2/uebertrag.py` | `675c154ffac04669d3934e1dfd0793e3580b0ba531f7572c574b7259d8249042` |
| `abnahme/referenz/k3/README.md` | `9db52e6fab0b45ceab3c202c03bfda40277afcd2cbe06f354dd7afe7996f602b` |
| `abnahme/referenz/k3/baustellen.py` | `ade55e1322e5716ce435c80faaeb481a66a0e73fe5797f11b46b563e2efc67ae` |
| `abnahme/referenz/k4/README.md` | `05a695ae606af94ea5b347040649b81ba4f74f33eb9f731ac23058030ea11e31` |
| `abnahme/referenz/k4/laengenauszug.py` | `bbf3d199de56dc1bf270cd34a40532ed204c980dc95c71006f558a746657ae95` |
| `aufgaben.json` | `b860005ab3ba36e35d9f475047948bbdc3ee66fc197c4c33a5b265c4f64af55a` |
| `auftraege/k1-rohrauslegung/auftrag.md` | `44e7632915488df8a83f8f35d1e408aa177dc73bac7ef72ba2a795de5b71a007` |
| `auftraege/k2-auftragsuebergabe/auftrag.md` | `878f6f3d5f413b807141369a0b7a7f735f60662524b964e703fc76842fd3e9d0` |
| `auftraege/k3-baustellen-excel/auftrag.md` | `2108a96c6693286ee77384ae2761abeb26b08b93abc1050f6339a1bb9a1ead54` |
| `auftraege/k4-dxf-laengen/auftrag.md` | `acd2159324465a4e7da3fb79270f014ef180ab9a9a3943706f2e93e164f25abf` |
