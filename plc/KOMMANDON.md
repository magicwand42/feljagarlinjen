# Kommandolista för Antons PC (steg 2, version 5, körning steg2e)

Skriven 2026-12-07 (Europe/Stockholm) av Linjebyggaren. Ett kommando i taget, Anton säger ja eller nej till varje. Allt körs i **ett och samma PowerShell-fönster** (vanlig användare, inte administratör).

**Vi börjar på K1.** Bygget steg2d är klart (`RESULTAT|BYGGE_OK|fel=0`, `bygglogg_steg2_20261207_134637.txt`). Projektet ligger kvar på PC:n. Inget nytt bygge och ingen ny uppackning av allt.

Det här är **försök 2 i körfasen**. Försök 1 var namnbytet, som stoppade med `Operation cancelled by user.` i `app.rename` (`bytnamnlogg_steg2_20261207_140529.txt`, samma fel som första gången namnbytet kördes). Namnbytet hoppas över helt. Ett misslyckande till betyder paus och avstämning med Anton innan nästa försök (beslut 2026-12-07 13:41).

**Manuellt steg 0 (Anton):** *CODESYS Control Win V3 x64* är startad (ikonen i aktivitetsfältet → Start PLC).

---

## K1. Kopiera skriptfixen och kontrollera SHA256

Chief: CopyFromBox `/workspace/feljagarlinjen/plc/paket/feljagarlinjen_plc_steg2e.zip` → `C:\Users\USER\Downloads\feljagarlinjen_plc_steg2e.zip` (ny fil, nytt namn; steg2d-paketet skrivs inte över). Sedan i PowerShell:

```powershell
$ErrorActionPreference = "Stop"
$zip = "C:\Users\USER\Downloads\feljagarlinjen_plc_steg2e.zip"
$want = "SHA256_PLACEHOLDER"
$h = (Get-FileHash $zip -Algorithm SHA256).Hash
if ($h -ne $want) { "SHA256 FEL: $h"; return }
$dst = "C:\Users\USER\Documents\Feljagarlinjen\plc\codesys"
$tmp = Join-Path $env:TEMP ("fjl_steg2e_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
Expand-Archive -Path $zip -DestinationPath $tmp
Copy-Item -Path (Join-Path $tmp "plc\codesys\*.py") -Destination $dst -Force
"SHA256 OK. Kopierade:"; Get-ChildItem $dst -Filter *.py | Select-Object Name,Length,LastWriteTime
```

