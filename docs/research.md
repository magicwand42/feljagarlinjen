# Research: hur en riktig PET-tappningslinje fungerar (underlag för Feljägarlinjen)

Skriven: 2026-12-07 (Europe/Stockholm) av Researchy. Regel från Anton: **"Vi gissar inte."** Allt nedan har källa (`[S#]`, se källistan sist: länk + datum hämtat 2026-12-07 + publiceringsdatum + källtyp). Det som inte gick att belägga står som **UNKNOWN**. Egna uträkningar är märkta *(egen uträkning)*.

**Styrkemärken:** **[STARK]** = OEM-sida/datablad, standard, peer-reviewad artikel eller avhandling, verifierad i källtexten. **[MEDEL]** = konferenspapper/white paper/OEM-case (säljande) eller sekundärkälla. **[SVAG]** = enbart leverantörsblogg, exempeldata eller bara en sökträff. Blogg-enda påståenden är markerade som svagt belagda.

## 0. Metodnot (viktigt)

- Researchen är gjord med **WebSearch + WebFetch + curl + poppler (pdftotext)**, **inte** med Grok 4.6. Anton beslutade 2026-12-07 att varken Grok-CLI eller xAI-API får användas (inga krediter, inga inloggningskoder).
- Ett första försök med Grok-CLI (3 körningar kl. 11:16) avbröts direkt av HTTP 403 "team … used all available credits". **Inget resultat från det försöket används här.** Alla Grok-processer är avslutade (device-login-processen PID 181461 dödad, inga grok-processer kvar).
- WebSearch-verktyget returnerar sammanfattningar. Jag har använt dem **bara för att hitta källor**. Varje siffra som står här är kontrollerad i själva källan (PDF/webbsida hämtad och läst), förutom där det står **"ej verifierad i källan"**.
- Betalväggade standarder (DIN 8782/8783, DIN EN 415-11, ISA-TR88.00.02 i original) gick inte att läsa. Där används bara utgivarens egen katalogsida eller OPC Foundations specifikationer, som bygger på ISA-TR88.
- Källmaterial sparat under `/workspace/research-runs/src/` (PDF + textutdrag), för den som vill kontrollera.

## 1. Förankring: två dokumenterade riktiga linjer

**Linje A: Krones turnkey PET-linje 7 hos Vitaqua (Breuna, Tyskland), driftsatt mitten 2019.** Fyra flaskstorlekar 0,75–1,5 L, 40 000 flaskor/h [S6, STARK/MEDEL: OEM-reportage]. Maskiner i ordning enligt Krones: Contiform 3 Speed blåsmaskin (med PET-View-inspektion) → AirCo luftkonvejor → Contiflow mixer → Modulfill VFS fyllare i renrum (skruvkapsylerare ingår, tre kapselmatningar) → **Accutable dynamisk buffert** → Linadry flasktork → Contiroll etiketterare → Variopac Pro FS-7 packare → Modulpal Pro 1AD palletiserare (Robobox-gruppering) [S6]. Märkkapacitet avtalad: 38 000 flaskor/h för 1,5 L; linjen körs i verkligheten 40 000–41 000/h; slutlig acceptans "98,5 procent" (vilken effektivitetsdefinition som avses står inte: **UNKNOWN**) [S6]. Digitalisering: Line Management (order), Line Diagnostics (produktionsdata) och Asset Management ingår [S6].

**Linje B: thailändsk PET-dryckesfabrik, peer-reviewad studie (Processes 2023, 11(1), 39).** Maskiner i ordning: blåsmaskin → fyllare (fyllning + kapsylering i samma maskin) → inspektör (kapsel via kamera; fyllnivå) → etiketterare (med etikettinspektion) → Variopac (packar 12 flaskor, 4×3, krympfilm i varmluftstunnel) → palletiserare [S3, STARK]. 600 mL-flaskor, fyllarens maxfart **34 000 flaskor/h** [S3]. **Per-maskin-hastigheter i samma linje** (Tabell 1 i artikeln):

| Maskin | Hastighet (flaskor/h) | % av fyllaren | Reglering |
|---|---|---|---|
| Blåsmaskin | 34 000 | 100 | konstant fart |
| Fyllare | 34 000 | 100 | konstant fart |
| Etiketterare | 37 400 | 110 | justerbar |
| Variopac (packare) | 40 800 | 120 | justerbar |
| Palletiserare | 44 200 | 130 | justerbar |

Källa för tabellen: [S3, STARK]. Artikeln säger att varje maskin ligger 10 % över föregående i linjens ordning, och att blåsmaskin och fyllare är långsammast eftersom de är primärmaskiner. Linjens uppmätta effektivitet före åtgärd var 86,81 % [S3]. Artikeln nämner packaren bara som "variopac" (ett Krones-produktnamn) och anger inte OEM uttryckligen. OEM för övriga maskiner: **UNKNOWN**.

**Tillägg: Krones begagnade linjer (specifikationsblad från Krones.shop/ecomac)** visar hur enklare och äldre linjer ser ut: 14 000 flaskor/h (0,5 L) respektive 12 000/h (1,5 L), 2004, blåsmaskin–fyllare–kapsylerare som **block** (Contiform S08 + Mecafill + skruvkapsylerare med 10 huvuden), därefter Checkmat FM-G (fyllnivå och kapselkontroll), etiketterare Unimodul 600-15, Checkmat E (etikettkontroll), Excel 170i-bläckstråleskrivare, Variopac FS-30, palletiserare, Siemens S7-300 [S9, MEDEL: begagnatannons]. En annan linje (2010/2020): 43 000 flaskor/h (1,5 L), blåsmaskin Contiform S24 → AirCo → fyllare VODM med integrerad kapsylerare → kapselmatning Gassner → "enkel- och massflödesbanor med 2 flödesbord" → Linadry → Contiroll 960-24 → Checkmat E → bläckstråle → Variopac Pro FS-80 → handtagsapplikator → Modulpal → pallskydd, Siemens S7-300; "full bottle detection" ingår **inte** [S10, MEDEL].

## 2. Fråga 1: maskiner i ordning, märkhastigheter, flaskhals, V-kurvan

### 2.1 Ordning och vad som faktiskt finns på PET-linjer

- Vanlig PET-ordning enligt ovan: **blåsmaskin (preformmatning) → (luftkonvejor) → fyllare+kapsylerare → inspektion → (tork) → etiketterare → kod/etikettkontroll → packare/krympfilm → palletiserare** [S6, S9, S10, S3].
- **Ingen sköljare (rinser) i linje A och i de begagnade PET-linjerna** (flaskorna blåses och går via luftkonvejor direkt till fyllaren) [S6, S10, S9]. KHS skriver att direktkoppling blåsmaskin–fyllare "eliminerar luftkonvejor, matarplatta och flaskskölj" [S12, STARK/MEDEL: OEM-sida]. Planen har ingen sköljare: det stämmer för PET.
- **Fyllare och kapsylerare är normalt en enda block-maskin** (kapsylerare är en del av fyllaren): Krones VODM "Plastic screw capper KRONES" ingår i fyllarposten [S10], Modulfill VFS med tre kapselmatningar till skruvkapsylerare [S6], thailändska linjen "fyllare = fyllning + kapsylering" [S3], KHS InnoPET BloFill = blåsning/fyllning/kapsylering i ett [S12], Sidel Combi = blåsning, fyllning och kapsylering i ett kapslat system sedan 1997 [S13, MEDEL]. **Mellan blåsare, fyllare och kapsylerare i ett sådant block finns ingen ackumulering**: Sidel skriver att Combi "eliminerar transport, hantering av tomflaskor, ackumulering och lagring" [S13]; KHS skriver att blocket tar bort luftkonvejor, matarplatta och sköljare [S12].
- Etikettering sker **efter** kapsylering och normalt efter en flasktork (Linadry) [S6, S10]. Inspektion finns på flera ställen: fyllnivå+kapsel efter fyllaren, etikettkontroll efter etiketterare [S9, S10, S14].

