---
name: rigenera-case
description: Rigenera STEP e STL del case OVMS da OVMS_case.py (fondo, coperchio capovolto, pulsanti, assiemi). Usala dopo ogni modifica al sorgente parametrico o quando l'utente chiede di esportare i file per la stampa o il CAD.
---

# Rigenerare STEP e STL

1. Controlla l'ambiente: `python -c "import cadquery; print(cadquery.__version__)"` (testato con 2.8).
2. Genera in una cartella temporanea, non direttamente nelle cartelle definitive:
   ```bash
   python OVMS_case.py out
   ```
   Deve stampare l'ingombro e le quote Z (PCB, divisione, cielo, lunghezza pulsante). Leggile e confrontale con
   quelle attese: un valore strano spesso è un parametro sbagliato.
3. Se un `fillet` o un'operazione booleana fallisce, correggi la geometria (raggio più piccolo, ordine delle
   operazioni). Non togliere il raccordo senza dirlo.
4. Copia nelle cartelle definitive solo dopo `controllo-collisioni` con esito 0:
   - `out/OVMS_case_fondo.step|stl`, `out/OVMS_case_coperchio.step|stl`, `out/OVMS_case_pulsante.step`,
     `out/OVMS_case_pulsante_x2.stl`, `out/OVMS_case_assieme.step` → `STEP/` e `STL/`.
5. Assieme con il PCB: unisci `OVMS_case_assieme.step` e `strumenti/_pcb_assemblato.step` (scritto da
   `check.py`) in `OVMS_case_assieme_con_PCB.step` e comprimilo in `STEP/OVMS_case_assieme_con_PCB.step.zip`.
6. Controlla che l'STL del coperchio sia capovolto (zmin = 0 sul cielo) e che i file non siano vuoti.

Riporta: ingombro, quote Z, file rigenerati, eventuali avvisi di CadQuery/OCC.
