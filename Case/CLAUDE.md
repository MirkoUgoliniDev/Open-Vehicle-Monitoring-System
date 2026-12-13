# CLAUDE.md — Case OVMS Mainboard

Guida per Claude Code sul progetto del **contenitore** della mainboard OVMS (ESP32-S3 + scheda modem
OVMS_Modem su JP1). Rispondi all'utente in **italiano**, con frasi semplici. Nomi di file, parametri,
riferimenti di componenti e net restano come sono nel progetto.

## Cos'è

Case in due gusci, **fondo** e **coperchio**, più **2 pulsanti** stampati, per auto. È un modello parametrico in
**CadQuery 2.x**: tutto nasce da `OVMS_case.py`, mentre STEP, STL e anteprime sono file generati.

- Cartella di lavoro: `Case/` dentro il repository.
- PCB di riferimento: `..\PCB\hardware\kicad\OVMS_Mainboard\OVMS_Mainboard.kicad_pcb` e i suoi
  modelli 3D in `OVMS.3dshapes\`. **La fonte di verità per posizioni e quote è il PCB**, non questo file.
- I valori qui sotto sono stati letti dal PCB il 12/12/2026 (rev. con modem su JP1 e LED D11 in fila
  con S1/S2). Se il PCB cambia, valgono il PCB e `LEGGIMI.md`, e questo file va aggiornato.

## Struttura della cartella

| Percorso | Cosa contiene | Chi lo scrive |
|---|---|---|
| `OVMS_case.py` | Sorgente parametrico: parametri in testa, `make_base()`, `make_lid()`, `make_plunger()` | a mano |
| `STEP/` | Fondo, coperchio, pulsante, assieme, assieme con PCB (`.step.zip`) | generato |
| `STL/` | Fondo (dritto), coperchio (**già capovolto**), pulsante (stampare 2 pezzi) | generato |
| `anteprime/` | Render 1-8 (chiuso, esploso, fondo, coperchio interno, 3 sezioni) | generato |
| `strumenti/` | `parse.py` (footprint dal PCB → `fps.json`), `tht.py` (pin THT e via → appoggi), `check.py` (collisioni), `render.py` (anteprime) | a mano |
| `LEGGIMI.md` | Documentazione per l'utente: com'è fatto, minuteria, stampa, montaggio | a mano |

Non modificare a mano STEP, STL o PNG: si rigenerano con la skill `rigenera-case`.

## Sistema di riferimento

- **X/Y**: coordinate del PCB con origine nell'angolo in basso a sinistra del contorno.
  Conversione da KiCad: **X = X_kicad − 108,00**, **Y = 139,02 − Y_kicad**.
- **Z**: 0 sotto il fondo del case. PCB: faccia inferiore a 8,5 mm, superiore a 10,1 mm.
- Linea di divisione fondo/coperchio a **6,5 mm sopra il PCB** (z 16,6), sull'asse dei tre SMA.
- Cielo interno a 19 mm sopra il PCB (z 29,1), esterno a z 31,6.

## Dati del PCB oggi (case coordinates)

| Elemento | Valore |
|---|---|
| Scheda | 87,05 × 117,22 mm, raccordi R3, rientro microSD sul bordo basso (x 8,5-22,5, profondo 2,7) |
| Fori H1-H4 | Ø 3,1 a (4; 4), (83,05; 4), (4; 113,22), (83,05; 113,22) |
| Lato destro | J10 Micro-Fit 12V, RJ12 J11 CAN3 / J9 CAN2 / J2 CAN1, SMA RF3 WIFI / RF1 GPS / RF2 LTE (asse a 6,5 mm sopra il PCB) |
| Lato basso | microSD J7 (centro x 16), S1 RESET (39,25; 4,77), S2 BOOT (45,75; 4,77) |
| LED D11 | WS2812B-2020 a (32,75; 4,77): in fila con S1/S2, passo 6,5 mm |
| Modem | scheda OVMS_Modem su JP1 (zoccoli 4,3 mm), parte più alta a ~15,6 mm sopra il PCB |

## Regole fisse dell'utente

1. **Fissaggio a vite passante, niente distanziali o torrette metalliche.** Fondo con 4 torrette
   stampate e **inserti a caldo M3 in ottone**. Il coperchio ha 4 **colonne che scendono fino a battuta sul PCB**.
   La vite **M3x16 DIN 912** entra dall'alto, molto incassata (11,5 mm), attraversa colonna e PCB e
   stringe nell'inserto: chiude il case e blocca il PCB tra colonna e torretta. Tra coperchio e fondo
   resta una luce di 0,2 mm (`LID_GAP`): il serraggio deve andare sul PCB, non sulle pareti.
2. **LED, RESET e BOOT in fila** in un **unico blocco guide** con tre fori. La guida di luce è da 3,0 mm,
   in un foro da 3,2 mm (`LP_BORE`), e il tubo opaco scende fino a 0,45 mm dal LED.
3. **Aperture ricavate dai modelli 3D reali** dei connettori, mai stimate a occhio.
4. **0 collisioni** tra case e PCB assemblato, verificate con `strumenti/check.py` dopo ogni modifica geometrica.
5. **Uso in auto**: materiale consigliato ASA, pareti 2,5 mm, aerazione a camino, alette di fissaggio.
6. **Stampabile senza supporti**: fondo dritto, coperchio capovolto, nessuno sbalzo oltre 45°
   se non è un ponte corto.
7. Documentazione in italiano: ogni modifica aggiorna `LEGGIMI.md` e, se servono, le anteprime.
8. **Non fare commit né push** senza chiedere all'utente: il case sta nella stessa repository di PCB e
   firmware, e il commit lo coordina chi gestisce la produzione.

Le scelte che hanno portato al case attuale, con i loro valori, sono nella rule `scelte-di-progetto`: non cambiarle senza una richiesta esplicita dell'utente.

## Flusso di lavoro tipico

1. Se il PCB è cambiato: skill `sincronizza-con-pcb`.
2. Modifica i parametri o le funzioni in `OVMS_case.py`.
3. Skill `rigenera-case` (STEP e STL).
4. Skill `controllo-collisioni`: deve dare `collisioni: 0`.
5. Skill `anteprime`: guarda davvero i PNG prima di dire che va bene.
6. Skill `aggiorna-leggimi`.
7. Per modifiche importanti: skill `revisione-indipendente`.

## Ambiente

- `pip install cadquery` (versione 2.8 testata). Per i render offscreen serve VTK con EGL o OSMesa.
- Gli script di `strumenti/` si lanciano **da dentro** `strumenti/` e vogliono i modelli 3D del PCB
  copiati in `strumenti/models/`. Il LED D11 ha solo un `.wrl` nella libreria KiCad: nel controllo si usa un
  blocchetto 2 × 2 × 0,84 mm con lo stesso nome.
- Nei modelli 3D di KiCad la rotazione (`rotate`) si applica con angoli **negati**, prima dell'`offset`
  e poi la posa del footprint. `check.py` lo fa già: non cambiarlo.
- Generazione completa: circa 1,5 minuti. Controllo collisioni: circa 3-5 minuti, perché il modello del
  modem è grande. Le anteprime richiedono qualche minuto ciascuna.