### 2.2 Typiska märkhastigheter (OEM-sidor, "upp till"-värden, inte linjemått)

| Maskin | Uppgift | Källa |
|---|---|---|
| Krones Contiform 3 Speed (blåsmaskin) | 8–30 kaviteter, 2 750 flaskor/kavitet/h, **upp till 82 500 flaskor/h** (press release 2018-11-27) | [S15, STARK] |
| Krones Modulfill VFS (volymetrisk fyllare, vatten) | upp till 86 000 flaskor/h | [S16, STARK] |
| KHS InnoPET BloFill (block) | upp till 90 000 flaskor/h | [S12, STARK] |
| Krones Checkmat fyllnivå (1 sensor / kamera / gamma) | upp till 72 000 / 90 000 / 144 000 behållare/h | [S14, STARK] |
| Krones Checkmat kapselkontroll (kamera) | upp till 90 000 behållare/h | [S14] |
| Krones Contiroll (etiketterare, rullmatad wrap-around) | 3 000–72 000 behållare/h | [S17, STARK] |
| Krones Variopac Pro (packare) | 30–150 cykler/min beroende på modell | [S18, STARK] |
| Krones Accutable (dynamisk buffert) | upp till 90 000 behållare/h | [S19, STARK] |
| Krones Modulpal (palletiserare) | **UNKNOWN** (ej hämtat; ingen siffra belagd) | n/a |

Packarens "cykler/min" ger flaskor/h först när antal flaskor per cykel är känt (t.ex. 3×2 = 6 flaskor/cykel i [S10]); en omräkning är därför en *egen uträkning* och inte gjord här.

### 2.3 Flaskhals och V-kurva

- **Flaskhalsen sätts medvetet vid projektering**, "vanligtvis primärprocessen, alltså fyllaren för flytande produkt" [S1, MEDEL: white paper författat av Zenith Global åt Sidel, dokument 11914, daterat 2019-09-02]. Den kritiska maskinen ligger längst ned i V:et; maskiner före och efter har högre kapacitet [S1].
- Förklaring i S1: depalletiseraren överstiger medvetet fyllarens hastighet för att ge **"push"** (konstant matning), och utrustning nedströms har medveten överkapacitet för att ge **"pull"** så att en ackumulation efter ett mikrostopp töms snabbt före nästa stopp [S1].
- **Hur stor är överhastigheten?** S1 ger ingen procentsiffra (V-figuren är en bild hämtad från en slideshare-presentation) [S1]. Konferenspapper från Haskell Company (WSC 2024): speed-differentialen är "typiskt **10–15 %** av hastigheten hos maskinen närmast flaskhalsen", eller satt så att bufferten töms inom 1,0× MTBF [S2, MEDEL: peer-reviewat konferenspapper, men skrivet av ett ingenjörsföretag; deras studie gäller ett projekt med fyllare på 450 flaskor/min]. Den verkliga linjen B har **+10 %, +20 %, +30 %** i steg [S3, STARK]. Fabricos blogg säger "~10 %" för grannarna och sedan ytterligare ~10 % [S20, SVAG]. Detta stöder planens "+10 %"-antagande, men linje B visar att steget är kumulativt längre ut i linjen.
- **Block är kritisk maskin:** i ett blåsare-fyllare-block är det blocket som är flaskhalsen (foodmach.com.au skriver "fyllaren eller blåsfyllmaskinen") [S21, SVAG: sökutdrag]. I linje B har blåsmaskinen samma hastighet som fyllaren (100 %), alltså inte högre [S3].
- **Linjeeffektivitet utan buffert:** S1 räknar teoretiskt med fem maskiner à 97 % utan ackumulering = **85,8 %** (0,97^5 = 0,8587, kontrollräknat *(egen uträkning)*). S1 anger att enskilda maskiner typiskt har 92–97 % effektivitet enligt DIN 8743 [S1].
- **Standardstatus:** DIN 8743:2014-01 ("Kennzahlen zur Charakterisierung des Betriebsverhaltens … Abnahmelauf") är **tillbakadragen och ersatt av DIN EN 415-11:2021-12** [S22, STARK: DIN Media]. Innehållet i DIN 8743/DIN EN 415-11/DIN 8782 har jag inte läst: **UNKNOWN**.

### 2.4 Linjestorlek: stämmer 6 000 flaskor/h?

- Dokumenterade PET-linjer jag hittat: 12 000–14 000 flaskor/h (2004, begagnad) [S9], 34 000 [S3], 40 000 [S6], 43 000 [S10], 63 000 (Vitaqua linje 1–2 efter uppgradering) [S6]. **Ingen dokumenterad linje på 6 000 flaskor/h hittad: UNKNOWN.**
- Planens enda källa för "6 000 flaskor/h med 150–300 flaskor ackumulering" är FillerScope [S7, SVAG: leverantörsblogg, texten säger själv att siffrorna är "indikativa referensvärden"]. Där är 6 000 BPH ett räkneexempel för tumregeln 1,5–3 min = 150–300 flaskor (100 flaskor/min × 1,5–3 min, kontrollräknat *(egen uträkning)*), inte en dokumenterad linje.

## 3. Fråga 2: buffertar och hur svält/blockering sprids

### 3.1 Typer

- **Statisk ackumulering** (tabeller, lådlager) och **dynamisk** (drivna banor/bord; första-in-först-ut) [S1, MEDEL]. Zenith/Sidel: dynamisk föredras när spårbarhet av parti krävs [S1].
- **Krones SynCo-konvejorer:** frekvensstyrning, "aktiv back-up management": sensorer mäter kontinuerligt buffertkapaciteten, maskinens utmatning anpassas till aktuell buffertkapacitet, bandhastigheten justeras efter fyllnadsgrad [S23, STARK]. Buffertsystem: Accuflow/Accuflow Pro (placeras efter fyllaren), **Accutable** (massflöde, FIFO, tryckfri, variabel buffertstorlek, upp till 90 000/h) och **Acculoop Advanced** (enkelfilsbuffert, FIFO, upp till 48 000/h) [S19, S24]. Accuflow Pro "bör placeras efter fyllaren" [S24, STARK/MEDEL].
- I linje A står Accutable **bara efter fyllaren** (före tork/etiketterare) [S6]. I Haskells simuleringsstudie finns tre buffertar: precis före fyllaren, precis efter fyllaren och mellan etiketterare och packare [S2]. **Alltså har riktiga linjer inte en buffert efter varje maskin.** Blåsare→fyllare är ett block eller en luftkonvejor, fyllare→kapsylerare saknar buffert, osv.
- Nära kopplade maskiner (inga buffertar): "när en maskin stannar stannar hela linjen mycket snabbt" [S1]. Härte (Heineken, 1997): packaren och doseringsmaskinen behandlades som en maskin eftersom ingen buffert fanns emellan [S25, STARK: avhandling/rapport, men ölflaskor av glas].

