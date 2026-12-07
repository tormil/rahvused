# Metaandmed: keda numbrid hõlmavad

Allikad:
- REL2021 metaandmed: https://stat.ee/et/metaandmed/30003/det
- Rahvastikustatistika metaandmed (RV-tabelid, sh RV0222U): https://stat.ee/et/metaandmed/30101/det
- Ruutkaardi kirjeldus: https://stat.ee/et/avasta-statistikat/ruumiandmed
- Konfidentsiaalsus: https://rahvaloendus.ee/et/loendus-2021/metoodika-ja-kvaliteet/valjundandmete-konfidentsiaalsuse-tagamine (ei ole läbi loetud)

## Rahvastik (2021 loendus ja 1.1.2026)

- Üldkogum on **Eesti alalised elanikud**, kõik vanused. REL2021: statistiline üldkogum on „Eesti alalised elanikud ning nendest moodustuvad perekonnad ja leibkonnad“. Vanusepiirangut rahvastiku tabelites ei ole (RL21429-s „Vanuserühmad kokku“, 0-aastased kaasa arvatud).
- Alaline elanik määratakse EL määruse 1260/2013 järgi: elanud alalises elukohas vähemalt 12 kuud või saabunud viimase 12 kuu jooksul kavatsusega jääda vähemalt aastaks. Praktikas otsustab **residentsusindeks** registriandmete põhjal (tõenäosus, et isik elab Eestis). Elamisloa liiki ega kodakondsust tingimusena ei ole.
- RV0222U (1.1.2026) kasutab sama metoodikat: rahvastikustatistika metaandmete järgi on isikute üldkogumi ja alalise elukoha metoodika „samad mis 2021. aasta registripõhises loenduses“. Vaatlusmoment 1. jaanuar kell 00.00.
- Ajutise kaitse saajad (ukrainlased) on sees niivõrd, kuivõrd residentsusindeks nad elanikuks loeb. Metaandmetes eraldi reeglit nende kohta ei leidnud.

## Elukoht ja teadmata elukoht

- 2021 loenduses ja alates 2022 rahvastikustatistikas on elukoht arvutatud **paiknemisindeksiga**: eluruum, millega isik ja tema pere on eelmise aasta jooksul kõige tugevamini seotud, registrite aadresside ja igapäevategevuste (kool, lasteaed, töökoht) asukohtade põhjal. Enne 2022 kasutati rahvastikuregistri elukohta.
- KOV-tabelites teadmata elukohaga isikuid eraldi ei näidata: RL21429 maakondade summa võrdub Kogu Eesti arvuga, RV0222U „Maakond teadmata“ on 2022 ja 2026 null. Seega on kõigile alalistele elanikele elukoht määratud. Metaandmetes on „elukoht teadmata“ mainitud ainult tunnuse „elukoht eelmise loenduse ajal“ juures.
- 1 km ruutkaart: väikesed väärtused hajutatakse. Alla kolme elanikuga ruutude elanikud viiakse lähimasse asustatud ruutu **samas omavalitsuses**. Ruutude rahvaarvude summa on tegelik Eesti rahvaarv. Soo- ja vanuserühmad on _cell key_ meetodiga mürastatud (alates 2025), mistõttu nende summa võib ruudu kogurahvaarvust erineda. Rahvust ruutkaardil ei ole.

## Rahvus ja „teadmata“

- Rahvus on „isiku kuuluvus rahvuste etnilisse gruppi tema **enesemääratluse** alusel. Lapse rahvuse määravad tema vanemad.“ Kui rahvastikuregistris puudub 0–17-aastase lapse rahvus, omistatakse talle ema rahvus.
- „Rahvus teadmata“ on alaliste elanike hulgas need, kelle rahvus pole registrites teada ja kellele seda ei saanud ema järgi omistada. Selle eraldi definitsiooni metaandmetes ei leidnud. Need inimesed on kogusummas sees (2021: 6 711, 2026: 5 398), neid ei filtreerita välja.
- RL21429-s on „teadmata“ kategooria ainult rahvusel. Vanuserühmal, sool ja elukohal sellist kategooriat ei ole, ehk need tunnused on kõigile alalistele elanikele määratud (või imputeeritud; imputeerimise reegleid ei ole siin kontrollitud).
