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