### 3.2 Storlekar och tider

| Påstående | Källa |
|---|---|
| Typisk buffertdimensionering: **2–3 minuter** vid flaskhalsens takt, eller **1,5× MTTR** om känd. Extra buffert ger avtagande nytta; ingen enkel formel för effektivitetsvinsten. | [S2, MEDEL] |
| Tumregel 1,5–3 minuter (för längsta rutinmikrostopp i nedströmsmaskinen) | [S7, SVAG: blogg] |
| Antal platser: N = R × t (flaskor/min × stopptid i minuter). Återhämtningstid = bakloggen ÷ (hastighetsöverskott). Exempel: 120 flaskor/min, 90 s stopp → 180 platser, +15 % ger 10 min återhämtning. | [S26, SVAG/MEDEL: sammanställning som hänvisar till S1 och S2; formeln är elementär *(egen uträkning kontrollerad)*] |
| Verkliga **väntetider för att tömma banan** i linje B vid omstart: palletiserare 22 s, etiketterare 40 s, fyllare 150 s (tid att tömma banan ned till back-up-sensor 2). Dessa är väntetider, inte buffertstorlekar. | [S3, STARK] |
| Verklig buffertstorlek i antal flaskor eller meter i linje A, B eller de begagnade linjerna | **UNKNOWN** |

### 3.3 Hur styrs maskinhastighet och stopp mot buffertarna (viktigt för simulatorn)

- **Linje B (Siemens Step 7-PLC):** varje maskin har två **back-up-sensorer** vid utgångsbanan (sensor 1 = banan full: maskinen stannar direkt; sensor 2) och för etiketterare/packare tre **hastighetssensorer** (snabb/medel/långsam). Maskinen kör snabbt, mellan eller långsamt beroende på hur full banan är, och stannar när back-up-sensor 1 slår till [S3, STARK]. Palletiseraren använder en "supply-sensor" [S3].
- **Omstart sker bakifrån:** palletiseraren startas först, sedan etiketterare, sist fyllaren, och var och en måste vänta tills banan töms ned till sin back-up-sensor 2 (22 s / 40 s / 150 s) [S3]. Studiens "Fast Restart"-funktion hoppar över väntan genom att starta maskinen på maxfart och ignorera back-up-signalen när nästa maskin är snabbare; fyllarens omstart gick från 150 s till 6 s [S3].
- **Heineken-linjen 1997** beskriver samma princip som en "line logic": maskinens fart styrs av fotocellssignaler före/efter (fri/ej fri). Exempel: *High speed* om S1 och S2 inte är fria i 15 s och maskinen inte är svältande/blockerad; *Low speed* om S2 varit fri i 20 s; *Blocked* om S4 inte är fri; *Starved* om S3 är fri [S25, STARK, fotocellstiderna är ett exempel i bilaga A, inte en allmän norm].
- **Konsekvens för hur stopp sprids:** vid en nedströmsstopp saktar maskinerna ned i steg innan de blockeras, och vid återstart sker en uppkörning. Fortplantningen är alltså inte "binär" (kör/blockerad) med en fast fördröjning.

### 3.4 Svält/blockering i data (definitioner)

- **PackML/ISA-TR88 enligt OPC 30050:** *Suspending* = "villkor externa för maskinen kräver paus, t.ex. fel hos uppströms- eller nedströmsutrustning … maskinen är 'blockerad' resp. 'svältande'"; *Suspended* = väntar på externa processvillkor; *Held* = väntar på interna villkor (t.ex. låg nivå på material); *Holding* ges som exempel "låga nivåer av material som krävs för produktion" [S27, STARK].
- **Weihenstephan (WS), OPC UA 40600:** driftstillstånden är en undermängd som utökar PackML: **Held** har delstater *EquipmentFailure* ("fel i maskinen själv") och *ExternalFailure* ("fel som inte tillhör maskinen men ändå stoppar den"); **Suspended** har delstater *Lack* (brist vid maskinens inlopp), *Tailback* (baksläpp/blockering; specens egen text säger ordagrant "tailback detected in the inlet of the machine", alltså "inlopp"; tolkning ej bekräftad), *LackBranchLine*, *TailbackBranchLine* och *Prepared* ("väntar, ej klassat som lack/tailback") [S28, STARK]. **Konsekvens:** "extern orsak" är *inte* alltid Suspended: ExternalFailure ligger under Held i WS.
- Äldre WS-specen (2000-10-02) har samma uppdelning som separata driftstillstånd: ready, operational, self caused failure, operator intervention, external failure, starving, blocking, starving/blocking branch line [S29, STARK/MEDEL, äldre version, ölfokus].

## 4. Fråga 3: styrning och kommunikation

### 4.1 PLC/automationsplattformar (belagt)

- **Siemens S7/SIMOTION:** KHS bygger standardiserad maskinautomation för fyllare, tvättar, etiketterare, aseptisk fyllning (packare/palletiserare med motion control "under införande") på Siemens S7 och SIMOTION, med KHS ClearLine-HMI [S30, STARK]. Krones: begagnade linjer anger Siemens S7-300 [S9, S10]; Krones Modufill Dual (100 000 flaskor/h) är "en av de första" fyllarna med **S7-1500** och Krones Connected HMI; tidigare fyllare hade **S7-300** i "hundratals, om inte tusentals" [S31, MEDEL: integratörens artikel]. Krones utbildningsbroschyr för automation listar S7-300- och S7-1500-racks, **B&R**-racks (FVC/SDC) och Profibus/Profinet/AS-i/Ethernet [S32, STARK/MEDEL].
- **Rockwell:** Krones skriver (2008) att kunden specificerar styrsystemet, "vanligen Siemens eller Rockwell, ibland blandat", och att en PET-blåsmaskin har Siemens-styrning; en bottling-linje kan ha 15 eller fler maskiner som ska samköras [S33, MEDEL, daterad 2008-12-19, integratörens pressmeddelande].
- **Sidel:** Siemens/Rockwell **UNKNOWN** (ingen OEM-källa hittad). **CODESYS-baserade styrsystem hos någon av de tre OEM:erna: UNKNOWN** (ingen källa hittad).
- **Per-maskintyp-mappning "fyllare = Siemens, packare = Logix, kapsylerare = CODESYS" (planen): UNKNOWN och ej stödd.** Det som är belagt är att plattformen väljs av kunden och att samma OEM:s utbildningsmaterial omfattar både S7 och B&R [S32] (vad B&R-delarna styr står inte i det jag läst: **UNKNOWN**).

### 4.2 Kommunikation och standarder

