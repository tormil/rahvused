# Statistikaameti algandmed (data/stat)

Alla laaditud 2026-12-07/08 Statistikaameti PxWeb API-st (`https://andmed.stat.ee/api/v1/et/stat/<TABEL>`) ja stat.ee ruumiandmete lehelt. Toorvastused on muutmata kujul (json-stat2). Päringutes on valitud „Mehed ja naised“ ja RL21429-s „Vanuserühmad kokku“, kõik ülejäänud muutujad täies ulatuses.

| Fail | Tabel | Sisu |
|---|---|---|
| `RL21429.json` | RL21429 | Rahvastik rahvuse ja elukoha (haldusüksus) järgi, 31.12.2021. 245 elukohta (Eesti, NUTS-regioonid, asustuspiirkonnad, 15 maakonda, kõik KOV-id, Tallinna ja Kohtla-Järve linnaosad, linnad asustusüksusena) × 15 rahvust (kokku, eestlane, venelane, ukrainlane, valgevenelane, soomlane, lätlane, sakslane, leedulane, tatarlane, juut, poolakas, armeenlane, muud, teadmata). |
| `RL21428.json` | RL21428 | Rahvastik detailse rahvuse (214 kategooriat) ja asustuspiirkonna järgi, 31.12.2021. Riigi kogusummade kontrolliks. |
| `RV0222U.json` | RV0222U | Rahvastik rahvuse ja maakonna järgi, 1. jaanuar 2018–2026 (sh Tallinn, Tartu linn, „Maakond teadmata“). |
| `meta_*.json` | — | Tabelite metaandmed (muutujate koodid ja nimetused). |
| `rahvastik_1km_01012026.csv` | INSPIRE ruutkaart | Ametlik 1×1 km rahvastiku ruutkaart seisuga 1.1.2026 (EPSG:3301), https://stat.ee/sites/default/files/2026-06/2026_3301.zip. Ainult rahvaarv, sugu ja 3 vanuserühma, rahvust ei ole. Summa 1 360 745 = RV0222U kogusumma. |
| `metaandmed.md` | — | Definitsioonid ja lühitsitaadid allikaviidetega. |

## Riigi kogusummad rahvuse järgi

| Rahvus | RL21429 31.12.2021 | RV0222U 1.1.2022 | RV0222U 1.1.2026 |
|---|---:|---:|---:|
| Kokku | 1 331 824 | 1 331 796 | 1 360 745 |
| Eestlased | 919 711 | 919 693 | 932 603 |
| Venelased | 315 252 | 315 242 | 276 125 |
| Ukrainlased | 27 828 | 27 826 | 75 250 |
| Valgevenelased | 11 606 | 11 605 | 11 477 |
| Soomlased | 8 543 | 8 543 | 8 059 |
| Lätlased | 3 827 | 3 827 | 4 272 |
| Sakslased | 2 701 | 2 701 | 2 983 |
| Leedulased | 2 097 | 2 097 | 2 100 |
| Tatarlased | 1 938 | 1 938 | 2 148 |
| Juudid | 1 852 | 1 852 | 1 951 |
| Poolakad | 1 845 | 1 845 | 1 928 |
| Armeenlased | 1 666 | 1 666 | 1 889 |
| Muud (RL21429: ülejäänud; RV0222U: sh aserbaidžaanid 1 546 / 1 975) | 26 247 | 26 249 | 34 562 |
| Rahvus teadmata | 6 711 | 6 712 | 5 398 |

RV0222U „Muud“ rida on siin arvutatud: „Muud rahvused“ miinus eraldi näidatud rahvused (aserbaidžaanid jäävad „muude“ sisse, sest RL21429 neid eraldi ei näita).

Kontrollid:
- RL21429 15 maakonna summa = Kogu Eesti (1 331 824); eraldi „elukoht teadmata“ rida tabelis ei ole.
- RV0222U „Maakond teadmata“ on 2022 ja 2026 kõigis rahvustes 0; maakondade summa = Kogu Eesti.
- RL21428 (asustuspiirkonna tabel) annab „Rahvus teadmata“ 6 727, RL21429 annab 6 711. Muud kogusummad ühtivad. Erinevus (16) on tõenäoliselt konfidentsiaalsuse hajutamisest, ei ole kontrollitud.
- KOV-i tasemel rahvuse tabelit seisuga 1.1.2026 andmebaasis ei leidnud (otsitud kaustadest `rahvastik` ja `rahvaloendus`; RV0241 lõpeb 2017). Rahvuse jaotus 2026 on olemas ainult maakonniti + Tallinn + Tartu linn (RV0222U).

## 2021 ruutkaart haldusüksustega (`grid2021_ehak.csv`)

Allikas: Statistikaameti ArcGIS Online teenus `REL2000_2011_2021_GRID1000_EHAK`,
https://services9.arcgis.com/abFYITcoo97rbVgG/arcgis/rest/services/REL2000_2011_2021_GRID1000_EHAK/FeatureServer/0
(alla laaditud 2026-12-08, kõik atribuudid, ilma geomeetriata).

- 45 668 rida = 45 668 erinevat ruutu (`GRD_INSPIR`). **Üks rida ruudu kohta**: haldusüksuste piiri ületavad ruudud ei ole tükeldatud, iga ruut on omistatud ühele asustusüksusele (`AKOOD`/`ANIMI`), omavalitsusele (`OKOOD`/`ONIMI`) ja maakonnale (`MKOOD`/`MNIMI`).
- 20 914 ruudus on 2021 rahvaarv ≠ 0 (sama arv mis `cells.json`-is). 4 619 erinevat asustusüksust, 79 KOV-i, 15 maakonda.
- `TOTAL2000`, `TOTAL2011`, `TOTAL2021`: rahvaarv; `-4` tähendab 1–3 elanikku (2021: 6 450 sellist ruutu). Positiivsete väärtuste summa 2021: 1 319 686; loenduse kogusumma 1 331 824, seega 1–3 elanikuga ruutudes on kokku 12 138 inimest (keskmiselt 1,88 ruudu kohta).
- `MUUT00_21`, `MUUT11_21`: muutus inimestes; `PROT00_21`, `PROT11_21`: muutus protsentides.
- `TYYP`: asustusüksuse liik (EHAK), `LINNALISUS`: asustuspiirkond, väärtused L, M, V (L = linnaline; M ja V tähendus selles kihis kontrollimata, Statistikaameti tabelites kasutatakse mõlemat järjekorda).
- `Shape__Area`, `Shape__Length` on Web Mercatori (EPSG:3857) ühikutes, mitte tegelikud m²/m.
- Rahvust selles kihis ei ole.
