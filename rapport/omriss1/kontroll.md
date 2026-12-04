# OMRISS 1 (PAG-1892): deling av omriss for 12 gatehus

Mekanismen: deler[] i husarket (datalag.husark_deler). Hovedkroppen = omrisset minus delene, med arkets hus.*. Del type hus (egen takkropp: takfot, mone, takform, knekk), mur (mur uten tak, h = takfot) eller bort (tegnes ikke). Delene tegnes som egne bygg <id>~<n> (del_av) på hovedkroppens fot og er ikke egne registerhus. Bare godkjente ark legges på. Delene står i omriss1-verktoy/deler/<id>.json og i arkene.

Arkene foto | modell og skråfoto | modell ligger lokalt i rapport/omriss1/ark/ (Street View og skråfoto committes ikke). Alle arkene er prøvebygd med ja=true i kopi (omriss1-bygg).

## Torvgt. 61 (Studio, hovedløpet)
- bnr-13414904 · delt ja · del 1 hus: lavt tilbygg mot SØ (pult, takfot 3,0, møne 4,0; DOM, skråfoto N/W) · forslag **true** · ark 1-k5a, 2-k3a, 3-skraa

## OMRISS 1 (PAG-1892), løp A — 19:41–20:10 (date), ca. 29 min for tre hus, lest om hverandre

- bnr-6247822 Voldgaten 12 · delt ja · 1 del: bort (alt > 8,6 m inn fra gatefasaden: bakbygget og fliken under nabotaket; kilde nordgavl 8,2–8,5, SEFRAK 14,0 × 8,4, DOM-profil) · hovedkropp 14,6 × 8,4–8,6, sal, takfot 8,0, møne 10,3 (mønet nå 4,3 m inn, DOM 4,4–5,3) · forslag **false**: kroken er borte (ark 2 skråfoto | modell), men eneste gatebilde (ark 1 v6h, 6 m, fov 110) klippes av nærplanet også med kameraet 3 m bak; trenger standpunkt ≥ 6 m · ark 1-v6h (BAK=3), 2-skraa · k3a/k5a/k7a treffer naboene, ikke levert · ikke_uttrykt: bakbygget ikke tegnet.
- bnr-193867928 Voldportgt. 75 · delt ja · hovedkropp = hovedbygningen mot Torsnesveien (hus.takform nå valm m/ ender: gavl i sør, valm mot Voldportgata, mone_langs gavl, møne 11,2 fra DOM), del 1 hus = sidebygningen langs Voldportgata (takfot 8,4, møne 10,0 DOM, sal med mone_langs_xy langs gata, gavl i SV) · forslag **true**: taket ses over fasaden i k5b/v5h som i fotoet, skråfoto S/W viser to kropper og valmen på hjørnet, fasadene som i rev5 · ark 1-k5b, 2-k4a, 3-v5h, 4-skraa · ikke_uttrykt: sidebygningens møne 4 m inn mot DOM 2,7–3 (skjevt møne kan ikke uttrykkes).
- bnr-193868207 Gamlebyen Hotell · delt ja · del 1 hus = lav fløy i østenden mot Rådhusgaten (vinkelrett snitt fra langsidas ende, 2,4–3,2 m bred; takfot 3,3, knekk d 0,8 z 5,0 anslått, møne 6,0) · kilde: skråfoto 02.05.2024 N (alle fem vinduene oppe på langsida, fløya på hjørnet), k4a, DOM · forslag **false**: fløya tegnes nå lav med mansard (ark 1 k4a), men takarken med vindu og takvinduet tegnes ikke (deler[] har ingen takarker), knekken er anslått, og veggen er gulere enn fotoets brungrå panel · ark 1-k4a, 2-v6h, 3-k6b, 4-skraa.
- Merk: første forsøk la fløya i vestenden (lave DOM-ruter 2,4–3,6 der); skråfotoet viste at den står i østenden. Det lave området i vest er ikke uttrykt.

## OMRISS 1 (PAG-1892), løp B: 19:41–20:05 (date), ca. 24 min for fire hus (lest om hverandre)

