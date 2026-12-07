# Parametrar och källor (demo)

Genereras av `python3 sim.py --params`. Ändra värden i `parametrar.py`, inte här.
R = `/workspace/brain/projects/research-tappningslinje.md`, V2 = `ideer-builders.md` avsnittet "# Feljägarlinjen v2 (rättad)".
Status: **KÄLLA** = står i R/S3. **KALIBRERAD** = räknad så att en källsiffra återskapas. **DESIGNVAL** = val i vår metod, inget påstående om verkligheten. **UNKNOWN** = ingen källa; värdet är ett demovärde.

| Parameter | Värde i demon | Status | Källa / kommentar |
|---|---|---|---|
| Maskinordning | Fyllare+Kapsylerare → Inspektion → B1 → Etiketterare → Kodare → B2 → Packare → B3 → Palletiserare | **KÄLLA** | V2 §2 (mermaid) efter R §2.1. S3: fyllare (fyllning+kapsylering i samma maskin) → inspektör (fyllnivå+kapsel) → etiketterare (med etikettinspektion) → Variopac-packare → palletiserare [S3, R §1]. S9/S10: inspektion (Checkmat FM-G) efter fyllaren; kodare (bläckstråle) efter etikettkontroll och före packare [S9, S10; V2 §2, COD-1 i V2 §6.1]. Blåsmaskin/matare ingår inte: V2 §2 (kopplingen blåsare→fyllare är UNKNOWN i S3; flaskor antas finnas hela tiden). |
| Fyllare+kapsylerare = ett block, ingen buffert i blocket | ja | **KÄLLA** | R §2.1 [S3, S6, S10, S12, S13] |
| Buffertar (ackumulerande transportörer) | B1 efter inspektion/fyllare, B2 efter kodare/etiketterare, B3 efter packare | **KÄLLA** | Tre ackumulerande transportörer med back-up-sensorer [S3], V2 §2 punkt 2: efter fyllare, efter etiketterare, efter packare. Vitaqua: Accutable bara efter fyllaren [S6], R §3.1. Inspektion och kodare har ingen egen buffert (V2 §2). Deras exakta läge mot transportörerna är UNKNOWN (S3 anger det inte; S9/S10 ger bara ordningen); demon följer V2-mermaiden: INS → B1 → ET och ET → KOD → B2. |
| Fyllare märkfart | 34000 fl/h, konstant fart | **KÄLLA** | R §1 Tabell 1 [S3] |
| Etiketterare märkfart | 37400 fl/h, tre steg | **KÄLLA** | R §1 Tabell 1 [S3]; tre hastighetssteg V2 §3.1 |
| Packare märkfart | 40800 fl/h, tre steg | **KÄLLA** | R §1 Tabell 1 [S3]; V2 §3.1 |
| Palletiserare märkfart | 44200 fl/h (matarsensor) | **KÄLLA** | R §1 Tabell 1 [S3]; V2 §3.1 |
| Inspektion och kodare hastighet | ingen egen gräns, släpper igenom partnerns flöde (fyllare resp. etiketterare) | **UNKNOWN** | Inga hastigheter för kodare eller inspektion i S3 (R §1, V2 §2). Demovärde. De är enheter i linjen utan ackumulering (V2 §2). |
| Back-up 1 (buffert full → maskinen före stannar direkt) | 100 % av kapaciteten | **KÄLLA** | R §3.3, V2 §3.1 [S3] |
| Buffertkapacitet | 3 min × 34000 fl/h = 1700 flaskor per buffert | **DESIGNVAL** | Verklig buffertstorlek är UNKNOWN (R §3.2). Intervallet 2–3 min kommer från R §3.2 [S2, MEDEL]; V2 §3 slumpar 2–3 min per episod. Här fast på övre kanten (3 min), eftersom 2,5 min inte rymmer S3:s 150 s tömning (se nästa rad). |
| Back-up 2 (nivå där maskinen före får starta om) | B1 142, B2 1247, B3 1430 flaskor | **KALIBRERAD** | Nivån är UNKNOWN. Räknad som kapacitet − väntetid × tömmande maskins märkfart, så att tömning från full buffert tar S3:s tid. Räkneexempel B1: 3 min-bufferten ger 1 700 − 150 s × 37 400/3 600 = 142. |
| Väntetid tömning till back-up 2 (omstart) | palletiserare 22 s, etiketterare 40 s, fyllare 150 s | **KÄLLA** | R §3.2/§3.3 [S3]. Används bara för att kalibrera back-up 2; i körningen blir väntetiderna ett resultat som testas. |
| Omstartsordning | bakifrån: palletiserare → packare → etiketterare → fyllare, varje maskin väntar tills sin buffert tömts till back-up 2 | **KÄLLA** | R §3.3, V2 §3.3 [S3]. 'Fast restart' ingår inte (V2: valfri funktion i S3). |
| Hastighetssteg: när de används | etiketterare och packare går ned utifrån hur full bufferten efter dem är (B2 resp. B3) | **KÄLLA** | S3: back-up/hastighetssensorer, tre steg, bara på etiketterare och packare (V2 §3.1). Kodaren sitter mellan etiketterare och B2 utan egen buffert; etiketterarens fart styrs ändå av B2 (S3: utgångsbanan efter etiketteraren). Hur inloppssensorn styr farten (S3: 'mäter flaskor före maskinen') är UNKNOWN och modelleras inte: flödet är min(maskinens fart, tillgängliga flaskor). |
| Medelfart | 80% av märkfart, när bufferten passerat back-up 2 | **UNKNOWN** | V2 §3.1: andel av märkfart för medel/långsam är UNKNOWN (KALIBRERAD i planen, ej gjord). Demovärde. Nivån 'back-up 2 OFF → medel': S3 via V2 §3.1. |
| Långsam fart | 50% av märkfart, halvvägs mellan back-up 2 och full | **UNKNOWN** | Samma som ovan. Nivån halvvägs är ett demovärde. |
| Stopp vid fullt, start vid back-up 2 (hysteres) | ja | **KÄLLA** | R §3.3 [S3]: stoppar vid back-up 1, startar när banan tömts till back-up 2 |
| Maskinen tömmer det som finns kvar innan den stannar | modelleras inte | **UNKNOWN** | S3 nämner det (V2 §3.1); mängd UNKNOWN. |
| Tillstånd | Execute, Held/EquipmentFailure, Suspended/Lack, Suspended/Tailback, Unholding, Unsuspending | **KÄLLA** | PackML [S27] och Weihenstephan-delstater [S28], R §3.4. Bara de som scenariot behöver; Holding/Suspending-övergångarna hoppas över (tid UNKNOWN). |
| Lack = inget kommer in, Tailback = utgången full | så tolkat | **UNKNOWN** | S28:s egen text för Tailback säger 'inlet of the machine' (R §3.4, V2 §4 UNKNOWN (a)). Demon använder Tailback för blockering vid utgången, samma betydelse som V2 §6.1 (t.ex. fyllare: Tailback när buffert 1 är full). |
| Tid i Unholding/Unsuspending | 3 s | **UNKNOWN** | S27 har tillstånden men ingen tid. Demovärde. |
| Felvaraktighet kodare | 6 min | **DESIGNVAL** | V2 §7.6: 3–10 min. Kodarstopp i S38 var 245/273 min och återskapas inte. |
| Felvaraktighet palletiserare | 10 min | **DESIGNVAL** | V2 §7.6: 3–10 min. S3:s huvudexempel är just palletiserarstopp (Figur 8, V2 §6.1 PAL-1); varaktighet per stopp i S3 är UNKNOWN. 10 min så att kedjan (buffertar fylls, fartsteg, fyllaren stannar) och omstarten 22/40/150 s ryms i demon. |
| Normal drift före felet | 2 min | **DESIGNVAL** | V2 §7.6: 2 min före/efter |
| Tidssteg / loggintervall | 1 s | **DESIGNVAL** | V2 §7.6 |
| Kodarfelets orsak | ospecificerad (EquipmentFailure) | **KÄLLA** | COD-1 i V2 §6.1: Held/EquipmentFailure; kodarens egna signaler UNKNOWN |
| Palletiserarfelets orsak | ospecificerad (EquipmentFailure) | **KÄLLA** | PAL-1 i V2 §6.1: spridningseffekten är S3:s huvudexempel (Figur 8). Orsak och palletiserarens egna signaler: UNKNOWN. |
| Effektivitet hittills | producerat ÷ (34 000/h × tid) | **UNKNOWN** | Egen uträkning för vyn. S3 beskriver 86,81 % som andel av kapaciteten (V2 §3.4), exakt definition UNKNOWN. |
| Klockan 10:00:00 vid start | kosmetisk | **DESIGNVAL** | Bara för att ge vyn en läsbar klocka. |
| Flaskornas rörelse i 2D-vyn | kosmetisk, hastighet ∝ flöde | **DESIGNVAL** | Ingen flaskposition modelleras, bara antal. |