- **PackML:** OPC UA-companion **OPC 30050** definierar statemaskin (17 löv-tillstånd i ExecuteState/StateMachine: Clearing, Stopped, Stopping, Aborting, Aborted, Resetting, Idle, Starting, Execute, Suspending, Suspended, Unsuspending, Holding, Held, Unholding, Completing, Complete; räknade i spec-texten *(egen uträkning)*; plus sammansatta tillstånd som Running/Cleared), lägen (modes) och taggar [S27, STARK]. Specen bygger på ISA-TR88.00.02-2015 och OMAC PackML-implementationsguiden [S27].
- **PackTags (OPC 30050):** *Status* (bl.a. **MachSpeed** = börvärde, **CurMachSpeed** = aktuell fart), *Admin* (bl.a. **Alarm**, **AlarmHistory**, **Warning** = händelser som inte stoppar men kan göra det, **StopReason** = "first out fault"-händelse: "den första händelsen som fångas vid abort, held, suspended eller stopp", **ProdProcessedCount**, **ProdDefectiveCount**, med AccCount som "icke-nollställande räknare för OEE") [S27, STARK].
- **Weihenstephan Standards (WS Pack) för MES/PDA:** definierar datapunkter (tillstånd, läge, program, räknare, maskinspecifika meddelanden) som ska finnas i maskiner för flaskning och packning [S29, S34]. **OPC UA för WS (OPC 40600)** bygger på OPC UA Machinery, DI och PackML (OPC 30050). Datapunkterna har BrowseNames som `WS_Cur_State`, `WS_Cur_Mode`, `WS_Cur_Prog` [S28, S35, STARK]. WS-lägen: Off=1, Manual=2, Semi-automatic=4, Automatic=8; WS-program: Undefined=0, Production=1, Start Up=2, Run Down=4, Clean=8, Changeover=16, Maintenance=32, Break=64 [S28]. **WS-datapunktslistor per maskinklass (tabell med alla datapunkter för t.ex. fyllare/etiketterare i dagens WS Pack): UNKNOWN**, listan ligger i "WS Templates" (WS Modeler) som jag inte kunde hämta. Den äldre specen (2000) har exempel på maskinspecifika meddelanden, se 5.1.
- **OEM-stöd:** KHS skriver att man spelade en stor roll i Weihenstephan-standardernas tillkomst och testar kommunikationsgränssnitten vid fabriksacceptans [S36, STARK/MEDEL: OEM-sida]; Krones Line Management har standardiserat gränssnitt till tredjepartssystem (ERP/MES/WMS) [S37, MEDEL: broschyr]. Om Krones eller Sidel stöder WS OPC UA eller PackML i specifika produkter: **UNKNOWN**.
- **Fältbussar:** Profibus, Profinet, AS-i och Ethernet nämns i Krones utbildningsmaterial [S32]; EtherNet/IP och Rockwell nämns som kundval [S33].

### 4.3 Vilka signaler/taggar finns per maskin? (belagt vs obelagt)

| Maskin | Belagda signaler/meddelanden | Källa |
|---|---|---|
| Alla | Tillstånd, läge, program, fart (MachSpeed/CurMachSpeed), räknare (processed/defective), alarm/warning/stopreason | [S27, S28] |
| Konvejor/buffert | Sensorer för back-up (full) och hastighetssteg (snabb/medel/långsam), uppmätt buffertkapacitet | [S3, S23] |
| Fyllare (WS 2000) | maskinspecifika meddelanden "brist på produkt", "otillräcklig luft", "CO₂-brist" och i en annan punkt "ej korrekt stängd"; räknare: total flaskor, brutna flaskor, produktmängd; läsvärden bl.a. fyllningstryck/temperatur | [S29] (äldre, ölfokus) |
| Kapsylerare (WS 2000) | "brist på kapslar" | [S29] |
| Etiketterare/flaskpresentation (WS 2000) | "inga etiketter", "inget lim", "fel i datumstämpel"; räknare etiketter | [S29] |
| Inspektion | Räknare för avvisade, avvisningsorsak (t.ex. undernivå/överfyllnad/kapsel/etikett) | [S29] (exempelrapport), [S14] |
| Packare, palletiserare | **UNKNOWN** (inga per-maskinsignaler belagda i nuvarande WS Pack) | n/a |

Tagnamn och taggstruktur för en specifik Krones/KHS/Sidel-maskin (PLC-adresser, DB-struktur): **UNKNOWN** (ej publikt).

## 5. Fråga 4: stoppager, felsignaturer, statistik

### 5.1 Fel per maskin (dokumenterat)

| Maskin | Dokumenterade fel/stoppager | Källstyrka |
|---|---|---|
| Fyllare/kapsylerare | Låg produkt, luftbrist, CO₂-brist, ej korrekt stängd [S29]; kapsylmatning: "tom kapselränna ger frekventa 10–30 s-stopp utan larm" [S7 **SVAG**]; kapslar tar slut (WS 2000: "brist på kapslar") [S29]; flaskstopp i inmatning, kapslar slut, kapsylerarens momentfel och nivåavvisning (Fabrico [S20 **SVAG**]); fyllare som framträdande stoppkälla i fältstudier (se 5.2) | S29 MEDEL; S7 SVAG |
| Inspektion | Avvisning vid under-/överfyllnad, kapselfel, etikett saknas [S14, S29]. "En reject-bana som inte töms täpper till linjen tyst" [S7 **SVAG**] | S14 STARK; S7 SVAG |
| Etiketterare | Inga etiketter/inget lim/fel datumstämpel [S29]; "etikettbrist" (kod 5007) som en av 13 stoppkoder i en PET-fabrik [S38, STARK]; etikettband-brott, limhopp, rullbyte [S20 **SVAG**] | S29/S38 MEDEL/STARK |
| Bläckstråleskrivare (kodare) | **Längsta enskilda stoppen** i PET-fabrikens studie (kod 6004): två dagar där reparation tog 245 resp. 273 min [S38, STARK] | S38 |
| Packare | "Problem i packaren" (kod 6006) [S38]; filmbrott, rullbyte [S20 SVAG] | S38 STARK; S20 SVAG |
| Palletiserare | "Problem i depalletiseringen" (kod 6001) i S38 (depalletiserare, inte palletiserare); palletiserare **UNKNOWN** i data | S38 |
| Transport | Fallna flaskor i enfilsbanor, för långa ostödda banor [S7 SVAG] | SVAG |
| Utility | Komprimerad luft: Krones anger att Contiform 3 Speed sparar upp till 15 % högtrycksluft [S15] och att PFR-ventilen sparar 30 % tryckluft jämfört med elektropneumatisk fyllning [S16] (visar att blås/fyllning är tryckluftskrävande; **delat tryckluftsfall som felorsak med samtidiga symptom i flera maskiner: UNKNOWN, inget dokumenterat fall hittat**) | S15/S16 STARK (förbrukning), fallet UNKNOWN |

### 5.2 Stoppstatistik och effektivitet (alla siffror kontrollerade)