- **bnr-193868126 Smedjegt. 89** · delt ja · 1 del: type bort, stripa bak 6,1 m inn fra langsida (gavlen 6,1 som foto/SEFRAK 6,0; DOM tvers over B/prof_uv.py: takflaten v 0,3–7,2, mønet 3,8–4,0 inn) · forslag **false**: langsida fortsatt 10,9 mot ca. 9,3, men SV-enden deler vegg og hjørner med bnr-193868134, så den kan ikke kortes uten hull mot naboen; plankegjerdet i bakgården (k2b) mangler i modellen · ark 1-v1h, 2-v0h, 3-k2b, 4-skraa.
- **bnr-193867855 Torvgt. 67** · delt ja · 1 del: type mur, plankeporten u 7,4–10,1 på gavlen (3,1 m, [72,46,36]; DOM 2,9–3,5 over porten mot 4,6–6,8 over huset) · forslag **true**: gavl, port med åpen himmel over og langside stemmer i 2-k5a/1-v4h, skråfoto W viser porten likt · igjen i ikke_uttrykt: 13,2 mot 12,2 langs Torvgata (godtatt i rev6/rev7), takfargen lysere gråbrun i skråfotoet · ark 1-v4h, 2-k5a, 3-k6a, 4-skraa.
- **bnr-193868282 Rosinggården** · delt ja · 2 deler: type bort (stripa mot gården, huset 11,8 dypt: DOM 12,0, foto 11,7, SEFRAK 11,2) og type mur (teglmuren mot Kirkegata i kortveggens linje fra SV-hjørnet ca. 13 m til bnr-193868290, ortofoto; 3,0 m etter v6h, prøve 1 med 3,6 var for høy; [176,128,114]) · forslag **true**: k8a langside, k7b kortvegg og v6h mur stemmer · ikke tegnet: plankeporten og murkrona i muren (mur-del har ingen åpninger), inngangspartiet, gesimsene · ark 1-k8a, 2-v6h, 3-k7b, 4-skraa.
- **bnr-193868428 Kommisjonsgården** · delt ja · 1 del: type hus, sidefløya mot SØ (takfot 4,3, møne 6,8 fra DOM, saltak langs fløya etter ortofoto) i forlengelsen av hovedhusets gårdsvegg; hovedhuset = NV-armen 18,5 × 9,0 · forslag **false**: skråfoto 2024 viser bratt valmtak på hovedhuset, arket har takfot 7,2 (SV) og møne 8,0, så taket tegnes nesten flatt og lyst grått (DOM møne 8,2–8,5, takkant 5–6); plankegjerdet på muren i k6a står utenfor omrisset (mot Færgeportgata) og mangler; SØ-gavlen bare sett fra 65° · ark 1-k4a, 2-k6a, 3-v2h, 4-skraa.

Verktøy: B/prof_uv.py (DOM−DTM i lokalt u/v-rutenett langs en vegg), B/sett_forslag.py. Delene står i deler/<id>.json. Ingen commit.
Merk: ark 1-v1h for Smedjegt. 89 ser nesten likt ut som før (kameraet ser NØ-gavlen skrått); endringen ses i 4-skraa.

## OMRISS 1 (PAG-1892), løp C — 25.11 19:41–20:01 (date)

- bnr-13416575 Ove Rams gate 12 · delt ja · 2 deler: utbygg N (hus, pult, takfot 2,7 / møne 3,5) og utbygg NØ (hus, pult, 2,7 / 3,4), kilde FKB-omriss + DOM − DTM; hovedkropp sal 4,2/8,0 · forslag false: hekk/stakitt foran 1. etg (k11a), øvrige gatefasader sperret; takfarge tegnes oransje mot brunrød tegl · ark 1-k11a, 2-k0a, 3-skraa
- bnr-13416362 Bings gate 15 · delt ja · østfløyen (hus, sal med møne N–S via mone_langs_xy, 5,0 / 8,2; DOM + k0a); gavlvinduet u 2,06 z 4,01 lagt tilbake · forslag false: vestgavl og sørside sperret, veggfarge litt grå · ark 1-k0a, 2-k1a, 3-skraa
- bnr-193820409 Ove Ramms gate 9 · delt ja · lav fløy vest (hus, pult mot gavlkroppen, 2,9 / 3,6; k1a, skråfoto S, DOM) · forslag false: østside villvin/hekk, vestvegger skjult av teglblokka i Ridehusgata 4 (mangler i modellen), teglgavl tegnes i pussfarge · ark 1-k2a, 2-k1a, 3-k0a, 4-skraa
- bnr-6275990 General Ohmes vei 24 · delt ja · hvit fløy SV (hus, flatt, 4,7; hvit 236/236/230; DOM + k4a) · forslag false: SV/NV ikke lest, modelltrær foran, glassrekkverk ikke uttrykt · ark 1-k4a, 2-k2a, 3-k7a, 4-skraa

Alle fire går gjennom legg_paa_husark godkjent i kopi (arkC: «godkjent i kopien: 12», lastet: true). godkjent.ja står false. Ingen commit.
Minutter: ca. 20 for de fire samlet (lest om hverandre; byggingene under låsen tok mest).