Ändrar: skriver över bara de Python-filer som ligger i zipen, i den redan uppackade `...\plc\codesys\`. Rör inte ST-filerna, inte projektet och inte PLC:n. `Expand-Archive` går till en ny temp-mapp (inget `-Force` mot Documents).
Förväntat: `SHA256 OK. Kopierade:` och tre `.py` i `codesys` (körskriptet, gemensamma hjälpfunktioner, och det avstängda namnbytesskriptet så att ett gammalt kommando inte kan döpa om appen igen). Står `SHA256 FEL:`: stoppa.

---

## K2. Kör båda scenarierna, med provläsning (ca 35 min)

**Varning: Detta kommando laddar ned FeljagarApp-koden som Application och ersätter den app som nu finns på SoftPLC:n under namnet Application.** Andra appar med annat namn raderas inte (`delete_foreign_apps=False`). Antons ja till just det här kommandot är godkännandet.

```powershell
$env:FJL_TILLAT_STANDARDNAMN = "ja"
$p = Start-Process -FilePath "C:\Program Files\CODESYS 3.5.22.50\CODESYS\Common\CODESYS.exe" -ArgumentList '--profile="CODESYS V3.5 SP22 Patch 5"','--runscript="C:\Users\USER\Documents\Feljagarlinjen\plc\codesys\fjl2_kor_scenarier.py"','--noUI' -Wait -PassThru
"EXITKOD: " + $p.ExitCode
Remove-Item Env:FJL_TILLAT_STANDARDNAMN -ErrorAction SilentlyContinue
```

Ändrar: laddar ned applikationen `Application` till Control Win och startar den. Skriver `GVL_Run.iScenario` och `GVL_Run.xStart`. Läser `GVL_Log` efter varje körning och skriver `...\plc\bevis\plc_kodare_<tid>.csv`, `plc_pall_<tid>.csv` och `korlogg_steg2_<tid>.txt` på PC:n (PLC:n skriver ingen fil).
Skriptet läser först `GVL_Log.sProbe` och stoppar inom sekunder om en STRING inte läses tillbaka som `PROBE,1` (`STEG|probe_strang|FEL`), innan någon lång körning startat.
Förväntat: `EXITKOD: 0`. `1` = stoppade med känd orsak, `2` = oväntat API-fel (samma typ som namnbytet). Vid `1` eller `2`: kör K3 och säg till chief. Inget mer.

Om runtime frågar efter inloggning (UNKNOWN om den gör det): stoppa, säg till chief; då behövs `FJL_PLC_USER` / `FJL_PLC_PASS` i samma fönster (lösenordet skrivs inte till fil).

---

## K3. Visa loggen (bara läsning)

```powershell
Get-ChildItem "C:\Users\USER\Documents\Feljagarlinjen\plc\bevis\korlogg_steg2_*.txt" | Sort-Object LastWriteTime | Select-Object -Last 1 | Get-Content
```

Ändrar: inget. Förväntat (utdrag): `APPLIKATION|Application`, `LOGIN|parametrar|OnlineChangeOption.Never|delete_foreign_apps=False|...`, `STEG|login_ladda_ned|OK`, `STEG|probe_strang|OK`, `PROBE|...`, rader `LOPER|kodare|steg=...`, `CSV|...|plc_kodare_...`, samma för `pall`, och `RESULTAT|KORNING_OK|2/2 CSV hamtade`.

---

## K4. (chief) Kopiera tillbaka CSV och logg

CopyToBox: `C:\Users\USER\Documents\Feljagarlinjen\plc\bevis\` (`korlogg_steg2_*.txt`, `plc_kodare_*.csv`, `plc_pall_*.csv`) → `/workspace/feljagarlinjen/plc/bevis/pc/`.
Ändrar: inget på PC:n.

Därefter jämför Linjebyggaren på boxen (förväntat `9/9` och `15/15` med PLC-tolerans, `JAMFORELSE.md`).

---

**Om något går fel:** kör inget mer, hämta loggen via K3 och chief. Skripten tar aldrig bort något och försöker aldrig om.


## HISTORIK (kör inte, bara bakgrund)

# Kommandolista för Antons PC (steg 2, version 4, paket steg2d)

Skriven 2026-12-07 (Europe/Stockholm) av Linjebyggaren. Ett kommando i taget, Anton säger ja eller nej till varje. Allt körs i **ett och samma PowerShell-fönster** (vanlig användare, inte administratör).

Det här är **försök 1** enligt Antons beslut 2026-12-07 13:41 (`/workspace/brain/decisions.md`): första bygget görs utan fillogg. Misslyckas två försök i rad pausar vi och stämmer av med Anton innan nästa.

Vad som ändrats sedan steg2c: SysFile och SysTypes2 är borta (ST och byggskript). Bygget lägger bara in **Standard**, som redan bevisats lösas upp. PLC:n skriver ingen fil; loggraderna ligger i minnet (`GVL_Log`) och körskriptet läser dem. Anteckning om SysFile: `ANTECKNING_SYSFILE.md`.

---

## BYGGE: 4 kommandon (försök 1)

Läget på PC:n just nu (enligt chief): ett halvfärdigt `C:\Users\USER\Documents\CODESYS\Feljagarlinjen.project` och en gammal uppackning `C:\Users\USER\Documents\Feljagarlinjen` finns kvar. Kommando 2 flyttar båda undan med tidsstämpel. Inget raderas.

**Manuellt steg 0 (Anton):** *CODESYS Control Win V3 x64* behöver inte vara startad för bygget (bygget rör inte PLC:n).

### 1. (chief + bara läsning) Kopiera paketet och kontrollera SHA256
Chief: CopyFromBox `/workspace/feljagarlinjen/plc/paket/feljagarlinjen_plc_steg2d.zip` → `C:\Users\USER\Downloads\feljagarlinjen_plc_steg2d.zip` (ny fil, nytt namn). Sedan i PowerShell:
```powershell
$h = (Get-FileHash "C:\Users\USER\Downloads\feljagarlinjen_plc_steg2d.zip" -Algorithm SHA256).Hash; if ($h -eq "BD09DFB7171271230A460A79449B11CBA120719D24E1EA633AC45F5104D4DC3B") { "SHA256 OK" } else { "SHA256 FEL: $h" }
```
Ändrar: inget. Förväntat: `SHA256 OK`. Annars: stoppa.

### 2. Flytta undan det gamla projektet och den gamla uppackningen (inget raderas)
```powershell
$ErrorActionPreference = "Stop"; $s = Get-Date -Format "yyyyMMdd_HHmmss"; $d = "C:\Users\USER\Documents"; try { if (Test-Path "$d\Feljagarlinjen") { Rename-Item -LiteralPath "$d\Feljagarlinjen" -NewName "Feljagarlinjen_gammal_$s" }; Get-ChildItem "$d\CODESYS\Feljagarlinjen*" | Where-Object { $_.Name -notlike "*_gammal_*" } | ForEach-Object { Rename-Item -LiteralPath $_.FullName -NewName ($_.Name -replace "Feljagarlinjen","Feljagarlinjen_gammal_$s") }; "KLART. Kvar med det namnet:"; Get-ChildItem "$d\Feljagarlinjen","$d\CODESYS\Feljagarlinjen.project" -ErrorAction SilentlyContinue | Select-Object FullName } catch { "FEL: $_" }
```
Ändrar: byter namn på `Documents\Feljagarlinjen` (om den finns) och på alla `Documents\CODESYS\Feljagarlinjen*` (projektet och eventuella sidofiler) till `..._gammal_<tid>`. Bara namnbyten med `Rename-Item`, utan `-Force`: avbryter om målnamnet finns. Rör inga andra projekt (filtret tar bara namn som börjar med `Feljagarlinjen`).
Förväntat: `KLART. Kvar med det namnet:` följt av en tom lista. Står något kvar eller `FEL:`: stoppa.

### 3. Packa upp och bygg (ca 1–3 min)
```powershell
$ErrorActionPreference = "Stop"; try { Expand-Archive -Path "C:\Users\USER\Downloads\feljagarlinjen_plc_steg2d.zip" -DestinationPath "C:\Users\USER\Documents\Feljagarlinjen"; $p = Start-Process -FilePath "C:\Program Files\CODESYS 3.5.22.50\CODESYS\Common\CODESYS.exe" -ArgumentList '--profile="CODESYS V3.5 SP22 Patch 5"','--runscript="C:\Users\USER\Documents\Feljagarlinjen\plc\codesys\fjl2_bygg_projekt.py"','--noUI' -Wait -PassThru; "EXITKOD: " + $p.ExitCode } catch { "FEL: $_" }
```
Ändrar: skapar `Documents\Feljagarlinjen\plc\st\` (25 `.st`) och `...\plc\codesys\` (4 `.py`) utan `-Force`, startar sedan CODESYS utan fönster, skapar `Documents\CODESYS\Feljagarlinjen.project` och en logg i `...\plc\bevis\`. Inget på PLC:n, inget annat projekt rörs.
Förväntat: `EXITKOD: 0`. `1` = byggfel, `2` = stoppade före bygget.

### 4. Visa loggen (bara läsning)
```powershell
Get-ChildItem "C:\Users\USER\Documents\Feljagarlinjen\plc\bevis\bygglogg_steg2_*.txt" | Sort-Object LastWriteTime | Select-Object -Last 1 | Get-Content
```
Ändrar: inget. Förväntat (utdrag): `BIBLIOTEK_TILLAGT|platshallare|Standard|...` och **inga** rader om SysFile eller SysTypes, `BIBLIOTEK_REF|#Standard|...|qualified_only=False`, 25 `STEG|objekt_...|OK`, `STEG|bygg|OK` och sist `RESULTAT|BYGGE_OK|fel=0`.
Chief kopierar sedan loggen med CopyToBox till `/workspace/feljagarlinjen/plc/bevis/pc/` (ändrar inget på PC:n).

