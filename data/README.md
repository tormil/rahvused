# Elamute hoonealused (data/elamud.ndjson.gz)

Eesti olemasolevad hooned, millel on vähemalt üks eluotstarve (EHR kasutamise otstarbe kood algab 11-ga), koos hoonealuse kujuga.

## Allikas

- Maa- ja Ruumiamet, ETAK tuletiskiht „ETAK hooned rikastatud ehitisregistri tärkandmetega“ (GPKG), https://geoportaal.maaruum.ee/index.php?lang_id=1&plugin_act=otsing&andmetyyp=ETAK&dl=1&f=tuletiskihid-etak_ehr_hooned_gpkg.zip&page_id=609
- Allalaadimisleht: https://geoportaal.maaruum.ee/est/ruumiandmed/eesti-topograafia-andmekogu/laadi-etak-andmed-alla-p609.html
- Alla laaditud 2026-12-07. Litsents: Maa- ja Ruumiameti avaandmete litsents (viide: „Maa- ja Ruumiamet 2026“).

## Valik

- `seisund = 'Olemas'` (kavandatavad, püstitamisel, lammutamisel ja lammutatud hooned välja jäetud).
- Peamine otstarve või ükskõik milline otstarve (`kaos_kood`, semikooloniga eraldatud) algab `11`-ga.
- Eluruumide arvu väli selles kihis puudub, seega seda tingimust ei kasutatud.

## Väljad (üks JSON-objekt rea kohta)

| väli | sisu |
|---|---|
| `k` | EHR kood (`ehr_gid`) |
| `o` | peamine kasutamise otstarve (`kaos_kood_peamine`) |
| `f` | maapealsete korruste arv (`max_korruste_arv`), võib olla `null` |
| `r` | eluotstarvete osa hoone kõigist otstarvetest (11-algusega koodide arv / kõigi koodide arv, 0–1) |
| `p` | hoonealuse välisrõngas, L-EST97 (EPSG:3301), täismeetrites, lihtsustatud 1 m tolerantsiga, sulgemispunktita; väga väikestel hoonetel üks punkt (tsentroid) |

## Kogused

- Hooneid (ridu): **265974**, erinevaid EHR koode: 265974
- Peamine otstarve eluhoone (11…): 264341
- Peamine otstarve muu, kuid lisaotstarve eluhoone: 1633

### Peamise otstarbe järgi

