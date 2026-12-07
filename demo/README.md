# Feljägarlinjen – demo (simulering + 2D-vy)

Detta är en **demo** av linjen, inte blindtestet. Inga `DONT_READ_`-filer, ingen CODESYS. Allt körs på Linux med Python.

Linje (V2 §2, research §2.1): Fyllare+Kapsylerare → Inspektion → buffert 1 → Etiketterare → Kodare → buffert 2 → Packare → buffert 3 → Palletiserare.

Två scenarier, båda med 2 min normal drift först:
1. **Kodarstopp** (6 min): kodaren stannar, etiketteraren blockeras (ingen buffert emellan), buffert 1 fylls, fyllare och inspektion stannar; packare och palletiserare svälter. Sedan återstart bakifrån.
2. **Palletiserarstopp** (10 min): palletiseraren stannar, stoppet sprids bakåt med **stegvis inbromsning** (packare och sedan etiketterare: snabb → medel → långsam → stopp, S3). Omstart bakifrån med väntetiderna 22 / 40 / 150 s.

## Se resultatet utan att köra något
- `linjen.html` – dubbelklicka. Fungerar offline (inga CDN:er, inga externa anrop). Välj scenario med knapparna, spela/paus, dra i reglaget, välj fart.
- `feljagarlinjen_kodarstopp.mp4` (48 s, 1280×720) och `feljagarlinjen_kodarstopp.gif`.
- `feljagarlinjen_palletiserarstopp.mp4` (54 s, 1280×720) och `feljagarlinjen_palletiserarstopp.gif`.
- `skarmbild_kodarstopp.png` – t = 400 s, hela linjen står efter kodarstopp.
- `skarmbild_inbromsning.png` – t = 470 s, palletiseraren står och etiketteraren saktar in (medel/långsam syns i bild och logg).

## Köra själv
```bash
cd /workspace/feljagarlinjen/demo
python3 -m pytest -v test_sim.py        # 7 tester: massbevarande, stopp- och omstartsordning, S3:s fartsteg och 22/40/150 s
python3 sim.py                          # skriver larmloggen för båda scenarierna
python3 sim.py --kodare                 # bara kodarstopp
python3 sim.py --pall                   # bara palletiserarstopp
python3 sim.py --params > PARAMETRAR.md # tabell med källa för varje parameter
python3 build_html.py                   # bygger linjen.html (båda spåren inbäddade)
pip install playwright && python3 render_video.py   # mp4 + gif + skärmbilder; använder Google Chrome på boxen
```

## Filer
| Fil | Vad |
|---|---|
| `parametrar.py` | Alla siffror och deras status/källa på ett ställe. Ger både simuleringen och `PARAMETRAR.md`. |
| `sim.py` | Tidsstegad modell (1 s/steg, flaskor som antal). Tillstånd per maskin, buffertar med back-up 1/2, hastighetssteg, omstart. |
| `viewer.html` | 2D-vy (canvas). `build_html.py` bäddar in båda scenarierna i `linjen.html`. |
| `test_sim.py` | Tester som körs mot simuleringen. |
| `render_video.py` | Chrome headless: en bildruta per simulerat steg, 20 bilder/s, ffmpeg till mp4 och gif. |

## Hur modellen fungerar (kort)
- Varje maskin tar flaskor ur bufferten före sig och lägger dem i bufferten efter. Flöde = min(maskinens fart, flaskor som finns). Inspektion och kodare har ingen egen buffert (V2 §2) och släpper igenom partnerns flöde.
- Buffert full (back-up 1) → maskinen före stannar direkt. Maskinen får starta först när bufferten tömts till back-up 2 [S3]. Det ger omstart bakifrån.
- Etiketterare och packare går ned till medel och sedan långsam när bufferten efter dem fylls [S3]. Fyllaren har konstant fart och stannar direkt.
- Står kodaren, blockeras etiketteraren genast (ingen ackumulering emellan).

## Ärligt om gränserna
- Efter stoppet tar det 150 s innan fyllaren startar. Det är kalibrerat (back-up 2 är räknad från S3:s 150 s), så det är ingen oberoende validering. Det oberoende är att tiderna 22/40/150 s uppstår i rätt ordning och att summan hamnar inom ±10 % av S3:s 212 s (DESIGNVAL, V2 §3.4).
- Inspektionens och kodarens exakta läge mot transportörerna är UNKNOWN (V2 §2); demon följer V2-mermaiden (INS → B1 → ET, ET → KOD → B2).
- Alla UNKNOWN-värden står i `PARAMETRAR.md` med status. De är demovärden, inga påståenden om verkliga linjer.
