---
name: anteprime
description: Genera le anteprime PNG del case OVMS (chiuso, esploso, fondo, coperchio interno, sezioni su SMA, LED/pulsanti e viti) e le controlla a vista. Usala dopo ogni modifica che cambia l'aspetto o quando l'utente chiede immagini del case.
---

# Anteprime del case

1. Prerequisiti: STEP rigenerati e `strumenti/_pcb_assemblato.step` aggiornato (lo scrive `check.py`). Un
   assemblato vecchio mostra componenti o modem della revisione precedente: controlla la data del file.
2. Da `strumenti/`: `python render.py <cartella_out>` (tutte) oppure `python render.py <out> 3 7 8` (solo alcune).
   Rendering offscreen con VTK: serve EGL o OSMesa.
3. **Guarda ogni PNG** prima di consegnarlo:
   - le sezioni devono mostrare l'interno (camera dal lato giusto del taglio);
   - nell'esploso non devono comparire viti o parti che non esistono più;
   - le diciture sul coperchio non devono sovrapporsi (LED / RESET / BOOT);
   - il modem e i connettori devono essere quelli della revisione attuale.
4. Elenco atteso: `anteprima_1_chiuso_connettori`, `_2_chiuso_microSD`, `_3_esploso`, `_4_fondo`,
   `_5_coperchio_interno`, `_6_sezione` (SMA), `_7_sezione_LED_pulsanti`, `_8_sezione_fissaggio`.
5. Copia in `anteprime/` sostituendo le vecchie.

Riporta quali anteprime hai rigenerato e cosa mostrano di nuovo.