| kood | nimetus | hooneid |
|---|---|---|
| 11101 | Üksikelamu | 190584 |
| 11102 | Ridaelamu või kaksikelamu sektsioon (juhul kui on oma katus ja sissepääs maapinnalt) | 2242 |
| 11103 | Suvila, aiamaja | 38657 |
| 11211 | Kaksikelamu | 43 |
| 11212 | Kahe korteriga elamu | 4395 |
| 11221 | Ridaelamu | 1949 |
| 11222 | Muu kolme või enama korteriga elamu | 25682 |
| 11311 | Päevakeskus | 49 |
| 11312 | Tugikodu | 36 |
| 11313 | Varjupaik | 11 |
| 11314 | Lastekodu | 90 |
| 11315 | Noortekodu | 3 |
| 11316 | Üldhooldekodu | 200 |
| 11317 | Koolkodu | 14 |
| 11318 | Sotsiaalse rehabilitatsiooni keskus | 22 |
| 11319 | Erihooldekodu | 192 |
| 11321 | Ühiselamu üliõpilastele või õpilastele | 132 |
| 11322 | Ühiselamu teistele sotsiaalsetele gruppidele | 40 |
| 12111 | Hotell, motell, külalistemaja | 37 |
| 12114 | Sanatooriumi majutushoone, pansionaat, mis ei kuulu haiglate ja muude ravihoonete gruppi | 2 |
| 12121 | Puhkeküla või puhkelaagri majutushoone | 4 |
| 12122 | Puhkemaja | 4 |
| 12123 | Hostel | 7 |
| 12129 | Muu lühiajalise majutuse hoone | 24 |
| 12131 | Restoran | 16 |
| 12132 | Kohvik, baar või söökla | 45 |
| 12133 | Kiirtoitlustushoone | 1 |
| 12139 | Muu toitlustushoone | 9 |
| 12201 | Büroohoone | 201 |
| 12206 | Postimaja, sidejaoskond või postkontor | 1 |
| 12209 | Muu büroo- või administratiivhoone | 2 |
| 12311 | Kaubandushoone | 83 |
| 12312 | Kauplus, mis ei ole toidukauplus | 4 |
| 12313 | Apteek | 1 |
| 12317 | Oksjoni-, turu- või näitusehall | 2 |
| 12319 | Muu kaubandushoone | 159 |
| 12322 | Muu hulgiladu | 2 |
| 12331 | Ilu- ja isikuteenuste  hoone | 7 |
| 12332 | Sõidukite teeninduse hoone | 8 |
| 12339 | Muu teenindushoone | 37 |
| 12419 | Muu terminalihoone | 55 |
| 12429 | Muu sidehoone, nagu näiteks taksofoni kabiin | 1 |
| 12431 | Garaaž | 14 |
| 12432 | Parkimismaja | 6 |
| 12439 | Muu garaaž | 2 |
| 12512 | Energeetikatööstuse hoone | 1 |
| 12514 | Toiduainetetööstuse hoone | 9 |
| 12516 | Kergetööstuse hoone | 1 |
| 12517 | Puidutööstuse hoone | 7 |
| 12518 | Masina- ja seadmetööstuse hoone | 1 |
| 12519 | Muu tööstushoone | 33 |
| 12521 | Toiduainete laohoone | 4 |
| 12525 | Külmhoone | 1 |
| 12529 | Muu laohoone | 29 |
| 12611 | Teater, kino, kontserdi- ja universaalsaalide hoone | 4 |
| 12615 | Klubi, rahvamaja | 29 |
| 12619 | Muu meelelahutushoone | 10 |
| 12621 | Muuseum, kunstigalerii | 5 |
| 12623 | Raamatukogu | 14 |
| 12625 | Teaduskeskus | 1 |
| 12631 | Koolieelne lasteasutus (lastesõim, -aed, päevakodu, lasteaed-algkool) | 14 |
| 12632 | Põhikooli või gümnaasiumi õppehoone | 30 |
| 12633 | Kutseõppeasutuse õppehoone | 9 |
| 12634 | Ülikooli, rakenduskõrgkooli õppehoone | 2 |
| 12636 | Huvialakooli õppehoone | 2 |
| 12637 | Täiendus- või ümberõppeasutuse hoone | 2 |
| 12639 | Muu haridus- või teadushoone | 15 |
| 12641 | Haigla | 9 |
| 12644 | Ambulatoorse arstiabi osutamise hoone | 22 |
| 12645 | Sanatoorium, spaa | 3 |
| 12646 | Veterinaarkliinik | 5 |
| 12649 | Muu tervishoiuhoone | 3 |
| 12655 | Maneež | 3 |
| 12659 | Muu spordihoone | 8 |
| 12711 | Loomakasvatushoone, sealhulgas karuslooma- või linnukasvatus | 36 |
| 12714 | Teraviljakuivati | 6 |
| 12715 | Loomasööda hoidla | 3 |
| 12716 | Põllumajandusmasinate remonditöökoda või hoiukuur | 4 |
| 12718 | Mineraalväetiste või taimekaitsevahendite hoidla | 1 |
| 12719 | Muu põllu-, metsa-, jahi- või kalamajandushoone | 29 |
| 12721 | Kirik, katedraal, mošee, sünagoog, palvemaja või kabel | 30 |
| 12731 | Ajalooline või kaitse all olev  hoone | 4 |
| 12743 | Päästeteenistuse hoone | 2 |
| 12744 | Elamu, kooli vms abihoone | 494 |
| 12749 | Muu erihoone | 14 |

## Märkused