| Siffra | Källa |
|---|---|
| PET-dryckesfabrik (Brasilien, studie publicerad 2012): längsta stoppen kom från **bläckstråleskrivare (6004)** och **fyllare (6003)**. Fyllarstopp: **473 min, 44 tillfällen**; stopp på 3–15 min summerade 287 min = **61 %** av fyllarens stopptid (287/473 = 60,7 %, *egen uträkning stämmer*). OEE-mål 60 %; under de studerade dagarna låg OEE under målet, **8 % och 11 %** de sämsta dagarna (bläckstråleskrivare). Studien medger att kortstopp ofta inte registrerades av operatörerna. | [S38, STARK] |
| **Mikrostopp (<15 min) står för 57 % av ineffektiviteten** på den sämsta linjen hos San Benedetto (mineralvatten, Italien). Vilka tre maskiner som var mest drabbade: **UNKNOWN** (ej verifierat i abstraktet). OEE-siffrorna 71,57 % → 87,78 % kom från ett sökutdrag och är **ej verifierade**. | [S39, STARK för 57 %] |
| Thailändsk PET-linje: fyllaren har **typiskt 20 stopp per dag** med **7 920 s total reparationstid per dag** (≈ 396 s per stopp, *egen uträkning*); omstart tar 150 s per stopp (3 000 s/dag) → effektivitet 86,81 %, efter åtgärd 90,29 % (+27 187 flaskor/dag, +3,48 %). | [S3, STARK] |
| Heineken Zoeterwoude 1997 (glasflaskor, öl): genomsnittlig linjeeffektivitet "mellan **60 % och 90 %**" för 7 linjer; linje 2 hade två gator à 40 000 flaskor/h. Tid i stater (running/starved/failed/blocked) registreras per maskin. | [S25, STARK/MEDEL: avhandlingsrapport, glas/öl, 1997] |
| Individuell maskineffektivitet typiskt 92–97 %; fem maskiner à 97 % utan buffert = 85,8 % | [S1, MEDEL] |
| Fabricos exempelvecka (kortstopp 34 %, omställning 25 %, svält/blockering 17 %, material 10 %, haveri 9 %, slow running 6 %) är **uttryckligen "illustrative numbers, not a customer"**. **Får inte citeras som mätning.** | [S20, **SVAG**] |
| Dryckeslinje, Nigeria (2020): fyllaren högsta stopptid, därefter tomflaskeinspektör, etiketterare och flasktvätt. Minutsiffror (t.ex. 1 198 min kapslarstopp) hittades bara i ett sökutdrag och gick inte att verifiera: **ej använda**. | [S40, SVAG/MEDEL: abstrakt verifierat, siffror ej] |

**Slutsats om prior för felfördelning:** fyllaren är en av de största stoppkällorna i Brasilien (tillsammans med bläckstråleskrivaren) och i Nigeria (enbart abstrakt verifierat). Den thailändska studien analyserar bara fyllarens stopp [S3]. Om packare/palletiserare/etiketterare dominerar hos San Benedetto: **UNKNOWN** (ej verifierat). **Det finns ingen allmängiltig Pareto** (varje anläggning skiljer sig).

### 5.3 Hur svält/blockering och orsakssökning fungerar i praktiken (dokumenterat)

- **WS 2000-specen (kap. 4.2)** beskriver två metoder för att hitta orsaken till ett fyllarstopp: (1) "bakåtinspektion" via svältande/blockerad-status i föregående/efterföljande maskiner, (2) jämförelse av stopplängd mot ett maskinspecifikt tröskelvärde. Specen varnar för att metod 1 beror på bufferthistoriken ("en tömd flaskbuffert behöver bara ett kort stopp i föregående maskin för att stoppa fyllaren, och fulla buffertar tål långa fel"), så **"den verkliga svaga punkten hittas inte alltid på detta sätt"** [S29, STARK/MEDEL: standardtext, äldre version].
- **Peer-reviewad forskning:** Struss, *Post-Mortem Diagnosis of Bottling Plants Based on Recorded Data* (IFAC SAFEPROCESS 2009) beskriver LineMod, ett modellbaserat system som lokaliserar orsaker till fyllarstopp ur registrerad maskindata och hanterar transporttider, baksläpp och spridning av luckor i flödet [S41, STARK för abstrakt; fulltext ej läst].
- **Alarmöversvämning ("14 larm på 90 s") i planen: UNKNOWN**, ingen källa (se avsnitt 8).

## 6. Fråga 5: publika dataset, testbäddar, simuleringar

| Resurs | Innehåll (verifierat på sidan) | Licens | Nytta för validering | Källa |
|---|---|---|---|---|
| **PIADE** (Univ. Padova/Galdi/Statwolf, 2022-09-29, v1.0.0) | 5 industriella förpackningsmaskiner, 429 394 produktionsintervall med stater (idle, production, downtime, performance_loss, scheduled_downtime), **133 alarmtyper (stoppoorsakskoder)**, input/output-paket, hastighet; 61 MB | Zenodo "Open"; exakt licens **UNKNOWN** (ej synlig på sidan) | Mellan: riktig data per maskin, men **ej en tappningslinje i serie** och maskintyp ej angiven | [S42, STARK] |
| **ALPI** (IEEE DataPort, 2020, uppdaterad 2022-05-18) | Larmloggar från 20 förpackningsmaskiner i flera fabriker, 154 larmkoder, tidsstämplar | Creative Commons Attribution; inloggning krävs för filer | Låg-medel: bara larmsekvenser, ingen linjetopologi | [S43, STARK] |
| **Beverage Bottling Line Time-Series** (Zenodo, 2026-01-04) | **En** saftfyllare för 3 L/5 L-dunkar, produktionsvolym, drifttid, stopp, effektivitet, "downtime_event_log" (start/slut), jul 2022–feb 2023 | CC BY 4.0 | Låg: en maskin, inga stoppoorsaker, inga linjesignaler | [S44, STARK] |
| **ICS Dataset (ICSSIM-utökad)** (Zenodo, 2025-09-20) | Emulerad flaskfyllningsprocess (2 PLC, 2 HMI, tank, ventiler, band); normal drift, 5 injicerade fel (sensordrift, tankläckage, PLC-fördröjning, ventilfel, minneskorruption), 4 attacker; sensor+logg+PCAP; 3,2 GB | **UNKNOWN** | Låg-medel: bra som mönster för injicerade fel, men en förenklad vätskeprocess, inte en förpackningslinje | [S45, STARK] |
| **HAI-CPPS v2.2** (benchmark, GitHub/Docs) | Genererade fel-"proxies" för moduler inkl. *Bottling* (läckage, inloppsventil kan ej stänga, pump 50/75 %); felmetadata ligger i **separat `fault_events.json` som "offline label, not a measurement input"**; parade friska kontrollkörningar | **UNKNOWN** | Medel som **designföregångare** för blinda fel och facit i separat fil (jfr planens injektor/poängsättare) | [S46, STARK] |
| Haskell WSC 2024-modellen | Publicerade designregler (buffert 2–3 min, överhastighet 10–15 %), 450 flaskor/min-projekt; **ingen data publicerad** | n/a | Parametrar att validera mot | [S2] |
| Härte 1997 | Metod och exempel på "line logic" och bufferteffektivitet; ingen öppen data | upphovsrätt | Referens för logik | [S25] |
| TU Delft-avhandling (de Vries 2020, Heineken Zoeterwoude) | Simulering av en envägs tappnings-/packlinje, jämför maskinkapaciteter, tillförlitlighet, buffertar; **abstrakt läst, siffror ej verifierade** (fulltext ej hämtad) | upphovsrätt | Möjlig källa till parametrar: **UNKNOWN** tills fulltexten läses | [S47, STARK för abstrakt] |

