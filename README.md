# Rahvuste paiknemine Eestis

Interaktiivne punktikaart, kus iga täpp on üks Eesti elanik ja asub mõnes tema 1×1 km ruudus olevas elumajas. Värv näitab rahvust: eestlased sinised, venelased punased, muud rahvused rohelised, teadmata lilla.

See on taaslooming 2015. aastal Statistikaameti blogis stat24 ilmunud kaardist [„Rahvuste paiknemine Eestis“](https://www.stat24.ee/2015/10/rahvuste-paiknemine-eestis/), mille interaktiivne leht enam ei tööta.

## Kuidas kaart on tehtud

- **Rahvaarv ruudus:** 2021. aasta rahvaloenduse 1×1 km ruudustik (Statistikaamet). Alla 4 elanikuga ruutudes on 2 täppi.
- **Rahvus ruudus:** eestlaste osa asula järgi (andmed.stat.ee RL21004); venelased, muud ja teadmata linnaosa, linna või valla järgi (RL21429). Ruudu tasemel on jaotus hinnang.
- **Täpi asukoht:** juhuslik koht mõnes samas ruudus asuvas elu- või ühiskondlikus hoones, kaaluga pind × korruste arv. Hooned: Maa- ja Ruumiamet, ETAK.
- **2026 hinnang:** ruudu rahvaarv muutub omavalitsuse rahvaarvu muutuse järgi 2022–2026 (RV0240), rahvuste osakaalud maakonna, Tallinna või Tartu muutuse järgi (RV0222U).
- **Aluskaart:** ETAK (teed, tänavad, veekogud) ja Statistikaameti maakonnapiirid.

## Failid

| Fail | Sisu |
|---|---|
| `index.html` | kogu leht ja kaardi joonistamine (Canvas, ilma välisteekideta) |
| `cells.json` | asustatud 1 km ruudud: `[E_km, N_km, rahvaarv, eestlased, venelased, muud, teadmata, asula_indeks]` (L-EST97) |
| `meta.json` | asulad, omavalitsused ja 2026. aasta koefitsiendid |
| `dots.png` | 1,33 miljonit täppi, 3 baiti täpi kohta RGB pikslitena (11 bitti x, 11 bitti y ruudu sees, 2 bitti rahvus) |
| `basemap.json` | aluskaart L-EST97 koordinaatides, joonte punktid delta-kodeeritult |

## Allikad

Statistikaamet (andmed.stat.ee, rahvaloenduse ruutandmed), Maa- ja Ruumiamet (ETAK). Algne idee ja kujundus: stat24.ee, 2015.
