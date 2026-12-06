# Eingefroren: verdeckte Abnahme des großen Vergleichs

Eingefroren am **2026-12-05 13:31 UTC** (Repo-Stand vor dem Einfrieren: `6117a67`), **vor dem ersten Lauf**.
Ab hier ändert sich kein Prüfer, kein Auftrag, kein Ausgangsstand und kein Arm-Prompt mehr.
`python3 pilot-auswertung/vergleich.py pruefsummen` vergleicht die Dateien mit dieser Liste;
`vorbereiten`, `abnahme`, `blind` und `bericht` brechen bei einer Abweichung ab.

Wird trotzdem ein Fehler in einem Prüfer gefunden, bleibt die alte Wertung im Bericht stehen; eine
Korrektur kommt nur als zusätzliche, gekennzeichnete Spalte dazu (mit Datum und Grund hier unten).

| Datei (relativ zu `pilot-auswertung/vergleich/`) | SHA-256 |
|---|---|
| `(erzeugt) faelle/vg-a1-devteam/case.yaml` | `ae147d7796e1fe8b3256b2177f46429b160540188ea0eab5ce10d9722df8a492` |
| `(erzeugt) faelle/vg-a1-devteam/graders/geliefert.md` | `ad39180b2e8ad1ad13b44dead37728c52aec59615ae1f854bb62236cadf4d53d` |
| `(erzeugt) faelle/vg-a1-devteam/prompt.md` | `94ae9ce4627cd90dda3cc40909c3807658b124ad5a66d5241683b528b707f1be` |
| `(erzeugt) faelle/vg-a1-devteam/scaffold.sh` | `7e988cca43c7ad52fd349b32ba466927f6b337f8a80b66c7a21968e4ab6fbf1b` |
| `(erzeugt) faelle/vg-a1-ohne/case.yaml` | `79b24f7461052cd8d65603148d6c58ec7b6c84ad4e15ab99de1724110a286bb3` |
| `(erzeugt) faelle/vg-a1-ohne/graders/geliefert.md` | `ad39180b2e8ad1ad13b44dead37728c52aec59615ae1f854bb62236cadf4d53d` |
| `(erzeugt) faelle/vg-a1-ohne/prompt.md` | `7ed918490ed2d1acc0d9fbd2436164ea650b24ba1bd56391d3a9ef91aeaca617` |
| `(erzeugt) faelle/vg-a1-ohne/scaffold.sh` | `7e988cca43c7ad52fd349b32ba466927f6b337f8a80b66c7a21968e4ab6fbf1b` |
| `(erzeugt) faelle/vg-a1-pruef/case.yaml` | `e17ae93e455f96f76f5a83268d1badffd5f7fbc8a4b9850c2985e2487c7de635` |
| `(erzeugt) faelle/vg-a1-pruef/graders/geliefert.md` | `ad39180b2e8ad1ad13b44dead37728c52aec59615ae1f854bb62236cadf4d53d` |
| `(erzeugt) faelle/vg-a1-pruef/prompt.md` | `98d8b832dfd148ea5a9262d3cd6b22974a9d8f7eb6e3ab369155b86755f0e410` |
| `(erzeugt) faelle/vg-a1-pruef/scaffold.sh` | `7e988cca43c7ad52fd349b32ba466927f6b337f8a80b66c7a21968e4ab6fbf1b` |
| `(erzeugt) faelle/vg-a2-devteam/case.yaml` | `246dd791d4e434257d8030b5b351d53cfc33a92de2434f7228ee71fc74b55f0e` |
| `(erzeugt) faelle/vg-a2-devteam/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-devteam/prompt.md` | `5e1f43d7aaf21a738f114af503c1650d04883e9e7e371ea0cb2ef7294e8f9868` |
| `(erzeugt) faelle/vg-a2-devteam/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |
| `(erzeugt) faelle/vg-a2-ohne/case.yaml` | `1c1e21c7ef414a3e26a9d0f5ec50195507ae220f5bf98c41107bffde57508a35` |
| `(erzeugt) faelle/vg-a2-ohne/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-ohne/prompt.md` | `99f225a393e58c91af2e31d79703bb4aaa59199dc420c93f4abf71fa663399e5` |
| `(erzeugt) faelle/vg-a2-ohne/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |
| `(erzeugt) faelle/vg-a2-pruef/case.yaml` | `e8e0977eabf65ae8c0687fcfe0903273b5f3fa9a9ef6d94ff931c4ef873c1cb7` |
| `(erzeugt) faelle/vg-a2-pruef/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-pruef/prompt.md` | `79a2cf4f4dccfce702e6501213e7628ed64403b70ca6614c27d0e74d4e9960df` |
| `(erzeugt) faelle/vg-a2-pruef/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |
| `(erzeugt) faelle/vg-a3-devteam/case.yaml` | `d967409c20c6fe2d02c2c680b606b6820fc188fbefc82dda105c20fb244f1897` |
| `(erzeugt) faelle/vg-a3-devteam/graders/geliefert.md` | `a57bd945ff98f98e09d32232fcdfece2f06f24328eec28a786c09087658e3e99` |
| `(erzeugt) faelle/vg-a3-devteam/prompt.md` | `25a9ea41f01e9daf292c351bdf736e01491696fd6cf54a035e8cd24e37c2e41b` |
| `(erzeugt) faelle/vg-a3-devteam/scaffold.sh` | `571c55e2d8a4a461aadac60b0fe0296d04002a97f638e16cd44c4fa53985a3c6` |
| `(erzeugt) faelle/vg-a3-ohne/case.yaml` | `7cadf74f6a6d0d17fef929b664a6359e305e20cbe5e6ded7fafe9b411955dd35` |
| `(erzeugt) faelle/vg-a3-ohne/graders/geliefert.md` | `a57bd945ff98f98e09d32232fcdfece2f06f24328eec28a786c09087658e3e99` |
| `(erzeugt) faelle/vg-a3-ohne/prompt.md` | `00bb961d133b282a019d9879f531f6d7c1284550257105c5185aae9725a207e9` |
| `(erzeugt) faelle/vg-a3-ohne/scaffold.sh` | `571c55e2d8a4a461aadac60b0fe0296d04002a97f638e16cd44c4fa53985a3c6` |
| `(erzeugt) faelle/vg-a3-pruef/case.yaml` | `c1af68bd879cd64e32304bf7666cdfa81a032d9723ca4e45d3ecac5d02603079` |
| `(erzeugt) faelle/vg-a3-pruef/graders/geliefert.md` | `a57bd945ff98f98e09d32232fcdfece2f06f24328eec28a786c09087658e3e99` |
| `(erzeugt) faelle/vg-a3-pruef/prompt.md` | `d8d30e95820d3e5eabf45b3e303c6ae94f63910a756d1260c4015221142552eb` |
| `(erzeugt) faelle/vg-a3-pruef/scaffold.sh` | `571c55e2d8a4a461aadac60b0fe0296d04002a97f638e16cd44c4fa53985a3c6` |
| `(erzeugt) faelle/vg-a4-devteam/case.yaml` | `5e99ece964a735a873bd4e7401df2303204e0ec6dc006abca1b6cb7b4ea107fd` |
| `(erzeugt) faelle/vg-a4-devteam/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a4-devteam/prompt.md` | `b40d86a430769ff280f69eeeb2793624a88cc8bcb11525deae397bf3190a236d` |
| `(erzeugt) faelle/vg-a4-devteam/scaffold.sh` | `6ccd2f777f6199822d5420fa93b4aaaff73e1aa23cd383765bb079d5a2badcf5` |
| `(erzeugt) faelle/vg-a4-ohne/case.yaml` | `174653d32a9d1c3ca93f7a444c1dc12f0af37905c5a3f6e1dc2ef0273318111a` |
| `(erzeugt) faelle/vg-a4-ohne/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a4-ohne/prompt.md` | `159be06ca960691ffb78a336ebf996f85ab2e92bfb0b0b24c53ae53efb4d6ee7` |
| `(erzeugt) faelle/vg-a4-ohne/scaffold.sh` | `6ccd2f777f6199822d5420fa93b4aaaff73e1aa23cd383765bb079d5a2badcf5` |
| `(erzeugt) faelle/vg-a4-pruef/case.yaml` | `3e1e9e4b2a629f34e92ed6351289e10079576520616f1dbfda7d25fb4b914224` |
| `(erzeugt) faelle/vg-a4-pruef/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a4-pruef/prompt.md` | `1cd3328da92d16e4b5cd1e3397c770a30d96472c173766cbb21a61cdf57f2fe2` |
| `(erzeugt) faelle/vg-a4-pruef/scaffold.sh` | `6ccd2f777f6199822d5420fa93b4aaaff73e1aa23cd383765bb079d5a2badcf5` |
| `(erzeugt) faelle/vg-a5-devteam/case.yaml` | `9c52ebcd36cdc3da9b3d149f3da64299a0cd1f634e276113e9439dc4af20e22b` |
| `(erzeugt) faelle/vg-a5-devteam/graders/geliefert.md` | `11e7cfb4f9670a420ae2e1fde5fb65aa654e2dd1f4c1a8eaa2552945ea1835ee` |
| `(erzeugt) faelle/vg-a5-devteam/prompt.md` | `a36862df34652af50b3a3b59bfe548a936f4292aae8afa4c72b4f153be5e6f1a` |
| `(erzeugt) faelle/vg-a5-devteam/scaffold.sh` | `d4b699293e37fc72c1041c08c01e9c20888612eb9a116ac76d8a8c731cdd3676` |
| `(erzeugt) faelle/vg-a5-ohne/case.yaml` | `c7a19206c44dc703d64554e390d8df6546418459219e106836b30d8044db67c9` |
| `(erzeugt) faelle/vg-a5-ohne/graders/geliefert.md` | `11e7cfb4f9670a420ae2e1fde5fb65aa654e2dd1f4c1a8eaa2552945ea1835ee` |
| `(erzeugt) faelle/vg-a5-ohne/prompt.md` | `56b97c2db294f1943a33b0d5683d329bd92510b2e8b925581d893c741d96a925` |
| `(erzeugt) faelle/vg-a5-ohne/scaffold.sh` | `d4b699293e37fc72c1041c08c01e9c20888612eb9a116ac76d8a8c731cdd3676` |
| `(erzeugt) faelle/vg-a5-pruef/case.yaml` | `66431fa8e2e331a5be8ffb74674dfbd3d790872e54daf330ffc5413a06b3f20b` |
| `(erzeugt) faelle/vg-a5-pruef/graders/geliefert.md` | `11e7cfb4f9670a420ae2e1fde5fb65aa654e2dd1f4c1a8eaa2552945ea1835ee` |
| `(erzeugt) faelle/vg-a5-pruef/prompt.md` | `0a8e5a4336d81287a3a0b5bc1ea83c6fe2601bbbc0a8b6cfde2f65492f0327f0` |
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

- 05.12.2026: Grenzen vor dem ersten gültigen Lauf auf die Höchstwerte des Messwerkzeugs gesenkt (300 → 200 Züge, 90 → 60 min); kein Lauf hatte stattgefunden. Die erste Probe war ohne einen einzigen Lauf abgebrochen, weil claude plugin eval alle Fälle wegen dieser Werte als ungültig ablehnte. Danach neu eingefroren. Ein Lauf, der die 60 Minuten reißt, zählt als nicht bestanden.
- 05.12.2026: V1, nach dem Hauptvergleich: zwei zusätzliche Messfälle vg-a2-bedarf (wie vg-a2-devteam) und vg-a2-kunde (Aufruf `/dev-team:auftrag kunde …`), gleicher Auftragstext, gleicher Ausgangsstand, gleiche Grenzen und unveränderte Abnahme. Frage: lohnt sich die Besetzung kunde gegenüber bedarf (docs/VERSCHLANKEN.md, V1)? Vor dem ersten V1-Lauf eingetragen.

| Datei (V1, relativ zu `pilot-auswertung/vergleich/`) | SHA-256 |
|---|---|
| `(erzeugt) faelle/vg-a2-bedarf/case.yaml` | `8ecd58dfcf5a85a1c7cfca12bfcd5ecf069300deeff5d799ba8e93e0579cac31` |
| `(erzeugt) faelle/vg-a2-bedarf/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-bedarf/prompt.md` | `da847d29480154067ed973599e34510cc4cd5646c45b77aee4555c62348ad27a` |
| `(erzeugt) faelle/vg-a2-bedarf/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |
| `(erzeugt) faelle/vg-a2-kunde/case.yaml` | `a449359d2fd909d8121dd08addc5a1c82af55c05a88841095abe6ec5f2528b9d` |
| `(erzeugt) faelle/vg-a2-kunde/graders/geliefert.md` | `32ab799c61e9c768fc3fa608e137a272de7602d6ad8897cdf8e68a5aa59dc1f2` |
| `(erzeugt) faelle/vg-a2-kunde/prompt.md` | `f93ad7216f11b55c4940f7c3f514ef02524e8fb0126f40117003088e32e36002` |
| `(erzeugt) faelle/vg-a2-kunde/scaffold.sh` | `ea04543fc9fd7bd7044febcfb606190008c43d738e178d022271e217fdb55986` |