**Finns det ett publikt dataset med riktiga per-maskin-stater och signaler för en hel PET-tappningslinje?** **UNKNOWN: inget hittat.** Närmast är PIADE (maskinnivå) och Phannils artikel (parametrar). Testbäddar/dataset som planen nämner (SWaT, DAMADICS, TEP) har **inte omkontrollerats** i denna körning.

## 7. Vad i planen stämmer / stämmer inte

Jämfört med "Vald riktning: Feljägarlinjen" i `ideer-builders.md` (rader 360–630).

### Stämmer (belagt)

1. **Fyllaren som flaskhals + V-kurva med ~10 % överhastighet.** Belagt, bäst via linje B (+10/+20/+30 %) [S3] och Haskell (10–15 %) [S2]; Zenith/Sidel bekräftar principen men ger inget procenttal [S1]. Planens källor för detta (Fabrico, FillerScope) är svaga, men bättre källor säger samma sak.
2. **PackML Held vs Suspended**: Held = internt, Suspended = externt/blockerad/svältande, exakt som OPC 30050 [S27]. Idén att *Held/Suspended är kärnan i felsökningen* stämmer. Dessutom matchar felet #12 ("planerad paus ser ut som fel") WS-programmet *Break* [S28] och driftstillståndet *operator intervention* [S29].
3. **Buffertar fångar korta stopp, och stopp sprids uppströms när bufferten är full och nedströms när den är tom** [S1, S2, S25, S29]; buffertstorlek 1,5–3 min är i linje med tumregeln 2–3 min / 1,5×MTTR [S2] (även [S7] svag). Planens "~90 s" ligger **under** 2–3 min-bandet men planen gör dem justerbara.
4. **Kortstopp dominerar** (planens "40 s flaskstopp"): stöds av San Benedetto (<15 min = 57 % av ineffektiviteten) [S39] och Brasilien (61 % av fyllarens stopptid 3–15 min) [S38]. Planens egen källa (Fabrico "40 s") är en blogg [S20].
5. **Siemens S7 och Rockwell som typiska plattformar** [S30, S31, S33]. Kunden väljer [S33].
6. **Maskinerna fyllare, kapsylerare, etiketterare, packare, pall** finns alla på riktiga linjer [S6, S10, S3]; ingen sköljare på PET [S12, S10].
7. **OPC UA och Weihenstephan som kommunikationsstandarder**: belagt [S28, S36].
8. **Blinda fel med facit i separat fil**: HAI-CPPS gör samma sak (etiketter i separat `fault_events.json`) [S46], vilket stärker designen.

### Stämmer inte / måste ändras