Därefter är bygget klart. Vid `EXITKOD` 1 eller 2: kör inget mer, räkna det som ett misslyckat försök och säg till chief.

---

## EFTER ETT LYCKAT BYGGE (körfasen, egna ja)

### K1. Vilka appar finns redan på runtime? (bara läsning)
```powershell
Get-ChildItem "C:\ProgramData\CODESYS\CODESYSControlWinV3x64" -Recurse -Depth 4 -Include *.app -ErrorAction SilentlyContinue | Select-Object FullName,LastWriteTime
```
Ändrar: inget. **UNKNOWN:** att appar sparas som `.app` på just den här platsen. Finns en app som heter `Application`, eller är listan tom och Anton vet att något körs på runtime → K2. Bara om listan visar appar och ingen heter `Application` → K3.

### K2. (standardvägen) Byt appens namn i det nya projektet till FeljagarApp
```powershell
$p = Start-Process -FilePath "C:\Program Files\CODESYS 3.5.22.50\CODESYS\Common\CODESYS.exe" -ArgumentList '--profile="CODESYS V3.5 SP22 Patch 5"','--runscript="C:\Users\USER\Documents\Feljagarlinjen\plc\codesys\fjl2_byt_appnamn.py"','--noUI' -Wait -PassThru; $p.ExitCode; Get-ChildItem "C:\Users\USER\Documents\Feljagarlinjen\plc\bevis\bytnamnlogg_steg2_*.txt" | Sort-Object LastWriteTime | Select-Object -Last 1 | Get-Content
```
Ändrar: döper om applikationen i `Feljagarlinjen.project` och sparar. Förväntat: `0`, `RESULTAT|NAMN_BYTT|FeljagarApp`. Misslyckas det: stoppa.