- Sisaldab ka suvilaid ja aiamaju (11103), kus alalisi elanikke enamasti pole. Täppide paigutamisel võiks need välja jätta või väiksema kaaluga arvestada.
- Ligikaudu 415 000 ETAK hoonet pole ehitisregistriga seotud (seisund ja otstarve puuduvad); need on välja jäetud, nende hulgas võib olla ka vanemaid elamuid.
- Ühel hoonel on üks hoonealune; mitmeosalise kuju korral on iga osa eraldi real sama `k`-ga.

# Mitteelamute hoonealused (data/mitteelamud.ndjson.gz)

Sama allikas. Valik: EHR-iga seotud (`ehr_gid` olemas), `seisund = 'Olemas'`, ühelgi otstarbel pole 11-algusega koodi ja hoonealune on vähemalt 15 m².

Väljad: `k` EHR kood, `o` peamine otstarve (`kaos_kood_peamine`), `p` välisrõngas nagu elamute failis.

- Hooneid (ridu): **192269**, erinevaid EHR koode: 192269
- Alla 15 m² tõttu välja jäetud: 1017
- Suurim rühm on 12744 (elamu, kooli vms abihoone: kuurid, saunad, laudad), mis ei ole tööstus ega kaubandus.

| kood | nimetus | hooneid |
|---|---|---|
| 12744 | Elamu, kooli vms abihoone | 136572 |
| 12419 | Muu terminalihoone | 5749 |
| 12529 | Muu laohoone | 5088 |
| 12711 | Loomakasvatushoone, sealhulgas karuslooma- või linnukasvatus | 4068 |
| 12431 | Garaaž | 3913 |
| 12519 | Muu tööstushoone | 3670 |
| 12201 | Büroohoone | 3334 |
| 12749 | Muu erihoone | 2469 |
| 12719 | Muu põllu-, metsa-, jahi- või kalamajandushoone | 1982 |
| 12746 | Kaevumaja | 1799 |
| 12319 | Muu kaubandushoone | 1692 |
| 12512 | Energeetikatööstuse hoone | 1116 |
| None | None | 1047 |
| 12745 | Katlamaja, boilerjaam | 959 |
| 12311 | Kaubandushoone | 947 |
| 12714 | Teraviljakuivati | 903 |
| 12716 | Põllumajandusmasinate remonditöökoda või hoiukuur | 869 |
| 12111 | Hotell, motell, külalistemaja | 818 |
| 12517 | Puidutööstuse hoone | 806 |
| 12718 | Mineraalväetiste või taimekaitsevahendite hoidla | 798 |
| 12129 | Muu lühiajalise majutuse hoone | 779 |
| 12339 | Muu teenindushoone | 756 |
| 12721 | Kirik, katedraal, mošee, sünagoog, palvemaja või kabel | 739 |
| 12632 | Põhikooli või gümnaasiumi õppehoone | 702 |
| 12631 | Lastehoiu, lasteaia, lasteaed-algkooli õppehoone | 660 |
| 12615 | Klubi, rahvamaja | 652 |
| 12332 | Sõidukite teeninduse hoone | 646 |
| 12521 | Toiduainete laohoone | 509 |
| 12715 | Loomasööda hoidla | 504 |
| 12121 | Puhkeküla või puhkelaagri majutushoone | 489 |
| 12132 | Kohvik, baar või söökla | 477 |
| 12639 | Muu haridus- või teadushoone | 367 |
| 12439 | Muu garaaž | 366 |
| 12659 | Muu spordihoone | 323 |
| 12331 | Ilu- ja isikuteenuste  hoone | 310 |
| 12139 | Muu toitlustushoone | 298 |
| 12621 | Muuseum, kunstigalerii | 277 |
| 12514 | Toiduainetetööstuse hoone | 264 |
| 12122 | Puhkemaja | 251 |
| 12619 | Muu meelelahutushoone | 250 |
| 12747 | Veepuhastusjaama hoone | 242 |
| 12741 | Reoveepuhasti hoone | 234 |
| 12515 | Ehitusmaterjalide ja -toodete tööstuse hoone | 223 |
| 12651 | Spordihall, võimla | 209 |
| 12731 | Ajalooline või kaitse all olev  hoone | 192 |
| 12114 | Sanatooriumi majutushoone, pansionaat, mis ei kuulu haiglate ja muude ravihoonete gruppi | 179 |
| 12644 | Ambulatoorse arstiabi osutamise hoone | 178 |
| 12743 | Päästeteenistuse hoone | 165 |
| 12518 | Masina- ja seadmetööstuse hoone | 158 |
| 12429 | Muu sidehoone, nagu näiteks taksofoni kabiin | 136 |
| 12131 | Restoran | 123 |
| 12748 | Jäätmekäitluse hoone | 117 |
| 12322 | Muu hulgiladu | 114 |
| 12623 | Raamatukogu | 105 |
| 12633 | Kutseõppeasutuse õppehoone | 102 |
| 12641 | Haigla | 102 |
| 12525 | Külmhoone | 99 |
| 12649 | Muu tervishoiuhoone | 96 |
| 12314 | Kiosk | 94 |
| 12516 | Kergetööstuse hoone | 88 |
| 12416 | Sadamahoone | 78 |
| 12523 | Vedelkütuse-, küttegaasi- jm terminali hoidlahoone | 75 |
| 12123 | Hostel | 71 |
| 12611 | Teater, kino, kontserdi- ja universaalsaalide hoone | 67 |
| 12634 | Ülikooli, rakenduskõrgkooli õppehoone | 65 |
| 12316 | Bensiinijaama hoone | 63 |
| 12742 | Karistusasutuse hoone | 54 |
| 12432 | Parkimismaja | 49 |
| 12655 | Maneež | 49 |
| 12513 | Keemiatööstuse hoone | 45 |
| 12636 | Huvialakooli õppehoone | 41 |
| 12317 | Oksjoni-, turu- või näitusehall | 35 |
| 12415 | Bussijaama hoone | 35 |
| 12635 | Teadus- ja metoodikaasutuse hoone | 35 |
| 12645 | Sanatoorium, spaa | 31 |
| 12646 | Veterinaarkliinik | 30 |
| 12421 | Raadio-, televisiooni saate- või võimenduskeskuse hoone | 27 |
| 12624 | Arhiiv | 21 |
| 12321 | Toiduainete hulgiladu | 20 |
| 12656 | Lasketiiru hoone | 20 |
| 12732 | Muinsuskaitse all olev vare | 18 |
| 12511 | Maavarade kaevandamise ja töötlemise hoone | 17 |
| 12653 | Siseujula | 17 |
| 12422 | Telekommunikatsioonivõrgu hoone | 15 |
| 12413 | Raudteejaama hoone | 13 |
| 12723 | Krematoorium | 13 |
| 12618 | Loomaaia või botaanikaaia hoone | 12 |
| 12614 | Tantsusaal, diskoteek, kasiino (kehtetu alates 27.05.2008) | 11 |
| 12637 | Täiendus- või ümberõppeasutuse hoone | 11 |
| 12411 | Lennujaama hoone | 7 |
| 12522 | Konteinerite terminali hoone | 7 |
| 12616 | Tantsusaal, diskoteek, ööklubi | 7 |
| 12209 | Muu büroo- või administratiivhoone | 6 |
| 12203 | Administratiivhoone | 4 |
| 12654 | Jäähall | 4 |
| 12713 | Puuvilja-, marja- või teraviljahoidla | 4 |
| 12717 | Metsa-, jahi- või kalamajandushoone | 4 |
| 12617 | Kasiino | 3 |
| 12113 | Külalistemaja | 2 |
| 12133 | Kiirtoitlustushoone | 1 |
| 12206 | Postimaja, sidejaoskond või postkontor | 1 |
| 12312 | Kauplus, mis ei ole toidukauplus | 1 |
| 12414 | Raudtee infrastruktuuri hoone | 1 |
| 12500 | Tööstus- ja laohooned | 1 |
| 12613 | Kontserdi- ja universaalsaalide hoone | 1 |
| 12625 | Teaduskeskus | 1 |
| 12712 | Kartuli-, köögivilja- või söödajuurviljahoidla | 1 |
| 24121 | Lõbustus- ja puhkepargirajatis | 1 |