1. **Fyllare och kapsylerare är normalt en och samma blockmaskin utan buffert emellan.** Planen har fyllare → **B1** → kapsylerare. På PET-linjer är kapsylerare integrerad i fyllaren (Krones, KHS, Sidel, linje B) [S10, S6, S3, S12, S13]. Förslag: slå ihop till *Fyllare+kapsylerare (block)* eller motivera i README varför de är separata. FillerScope menar att block blir standard över 5–6 m³/h, vilket skulle innebära att separata maskiner vid 6 000 flaskor/h kan vara rimligt (6 000 flaskor/h × 0,5 L = 3 m³/h, × 1,5 L = 9 m³/h; *egen uträkning*; flaskstorlek är **UNKNOWN** i planen) [S7, **SVAG**].
2. **Buffert efter varje maskin (B0–B4)** stämmer inte som "riktig linje": riktiga linjer har ackumulering på utvalda ställen (efter fyllaren; före/efter fyllaren och före packare i Haskells modell) och nära koppling på andra [S6, S2, S1, S25]. Förslag: färre/olika buffertar, och några närkopplade överföringar.
3. **"Fyllaren hamnar på blockerad först efter 180 s och larm sprids i exakt de stegen"**: den dynamiken är orealistiskt binär. Riktiga maskiner **saktar ned i steg** (snabb/medel/långsam) innan back-up stoppar dem, och **återstarten sker bakifrån med väntetider** (22/40/150 s i linje B) [S3, S25]. Planen saknar både hastighetssteg och återstartssekvens, och dessa är precis det som gör att symptomen hamnar på fel maskin.
4. **"Det som larmar först är rotorsaken"**: stämmer *inte* generellt. WS-specen varnar uttryckligen att bakåtinspektion beror på bufferthistoriken och inte alltid hittar den verkliga svaga punkten [S29]. PackML:s StopReason är "first out" *per maskin* [S27], inte per linje. Baslinjen "skylla på första maskinen som stannade" är dokumenterad praxis [S20, S29] och en bra baslinje, men den **är inte facit**: rotorsaken måste läsas ur injektorn, inte ur larmordningen. Planens poängsättning gör det rätt (facit från injektorn).
5. **PackML-delmängden (Idle, Execute, Held, Suspended, Aborted, Clearing)** saknar *Stopped*, *Resetting*, *Starting*, *Holding/Unholding*, *Suspending/Unsuspending*, *Stopping*. I OPC 30050 går Aborted → Clearing → **Stopped** → Resetting → Idle → Starting → Execute, och Held/Suspended lämnas via Unholding/Unsuspending [S27]. Dessa övergångstillstånd är där uppkörningsförsening uppstår. Rekommendation: ta med minst Stopped, Resetting, Starting samt Suspending/Unsuspending och Holding/Unholding.
6. **Konsekvens av WS: "extern orsak = Suspended" är för grovt.** I WS är *ExternalFailure* ett delläge av **Held**, medan *Lack*/*Tailback* ligger under Suspended [S28]. Simulatorns larmtexter bör följa WS-namn (Lack/Tailback/EquipmentFailure/ExternalFailure) om man vill se realistisk ut.
7. **Märkesprofiler "fyllare = S7-stil, packare = Logix-stil, kapsylerare/etiketterare = CODESYS-stil"**: ingen källa stöder en sådan fördelning, och OEM:er erbjuder flera plattformar och kunden väljer [S33, S32]. **Gissning utan belägg: UNKNOWN.** Skriv i README att profilerna är en modell utan koppling till faktiska maskintyper. Nämn inte märken per maskin som om det vore dokumenterat.
8. **Felkatalogens källor är mestadels leverantörsbloggar** (FillerScope, Fabrico). Fabricos veckotabell är **uttryckligen illustrativ** [S20]. Dokumenterade och saknade fel i planen:
   - **Saknas men belagt som stor stoppkälla:** bläckstråleskrivare/kodare (längsta stoppet i fabriksstudien) [S38]; inspektion/avvisning (Checkmat) [S14]; blåsmaskin/preform (Contifeed, preformvändare) [S10, S6]. Förslag: lägg till kodare och inspektion; överväg blåsmaskin i stället för "matare".
   - **Stöd i riktig data för enskilda fel:** #2 kapselbrist och #4 etikettbrist matchar WS-meddelandena "brist på kapslar", "inga etiketter" [S29] och stoppkod 5007 [S38]; #1/#11 fyllare matchar WS "brist på produkt, luftbrist, CO₂-brist" [S29]; #12 matchar WS *Break* [S28].
   - **Utan dokumentation i denna körning (UNKNOWN):** #3 dålig kapselkvalitet, #5 varma flaskor ger snedställda etiketter (bara FillerScope [S7 SVAG]); #9 luftfall med samtidiga symptom; #10 bandmotor; #8 smutsig fotocell som enskilt dokumenterat fel.
9. **Baslinje (c) "skylla på fyllaren"** kan bli stark: fyllaren toppar stopptiden i Brasilien (tillsammans med kodaren) och Nigeria [S38, S40]. Om fel slumpas jämnt över maskinerna blir baslinjen svag, men då stämmer felfördelningen inte med verkligheten. **Välj och redovisa felfördelningen (a priori) öppet**; ingen allmängiltig Pareto finns.
10. **Linjestorlek 6 000 flaskor/h**: ingen dokumenterad PET-linje i den storleken hittad (UNKNOWN); närmast är 12 000–14 000 [S9]. Det räcker för en modell, men skriv "skalad modell" i README. Planens enda källa är en blogg med räkneexempel [S7].
11. **Siffror i planen utan källa (märkta Gissning där, men bör förbli så):** "14 larm på 90 s", "~90 s bufferttid", "6 minuters episod" (ingen källa krävs för det senare, det är en designparameter), "20 % felfria episoder". Inget av detta finns i riktig data jag hittat: **UNKNOWN**.

## 8. UNKNOWN-lista (sammanställd)

1. Ingen dokumenterad PET-linje på 6 000 flaskor/h.
2. Märkhastighet för Krones Modulpal (palletiserare) och packare omräknat till flaskor/h.
3. Faktiska buffertstorlekar (flaskor/meter/minuter) i linje A, linje B och de begagnade Krones-linjerna.
4. OEM för alla maskiner i linje B utom namnet "variopac".
5. Vilken effektivitetsdefinition "98,5 %" i Krones-reportaget avser.
6. Innehåll i DIN 8743 / DIN EN 415-11 / DIN 8782 / DIN 8783 / ISA-TR88.00.02 (original). OPC 30050 används som källa för PackML.
7. Fullständig datapunktslista per maskinklass i nuvarande WS Pack ("WS Templates"); maskinspecifika signaler för packare och palletiserare.
8. PLC-plattform hos Sidel; CODESYS hos någon av de tre OEM:erna; PackML/WS-OPC-UA-stöd i specifika Krones/Sidel-produkter.
9. Per-maskin-mappning av PLC-märke (planens "profiler").
10. Dokumenterade fall av delat tryckluftsfall med samtidiga symptom i flera maskiner.
11. Vilka tre maskiner som var mest drabbade av mikrostopp i San Benedetto, och dess OEE-siffror; minutsiffror i Nigeria-studien.
12. Siffror i Delft-avhandlingen (de Vries 2020), som bara lästs som abstrakt.
13. Licens för PIADE, ICS Dataset och HAI-CPPS.
14. Offentligt dataset med riktiga per-maskin-stater för en hel PET-tappningslinje.
15. Planens referenser till SWaT, DAMADICS, TEP, CODESYS-villkor: ej omkontrollerade här.
16. Alarmflödets storlek och takt i verkliga linjer (planens "14 larm/90 s").

## 9. Förslag på nästa steg (för chief/Anton att besluta)

1. Uppdatera linjebeskrivningen: fyllare+kapsylerare som block, färre men placerade buffertar, hastighetssteg (snabb/medel/långsam) och återstartssekvens bakifrån (parametrar från [S3]).
2. Utöka PackML-delmängden enligt 7:5 och använd WS-benämningar (Lack/Tailback/EquipmentFailure/ExternalFailure) som larmtexter.
3. Lägg till kodare och inspektion i felkatalogen; markera felen #3, #5, #9, #10 som "ej belagda" tills bättre källa finns.
4. Läs Delft-avhandlingen (de Vries 2020) och Struss 2009 i fulltext för parametrar och diagnosmetod (kräver hämtning av PDF; ej gjort).
5. Be (efter Antons ja) en riktig automationsingenjör granska modellen (jag kontaktar ingen).

---

## Källor (alla hämtade 2026-12-07)

| ID | Typ / styrka | Titel, utgivare, publiceringsdatum | Länk |
|---|---|---|---|
| S1 | White paper (Zenith Global åt Sidel, dok. 11914), MEDEL | *Line Regulation and Accumulation*, 2019-09-02 | https://www.sidel.com/media/ux2khute/11914_white_paper_r42.pdf |
| S2 | Konferenspapper, peer-review, MEDEL | Browning, Ball, Peretz, Wilkes (Haskell Co.), *Meta-Models for Buffer Sizing in High-Speed Packaging Systems*, WSC 2024 (exakt dag ej angiven) | https://informs-sim.org/wsc24papers/cea132.pdf |
| S3 | Peer-reviewad artikel, STARK | Jettanasen, Phannil m.fl., *Downtime Reduction with Fast Restart Function in a Beverage Production System*, Processes 11(1):39, 2023 (sidan anger 24 dec 2022), CC BY | https://www.mdpi.com/2227-9717/11/1/39 (doi:10.3390/pr11010039) |
| S6 | OEM-reportage, MEDEL/STARK | Krones, *Multifunctional PET line* (Vitaqua linje 7), 2021-02-15 | https://www.krones.com/en/company/press/krones-magazine/reference/multifunctional-pet-line/ |
| S7 | Leverantörsblogg, **SVAG** | FillerScope, *Filling Line Process Flow*, uppdaterad 2026-10-04 | https://www.fillerscope.com/how-to/filling-line-process-flow/ |
| S9 | Begagnatannons (Krones.shop/ecomac), MEDEL | *Used Filling Line for non-returnable PET bottles #10-24052*, 2004 års linje, tillgänglig 2024-10 | https://shop.krones.com/medias/10-24052e.pdf |
| S10 | Begagnatannons, MEDEL | *Used Filling Line … #10-25262*, 2010/2020, tillgänglig 2027-02 (enligt bladet) | https://shop.krones.com/medias/10-25262-specification-eng.pdf |
| S12 | OEM-produktsida, STARK/MEDEL | KHS, *InnoPET BloFill Stretch Blow Molder*, odaterad | https://www.khs.com/en/products/machines-equipment/detail/innopet-blofill-stretch-blow-molder |
| S13 | OEM-produktsida, MEDEL | Sidel, *Combi: Integrated Blow Moulding, Filling & Capping*, odaterad | https://www.sidel.com/en/equipment/combi/ |
| S14 | OEM-produktsida, STARK | Krones, *Checkmat for fillers and cappers*, odaterad | https://www.krones.com/en/products/filling-and-packing-technology/single-machines/inspection-technology/checkmat-inspection-systems-for-fillers-and-cappers/ |
| S15 | OEM-pressmeddelande, STARK | Krones, *Contiform 3 Speed: 2,750 containers per cavity/hour*, 2018-11-27 | https://www.krones.com/en/company/press/press-releases/krones-contiform-3-speed-2750-containers-per-cavityhour/ |
| S16 | OEM-produktsida, STARK | Krones, *Modulfill VFS with PFR valves*, odaterad | https://www.krones.com/en/products/filling-and-packing-technology/single-machines/filling-technology/modulfill-vfs-with-pfr-valves/ |
| S17 | OEM-broschyr, STARK | Krones, *Contiroll*, odaterad | https://www.krones.com/media/downloads/contiroll_en.pdf |
| S18 | OEM-broschyr, STARK | Krones, *Variopac Pro*, odaterad | https://www.krones.com/media/downloads/variopacpro_en.pdf |
| S19 | OEM-broschyr, STARK | Krones, *SynCo* (Accuflow, Accutable, Acculoop), odaterad | https://www.krones.com/media/downloads/synco_de.pdf |
| S20 | Leverantörsblogg (OEE-programvara), **SVAG** | Fabrico, *Packaging Line Downtime Causes and How to Fix Them*, publ. 2026-11-06, uppd. 2026-11-30 | https://www.fabrico.io/blog/packaging-line-downtime-causes/ |
| S21 | Leverantörssida, **SVAG** (bara sökutdrag) | Foodmach, *V-Curve Theory and OEE* | https://foodmach.com.au/resources/v-curve-theory-oee |
| S22 | Standardkatalog, STARK | DIN Media, *DIN 8743:2014-01* (tillbakadragen, ersatt av DIN EN 415-11:2021-12) | https://www.dinmedia.de/de/norm/din-8743/193312837 |
| S23 | OEM-produktsida, STARK | Krones, *SynCo container conveyor*, odaterad | https://www.krones.com/en/products/filling-and-packing-technology/single-machines/conveyors/synco-container-conveyor/ |
| S24 | OEM-artikel, MEDEL | Krones, *Enhanced reliability in container buffering*, 2020-11-15 | https://www.krones.com/en/company/press/krones-magazine/innovation/enhanced-reliability-in-container-buffering/ |
| S25 | Rapport/avhandling, STARK/MEDEL | F.L. Härte, *Efficiency Analysis of Packaging Lines*, TU Delft (WBBM Report 33), 1997-03 | https://repository.tudelft.nl/file/File_37c19bb7-2693-4a0e-a41a-143d83ef079b |
| S26 | Sekundär sammanställning, SVAG/MEDEL | simtd.org, *Conveyor accumulation time and buffer sizing*, uppd. 2026-10 | https://simtd.org/packaging-automation/conveyor-accumulation-time-and-buffer-sizing/ |
| S27 | Standard (OPC Foundation), STARK | *OPC UA for PackML (OPC 30050)* | https://reference.opcfoundation.org/specs/OPC-30050/full |
| S28 | Standard (OPC Foundation/VDMA), STARK | *OPC UA for Weihenstephan Standards (OPC 40600)* | https://reference.opcfoundation.org/specs/OPC-40600/full |
| S29 | Standard (TU München), äldre version, STARK/MEDEL | *Standard Specifications for Data Acquisition Systems in Beverage Bottling Plants*, Weihenstephan, 2000-10-02 (engelsk översättning via ProLeiT) | https://www.proleit.com/fileadmin/user_upload/english/content/solutions/Weihenstephaner_Standards_2000_ProLeiT_EN.pdf |
| S30 | OEM-sida, STARK | KHS, *KHS machine automation*, odaterad | https://www.khs.com/en/products/turnkey/electrical-engineering/khs-machine-automation |
| S31 | Integratörsartikel, MEDEL | Process and Data Automation, *PDA Provides MES on World's Fastest Bottling Lines*, odaterad (bild uppladdad 2023-03) | https://www.processanddata.com/pda-provides-mes-on-worlds-fastest-bottling-lines/ |
| S32 | OEM-utbildningsbroschyr, MEDEL | Krones Academy, *Automation Concept*, odaterad | https://www.krones.com/media/downloads/Aka_Broschuere_Automation_Concept_en.pdf |
| S33 | Pressmeddelande (Softing/INAT), MEDEL | *Software Interprets between Rockwell Automation and Siemens*, 2008-12-19 | https://www.automation.com/article/software-interprets-between-rockwell-automation-an |
| S34 | Standardsida, STARK | Weihenstephan-Standards, *Implementation Guide: Namespaces* | https://www.weihenstephan-standards.com/implementationguide_namespaces/ |
| S35 | Standard, STARK | OPC 40600 §7.5–7.8 (WSBaseStateMachineType m.fl.) | https://reference.opcfoundation.org/specs/OPC-40600/7.7 |
| S36 | OEM-sida, MEDEL | KHS, *Weihenstephan standards*, odaterad | https://www.khs.com/en/products/machines-equipment/detail/weihenstephan-standards |
| S37 | OEM-broschyr, MEDEL | Krones, *Line Management*, odaterad | https://www.krones.com/media/downloads/line_management_en.pdf |
| S38 | Peer-reviewad artikel, STARK | Castro & de Araujo, *Proposal for OEE Indicator Deployment in a Beverage Plant*, Brazilian Journal of Operations & Production Management 9(1):71–84, 2012 | https://doi.editoracubo.com.br/10.4322/bjopm.2013.006 |
| S39 | Peer-reviewad artikel, STARK (abstrakt) | Zennaro, Battini, Sgarbossa, Persona, De Marchi, *Micro downtime … San Benedetto case study*, IJQRM 35(4):965–995, 2018 | https://doi.org/10.1108/ijqrm-11-2016-0202 |
| S40 | Tidskriftsartikel, SVAG/MEDEL (abstrakt) | Oke, *Analysis of Downtime in a Typical Nigerian Multinational Bottling Company*, J. Eng. Studies and Research 26(3), 2020 (via Academia) | https://www.academia.edu/102659752/Analysis_of_Downtime_in_a_Typical_Nigerian_Multinational_Bottling_Company |
| S41 | Peer-reviewad konferensartikel, STARK (abstrakt) | Struss, *Post-Mortem Diagnosis of Bottling Plants Based on Recorded Data*, IFAC SAFEPROCESS 2009 | https://www.academia.edu/64760825/Post_Mortem_Diagnosis_of_Bottling_Plants_Based_on_Recorded_Data |
| S42 | Dataset, STARK | Tosato m.fl., *PIADE*, Zenodo, 2022-09-29 | https://zenodo.org/records/7071747 |
| S43 | Dataset, STARK | Tosato m.fl., *ALPI*, IEEE DataPort, 2020 (uppd. 2022-05-18) | https://ieee-dataport.org/open-access/alarm-logs-packaging-industry-alpi |
| S44 | Dataset, STARK | David m.fl., *Industrial Production Time-Series Dataset from a Beverage Bottling Line*, Zenodo, 2026-01-04 | https://zenodo.org/records/18146866 |
| S45 | Dataset, STARK | Sudyana, *ICS Dataset*, Zenodo, 2025-09-20 | https://zenodo.org/records/17165850 |
| S46 | Benchmark-dokumentation, STARK | HAI-CPPS v2.2, *Fault Proxies and Diagnosis*, odaterad | https://j-ehrhardt.github.io/hai-cpps-benchmark/overview/anomalies.html |
| S47 | Avhandling (abstrakt), STARK för abstrakt | de Vries, *Enhancing the productivity of a one-way bottling and packaging production line*, TU Delft, 2020-01-13 | https://resolver.tudelft.nl/uuid:0f33eba1-ab14-4712-aee0-2471849cc034 |