- 05.12.2026: V2, nach V1: neuer mittelgroßer Auftrag a6 (Vereinsverwaltung: Anmeldung mit Passwort, Rollen Vorstand/Mitglied, Beiträge je Jahr, CSV-Export, lokaler Python-Server) mit eigener verdeckter Abnahme (abnahme/a6_verein.py, abnahme/a6_browser.js, Referenz abnahme/referenz/a6) und drei Messfällen vg-a6-bedarf, vg-a6-kunde (Aufruf `/dev-team:auftrag kunde …`) und vg-a6-ohne (kein Plugin), gleicher Auftragstext, gleiche Grenzen. Entscheidungsregel vorher: kunde lohnt sich nur, wenn er weniger schwere Fehler oder mehr bestandene Läufe bringt als bedarf. Vor dem ersten V2-Lauf eingetragen; die Listen davor sind unverändert.

| Datei (V2, relativ zu `pilot-auswertung/vergleich/`) | SHA-256 |
|---|---|
| `(erzeugt) faelle/vg-a6-bedarf/case.yaml` | `b8b2b38e997a013cd53b2cf348bc19572a404fedb6bb77bfe3c0c49bae7e70d2` |
| `(erzeugt) faelle/vg-a6-bedarf/graders/geliefert.md` | `6778a91c3a9dbd56c76651772d81043f813ba4282530bfd1414f31e1be4e1ebc` |
| `(erzeugt) faelle/vg-a6-bedarf/prompt.md` | `bd149025bdd7439b1dc1825e2f522b5c4e864e0c8341bacabfc05cb080e0d942` |
| `(erzeugt) faelle/vg-a6-bedarf/scaffold.sh` | `3054e29c6e30967e1e75c886f0d93ac0a1206d57409fe815ec1e3c75bc5ce5e5` |
| `(erzeugt) faelle/vg-a6-kunde/case.yaml` | `f424ee7edb7d5d2ac4fac2340ce879e03316dc9fc74be22e98b14c4e8a7d8a11` |
| `(erzeugt) faelle/vg-a6-kunde/graders/geliefert.md` | `6778a91c3a9dbd56c76651772d81043f813ba4282530bfd1414f31e1be4e1ebc` |
| `(erzeugt) faelle/vg-a6-kunde/prompt.md` | `84200dddfa2f48684a2d5392b12be535530b3d99d25bd2152e2f59f03a95781f` |
| `(erzeugt) faelle/vg-a6-kunde/scaffold.sh` | `3054e29c6e30967e1e75c886f0d93ac0a1206d57409fe815ec1e3c75bc5ce5e5` |
| `(erzeugt) faelle/vg-a6-ohne/case.yaml` | `126450a8852bd5d40dda15e398ce95c869d92c7fcd38ef6fe3f59e5099f96873` |
| `(erzeugt) faelle/vg-a6-ohne/graders/geliefert.md` | `6778a91c3a9dbd56c76651772d81043f813ba4282530bfd1414f31e1be4e1ebc` |
| `(erzeugt) faelle/vg-a6-ohne/prompt.md` | `1672b1b71356d0d1c64bf00d8f51335d0d6468903b7c9ee3551f20bb94603c30` |
| `(erzeugt) faelle/vg-a6-ohne/scaffold.sh` | `3054e29c6e30967e1e75c886f0d93ac0a1206d57409fe815ec1e3c75bc5ce5e5` |
| `abnahme/a6_browser.js` | `2166141f5c76d6426ea62ff94ac88e197e48bb96c4defbbf30558296ab857595` |
| `abnahme/a6_verein.py` | `2f824bc9aa555bee1c2a3f1423c36b033971d4c2dc14894a2f3270784cdf7539` |
| `abnahme/referenz/a6/README.md` | `f430dbd9287e14a0bb669a9746460d1349c12610c31fa6d83ffac5a68baae587` |
| `abnahme/referenz/a6/index.html` | `efd2867f7f677788932f98e49116441a47eb3cfe2e1b29a09a2c030627263f6c` |
| `abnahme/referenz/a6/server.py` | `2438ef901ccd7a6db5c88749bb8fe47b1ac3f0d5eb23ccfc9b66834404383326` |
| `auftraege/a6-verein/auftrag.md` | `54865dce096304929c3395a60fe49a8c58a193f8fbfe52a4c040c62161a22f48` |
