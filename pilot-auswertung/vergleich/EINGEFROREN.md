# Eingefroren: verdeckte Abnahme des großen Vergleichs

Eingefroren am **2026-12-05 13:28 UTC** (Repo-Stand vor dem Einfrieren: `ed766ba`), **vor dem ersten Lauf**.
Ab hier ändert sich kein Prüfer, kein Auftrag, kein Ausgangsstand und kein Arm-Prompt mehr.
`python3 pilot-auswertung/vergleich.py pruefsummen` vergleicht die Dateien mit dieser Liste;
`vorbereiten`, `abnahme`, `blind` und `bericht` brechen bei einer Abweichung ab.

Wird trotzdem ein Fehler in einem Prüfer gefunden, bleibt die alte Wertung im Bericht stehen; eine
Korrektur kommt nur als zusätzliche, gekennzeichnete Spalte dazu (mit Datum und Grund hier unten).

| Datei (relativ zu `pilot-auswertung/vergleich/`) | SHA-256 |
|---|---|
| `(erzeugt) faelle/vg-a1-devteam/case.yaml` | `ae147d7796e1fe8b3256b2177f46429b160540188ea0eab5ce10d9722df8a492` |
| `(erzeugt) faelle/vg-a1-devteam/graders/geliefert.md` | `ad39180b2e8ad1ad13b44dead37728c52aec59615ae1f854bb62236cadf4d53d` |
| `(erzeugt) faelle/vg-a1-devteam/prompt.md` | `c169ae2c132cec200035e46383ae55d74bdc6c607c1fef9a5fae6ed16010b83a` |
| `(erzeugt) faelle/vg-a1-devteam/scaffold.sh` | `7e988cca43c7ad52fd349b32ba466927f6b337f8a80b66c7a21968e4ab6fbf1b` |
| `(erzeugt) faelle/vg-a1-ohne/case.yaml` | `79b24f7461052cd8d65603148d6c58ec7b6c84ad4e15ab99de1724110a286bb3` |
| `(erzeugt) faelle/vg-a1-ohne/graders/geliefert.md` | `ad39180b2e8ad1ad13b44dead37728c52aec59615ae1f854bb62236cadf4d53d` |
| `(erzeugt) faelle/vg-a1-ohne/prompt.md` | `e215ac08d951fa747afd631f4ebd9a3639fc086e853e97c9e7d96fc9004f2998` |
| `(erzeugt) faelle/vg-a1-ohne/scaffold.sh` | `7e988cca43c7ad52fd349b32ba466927f6b337f8a80b66c7a21968e4ab6fbf1b` |
| `(erzeugt) faelle/vg-a1-pruef/case.yaml` | `e17ae93e455f96f76f5a83268d1badffd5f7fbc8a4b9850c2985e2487c7de635` |
| `(erzeugt) faelle/vg-a1-pruef/graders/geliefert.md` | `ad39180b2e8ad1ad13b44dead37728c52aec59615ae1f854bb62236cadf4d53d` |
| `(erzeugt) faelle/vg-a1-pruef/prompt.md` | `049f7fce2919415663b748ba850b060725afa73d5c1ee144022c8f944fb1f5cd` |
| `(erzeugt) faelle/vg-a1-pruef/scaffold.sh` | `7e988cca43c7ad52fd349b32ba466927f6b337f8a80b66c7a21968e4ab6fbf1b` |
| `(erzeugt) faelle/vg-a2-devteam/case.yaml` | `246dd791d4e434257d8030b5b351d53cfc33a92de2434f7228ee71fc74b55f0e` |
| `(erzeugt) faelle/vg-a2-devteam/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-devteam/prompt.md` | `10bd1d49ab1bd8b73b8fa63917ae77f91a197c3d8f2db36beeb2dab1d8fd535f` |
| `(erzeugt) faelle/vg-a2-devteam/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |
| `(erzeugt) faelle/vg-a2-ohne/case.yaml` | `1c1e21c7ef414a3e26a9d0f5ec50195507ae220f5bf98c41107bffde57508a35` |
| `(erzeugt) faelle/vg-a2-ohne/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-ohne/prompt.md` | `cf700ecc50c7bfdfc964183dec7e291c6a8f2629c8de6837441e1ca4ae367464` |
| `(erzeugt) faelle/vg-a2-ohne/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |
| `(erzeugt) faelle/vg-a2-pruef/case.yaml` | `e8e0977eabf65ae8c0687fcfe0903273b5f3fa9a9ef6d94ff931c4ef873c1cb7` |
| `(erzeugt) faelle/vg-a2-pruef/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-pruef/prompt.md` | `9112a87257f5f6ab724672647f19a9806471dcf885f021711f6e6523468575b9` |
| `(erzeugt) faelle/vg-a2-pruef/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |
| `(erzeugt) faelle/vg-a3-devteam/case.yaml` | `d967409c20c6fe2d02c2c680b606b6820fc188fbefc82dda105c20fb244f1897` |
| `(erzeugt) faelle/vg-a3-devteam/graders/geliefert.md` | `a57bd945ff98f98e09d32232fcdfece2f06f24328eec28a786c09087658e3e99` |
| `(erzeugt) faelle/vg-a3-devteam/prompt.md` | `8455839900af104e318429329bbb0f8e8479408e60014d164fb6581a30b5557a` |
| `(erzeugt) faelle/vg-a3-devteam/scaffold.sh` | `571c55e2d8a4a461aadac60b0fe0296d04002a97f638e16cd44c4fa53985a3c6` |
| `(erzeugt) faelle/vg-a3-ohne/case.yaml` | `7cadf74f6a6d0d17fef929b664a6359e305e20cbe5e6ded7fafe9b411955dd35` |
| `(erzeugt) faelle/vg-a3-ohne/graders/geliefert.md` | `a57bd945ff98f98e09d32232fcdfece2f06f24328eec28a786c09087658e3e99` |
| `(erzeugt) faelle/vg-a3-ohne/prompt.md` | `503dd34d6298182f71d760640059fc1fdd08532127cf562b5eda4e080a5e1cee` |
| `(erzeugt) faelle/vg-a3-ohne/scaffold.sh` | `571c55e2d8a4a461aadac60b0fe0296d04002a97f638e16cd44c4fa53985a3c6` |
| `(erzeugt) faelle/vg-a3-pruef/case.yaml` | `c1af68bd879cd64e32304bf7666cdfa81a032d9723ca4e45d3ecac5d02603079` |
| `(erzeugt) faelle/vg-a3-pruef/graders/geliefert.md` | `a57bd945ff98f98e09d32232fcdfece2f06f24328eec28a786c09087658e3e99` |
| `(erzeugt) faelle/vg-a3-pruef/prompt.md` | `fc8345ee56dc9cea9ebab9590fb61f04ab8fc5db3713c62cd8b58ad32279925e` |
| `(erzeugt) faelle/vg-a3-pruef/scaffold.sh` | `571c55e2d8a4a461aadac60b0fe0296d04002a97f638e16cd44c4fa53985a3c6` |
| `(erzeugt) faelle/vg-a4-devteam/case.yaml` | `5e99ece964a735a873bd4e7401df2303204e0ec6dc006abca1b6cb7b4ea107fd` |
| `(erzeugt) faelle/vg-a4-devteam/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a4-devteam/prompt.md` | `21312eb3f7a7ed593845192669ed6e9d605837bccb76e1b9d4c9ce59debec7f3` |
| `(erzeugt) faelle/vg-a4-devteam/scaffold.sh` | `6ccd2f777f6199822d5420fa93b4aaaff73e1aa23cd383765bb079d5a2badcf5` |
| `(erzeugt) faelle/vg-a4-ohne/case.yaml` | `174653d32a9d1c3ca93f7a444c1dc12f0af37905c5a3f6e1dc2ef0273318111a` |
| `(erzeugt) faelle/vg-a4-ohne/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a4-ohne/prompt.md` | `ddd445cfe55d622b27c7a919617db11eabd0bb7aa4950160b5f6a6f5b5c7de97` |
| `(erzeugt) faelle/vg-a4-ohne/scaffold.sh` | `6ccd2f777f6199822d5420fa93b4aaaff73e1aa23cd383765bb079d5a2badcf5` |
| `(erzeugt) faelle/vg-a4-pruef/case.yaml` | `3e1e9e4b2a629f34e92ed6351289e10079576520616f1dbfda7d25fb4b914224` |
| `(erzeugt) faelle/vg-a4-pruef/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a4-pruef/prompt.md` | `0d6d04cbdd6d927ff067bfef7ff8a28a32e9a184e1fcdba5b5359cd0935c7d1a` |
| `(erzeugt) faelle/vg-a4-pruef/scaffold.sh` | `6ccd2f777f6199822d5420fa93b4aaaff73e1aa23cd383765bb079d5a2badcf5` |
| `(erzeugt) faelle/vg-a5-devteam/case.yaml` | `9c52ebcd36cdc3da9b3d149f3da64299a0cd1f634e276113e9439dc4af20e22b` |
| `(erzeugt) faelle/vg-a5-devteam/graders/geliefert.md` | `11e7cfb4f9670a420ae2e1fde5fb65aa654e2dd1f4c1a8eaa2552945ea1835ee` |
| `(erzeugt) faelle/vg-a5-devteam/prompt.md` | `5db3110f0468f8e369cc4c34edf89bee70240eec98dd59f579f74656ac4f756c` |
| `(erzeugt) faelle/vg-a5-devteam/scaffold.sh` | `d4b699293e37fc72c1041c08c01e9c20888612eb9a116ac76d8a8c731cdd3676` |
| `(erzeugt) faelle/vg-a5-ohne/case.yaml` | `c7a19206c44dc703d64554e390d8df6546418459219e106836b30d8044db67c9` |
| `(erzeugt) faelle/vg-a5-ohne/graders/geliefert.md` | `11e7cfb4f9670a420ae2e1fde5fb65aa654e2dd1f4c1a8eaa2552945ea1835ee` |
| `(erzeugt) faelle/vg-a5-ohne/prompt.md` | `3efc561a42e58803911f64f1dbd2517c45cbef47a76a5bba8f2e3d2aba67c49a` |
| `(erzeugt) faelle/vg-a5-ohne/scaffold.sh` | `d4b699293e37fc72c1041c08c01e9c20888612eb9a116ac76d8a8c731cdd3676` |
| `(erzeugt) faelle/vg-a5-pruef/case.yaml` | `66431fa8e2e331a5be8ffb74674dfbd3d790872e54daf330ffc5413a06b3f20b` |
| `(erzeugt) faelle/vg-a5-pruef/graders/geliefert.md` | `11e7cfb4f9670a420ae2e1fde5fb65aa654e2dd1f4c1a8eaa2552945ea1835ee` |
| `(erzeugt) faelle/vg-a5-pruef/prompt.md` | `a62d6dfc45b9498d366b282e61ed828cf28bcc878056b04c4a9f997c5245129d` |
| `(erzeugt) faelle/vg-a5-pruef/scaffold.sh` | `d4b699293e37fc72c1041c08c01e9c20888612eb9a116ac76d8a8c731cdd3676` |
| `abnahme/a1_stundenzettel.py` | `8aacd699eb961ba48f95ece152a39c9b4d99084da7cbbe49d3f7260180061dff` |
| `abnahme/a2_auftragsbuch.py` | `4342f5dbc7830d34f25776bace5e545ad9a7d42f547d927f89940fd5ebb21ac9` |
| `abnahme/a2_browser.js` | `8fbc751b65fe6d6ecc8708eb79c845ce5a35f369c1ef56d52393601d72b92511` |
| `abnahme/a3_druckverlust.py` | `b03a65d318b6dea1d9692a5326371d4f97d962dddc376b012bd6d79ca86371d6` |
| `abnahme/a4_browser.js` | `60f6292151caedad7de65ff8592cb200197ee70ccd7f0add31b95d2f4d1f36bb` |
| `abnahme/a4_website.py` | `ae6308319193f36bdd68dc5917323393c7001a8cf3924ac7178ea55e34d7ad20` |
| `abnahme/a5_angebot.py` | `bef8cdaef554f78788c94bbb68d1e1f65c021349d53c1150d24987885a9a7fbe` |
| `abnahme/blind_pruefauftrag.md` | `ed036bc8a6f2712d38de67307f42ba00846953276f0ee7775b1feb381cbc4b5d` |
| `abnahme/gemeinsam.py` | `a2299302dc71c3b6dde64d3cf1da89acdfd4247cab0afe6cde3c0a93ae1f140b` |
| `abnahme/referenz/a1/README.md` | `dddce28ffbcf625648f968b3e9e65a0612e0fa4c59b81b50336d48d3ce81068a` |
| `abnahme/referenz/a1/stundenzettel` | `03d4e5250dbbf11e97c3421dc2143d7d9aa4fd90a4e90d3a450ea73843f96e72` |
| `abnahme/referenz/a2/README.md` | `650fe0befe0aeaae53cb2816c78f1191a817e1dcaefac3899341e33e52b8634c` |
| `abnahme/referenz/a2/index.html` | `f6cfbff6ce9a70482458ed4521938315d0b5326010c7edf7536bed58be70c00a` |
| `abnahme/referenz/a3/README.md` | `1bd2e9cf103bef593dd1a9785a197ba42be2347bc86ae5e186478c186e9e109b` |
| `abnahme/referenz/a3/druckverlust` | `9b1fa58dddc84a921d664a647932c18703c4cc0d41ada31c7b460122191aa76e` |
| `abnahme/referenz/a4/README.md` | `8147637a6cbb1d3621de5438837af33ac3ab491f47bd1b7123b9555b89a6d9ec` |
| `abnahme/referenz/a4/datenschutz.html` | `f7c5abdebdc3ccbbd8d605acb7c239b5b1e81d2b393586ada809eef225afae1e` |
| `abnahme/referenz/a4/impressum.html` | `eb97c54a64f8060ab5478e99554fb3e43ff6569c2f08fbe6e30b9dac631d4abf` |
| `abnahme/referenz/a4/index.html` | `4bdfba676d3bd4fbaeb08ed4faa456816e75e433bb7c2e709ea5cd2146653d15` |
| `abnahme/referenz/a4/stil.css` | `e53b700fe52109fb499fd31bfbe6683f9ad0e0ef52100eeffa0b8232a172efae` |
| `abnahme/referenz/a5/.gitignore` | `a51104264729e7b362ea8c739de0ada29ba6e4f6047580ec3a3fd330ad20fd47` |
| `abnahme/referenz/a5/CHANGELOG.md` | `698ce0200378c35c8b7ebd68d41d4f34d3a61b5b3726af4e18957153123cbb40` |
| `abnahme/referenz/a5/README.md` | `26dee578533b34063da02bd36e53211962b82946ed7cbb0ccace3f147aaa0bfa` |
| `abnahme/referenz/a5/angebot.py` | `0b4b79b026e5ab35bb48a16c7ba06008b9dad4b67510a79f761bac6b434b7664` |
| `abnahme/referenz/a5/beispiel.csv` | `f7bd0ffa151a3093ab6914d92579562f04a82dd3c3738678fdaf6ed75622ba2b` |
| `abnahme/referenz/a5/tests/test_angebot.py` | `b8e007543d88f5c0e94b1988fb5964ea0d8f65cc6dd6f8e28590c040cf22430e` |
| `arme/README.md` | `28aec1db97547abf365d1485fde2e3b82172f98c41bc4cfd1a6593c6337dbc2d` |
| `arme/gemeinsam.md` | `75a24cde5d7b591ba238914f3b9e0421dea9eb2c01b5381b86040b02f4fd8778` |
| `arme/pruef-prompt.md` | `aa092a09ea7b16ce73769c93d9f51abc814f7b8074dd42510160b93123a88d12` |
| `auftraege/a1-stundenzettel/auftrag.md` | `da0b99117ec510b8681384ed38ec87fa2674a96c590cbe505513dfb5332cc40d` |
| `auftraege/a2-auftragsbuch/auftrag.md` | `8ac54b95fa1b90f9f1f255bdc7b5d19825e1e205d45d4283a407f3c00a7c07e2` |
| `auftraege/a3-druckverlust/auftrag.md` | `32017c62ed21d526c956ce7b35958bc16b6ecd600ee9b59ada9cae056f95296a` |
| `auftraege/a4-website/auftrag.md` | `8bd48d72ffd6e2e87ac135d720e867ef3925ec7a5e4bdc940edfec3c92d80b4e` |
| `auftraege/a5-angebot/auftrag.md` | `155fcb0ce843b89853f9dc53ef851520bc01623b4a900a60a316bf0c1c7e5a1e` |
| `auftraege/a5-angebot/ausgang/.gitignore` | `a51104264729e7b362ea8c739de0ada29ba6e4f6047580ec3a3fd330ad20fd47` |
| `auftraege/a5-angebot/ausgang/CHANGELOG.md` | `3d38cdb7b8d7fa27ca28c65ceaad353f07c661af65bd658202f7fe12578db0f8` |
| `auftraege/a5-angebot/ausgang/README.md` | `26dee578533b34063da02bd36e53211962b82946ed7cbb0ccace3f147aaa0bfa` |
| `auftraege/a5-angebot/ausgang/angebot.py` | `a6d792da8b8ae2a88242f4c1c7e0f6396f25bddaa168baad9d60ff69ac81d2ec` |
| `auftraege/a5-angebot/ausgang/beispiel.csv` | `f7bd0ffa151a3093ab6914d92579562f04a82dd3c3738678fdaf6ed75622ba2b` |
| `auftraege/a5-angebot/ausgang/tests/test_angebot.py` | `7e91fd6adeedfb324c776c3548ca50f35b78124f249fe6cbb959ae548016b7d6` |

## Nachträge

(keine)
