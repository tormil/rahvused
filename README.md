# Rahvuste paiknemine Eestis

Interaktiivne punktikaart, kus iga täpp on üks Eesti alaline elanik oma 1×1 km elukoharuudu elumajas. Taaslooming 2015. aastal Statistikaameti blogis stat24 ilmunud kaardist [„Rahvuste paiknemine Eestis“](https://www.stat24.ee/2015/10/rahvuste-paiknemine-eestis/) 2021. aasta rahvaloenduse (31.12.2021) ja 1.01.2026 seisuga.

## Metoodika lühidalt

- **Üldkogum:** Eesti alalised elanikud (residentsusindeks, kõik vanused, 0+): **1 331 824** (31.12.2021) ja **1 360 745** (1.01.2026). Hõlmab ka tähtajalise elamisloaga, EL-i elamisõigusega ning rahvusvahelise või ajutise kaitse all olevaid püsielanikke. Puuduvate tunnustega isikuid välja ei filtreerita: elukoht on paiknemisindeksiga määratud kõigile, puuduv rahvus on eraldi rühmas *rahvus teadmata* (6 711 / 5 398).
- **Rahvaarv ruudus:** Statistikaameti 1×1 km ruutkaardid (31.12.2021 ja 1.01.2026). 2021. aasta „−4“ ruutudes (1–3 elanikku, 6 450 ruutu) on 1–3 täppi; 2026. aasta ruutkaardil on alla 3 elanikuga ruudud koondatud lähimasse sama omavalitsuse asustatud ruutu.
- **Rahvus ruudus:** piiriruudud on jaotatud elamute tegeliku asukoha järgi (Maa- ja Ruumiameti EHAK, sh Tallinna ja Kohtla-Järve linnaosad) ning kalibreeritud 2D-IPF-iga asula (RL21004), linnaosa ja omavalitsuse (RL21429, RV068) ning maakonna, Tallinna ja Tartu (RV0222U) ametlikele summadele.
- **Täppide asukoht:** ainult ehitisregistri eluotstarbega hoonetes (ETAK + EHR `11…`, kaal pind × korrused; suvilad vähendatud kaaluga), mitte äri- ega kõrvalhoonetes.

## Failid

| Fail | Sisu |
|---|---|
| `index.html` | leht ja kaardi renderdus (Canvas, välisteekideta) |
| `cells.json` | 1 km ruudud (L-EST97): `[E, N, raw21, est21, rus21, muud21, unk21, asula_idx, ukr21, bel21, fin21, est26, rus26, ukr26, bel26, fin26, oth26, unk26]` |
| `meta.json` | EHAK asulad/linnaosad ja omavalitsuste koondsummad (2021 ja 2026) |
| `dots.png`, `dots26.png` | täppide koordinaadid ja rahvuskoodid (3 baiti täpi kohta RGB pikslitena) |
| `basemap.json` | ETAK teed, tänavad, veekogud ja halduspiirid L-EST97 koordinaatides |
| `scripts/` | reprodutseeritav andmeehitus (`build.py`) ja täielik kontroll (`verify.py`) |
| `KONTROLL.md` | kontrolltabel ametlike Statistikaameti summade vastu |