### K3. (bara om K1 visade att ingen app heter `Application`) Tillåt standardnamnet
```powershell
$env:FJL_TILLAT_STANDARDNAMN = "ja"
```
Ändrar: en miljövariabel i fönstret. Tas bort i K6.

### K4. (bara om runtime frågar efter inloggning) Användare för PLC:n
```powershell
$env:FJL_PLC_USER = "<ditt PLC-användarnamn>"; $env:FJL_PLC_PASS = Read-Host "PLC-losenord"
```
Ändrar: två miljövariabler i fönstret. Lösenordet skrivs inte till fil. Tas bort i K6.

### K5. Ladda ned, provläs och kör båda scenarierna (ca 35 min)
```powershell
$p = Start-Process -FilePath "C:\Program Files\CODESYS 3.5.22.50\CODESYS\Common\CODESYS.exe" -ArgumentList '--profile="CODESYS V3.5 SP22 Patch 5"','--runscript="C:\Users\USER\Documents\Feljagarlinjen\plc\codesys\fjl2_kor_scenarier.py"','--noUI' -Wait -PassThru; $p.ExitCode; Get-ChildItem "C:\Users\USER\Documents\Feljagarlinjen\plc\bevis\korlogg_steg2_*.txt" | Sort-Object LastWriteTime | Select-Object -Last 1 | Get-Content
```
Ändrar: laddar ned applikationen till Control Win **bredvid** befintliga applikationer (login med "radera andra appar" = nej) och startar den. Skriver `GVL_Run.iScenario` och `GVL_Run.xStart`. Läser `GVL_Log` efter varje körning och skriver `...\plc\bevis\plc_kodare_<tid>.csv` och `plc_pall_<tid>.csv` på PC:n (PLC:n skriver ingen fil) samt `korlogg_steg2_<tid>.txt`.
Skriptet läser först `GVL_Log.sProbe` och stoppar inom sekunder om en STRING inte läses tillbaka som `PROBE,1` (`STEG|probe_strang|FEL`), innan någon lång körning startat. Förväntat: `0`, `RESULTAT|KORNING_OK|2/2 CSV hamtade`. `1` = stoppade med känd orsak, `2` = oväntat API-fel.

### K6. Ta bort miljövariablerna ur fönstret
```powershell
Remove-Item Env:FJL_PLC_PASS,Env:FJL_PLC_USER,Env:FJL_TILLAT_STANDARDNAMN -ErrorAction SilentlyContinue
```

### K7. (chief) Kopiera tillbaka till boxen
CopyToBox: `...\plc\bevis\` (`korlogg_steg2_*.txt`, `plc_kodare_*.csv`, `plc_pall_*.csv`) → `/workspace/feljagarlinjen/plc/bevis/pc/`.

### K8. (Linjebyggaren, på boxen) Jämför
```bash
cd /workspace/feljagarlinjen/plc
python3 box/compare.py kodare bevis/box/sim_kodare.csv bevis/pc/plc_kodare_*.csv
python3 box/compare.py pall   bevis/box/sim_pall.csv   bevis/pc/plc_pall_*.csv
```
Förväntat: `RESULTAT: 9/9 OK (PLC-tolerans)` resp. `15/15 OK (PLC-tolerans)`. Kriterier: `JAMFORELSE.md`.

---

**Om något går fel:** kör inget mer, hämta loggen via chief. Skripten tar aldrig bort något och försöker aldrig om.
