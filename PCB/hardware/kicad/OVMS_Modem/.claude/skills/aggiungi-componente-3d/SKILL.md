---
name: aggiungi-componente-3d
description: Aggiunge o sostituisce un componente sulla scheda OVMS Modem con footprint locale e modello 3D copiato in 3dmodels con percorso relativo. Usala per ogni nuovo componente, cambio di footprint o cambio di modello 3D.
---

# Aggiungere un componente con il suo modello 3D

1. **Scheda tecnica**: trova il codice esatto del componente e la sua scheda tecnica aggiornata.
   Controlla piazzola consigliata, piedinatura, altezza e aree vietate.
2. **Simbolo** in `OVMS.kicad_sym` se manca. Numeri dei pin come nella scheda tecnica.
3. **Footprint**:
   - standard KiCad: va bene il nome di libreria ufficiale (`Capacitor_SMD:C_0603_1608Metric`…);
   - speciale: copia locale in `OVMS.pretty/` (richiamato come `OVMS:<nome>`).
4. **Modello 3D** — sempre prima del piazzamento:
   - copia lo STEP in `3dmodels/` (dalla libreria ufficiale KiCad o dal sito del produttore);
   - nel footprint imposta `(model "${KIPRJMOD}/3dmodels/<nome>.step" …)`;
   - regola spostamento e rotazione finché il modello coincide con i pad.
5. Segui la skill `modifica-sicura-kicad` per scrivere su schematico e PCB.
6. **Piazzamento**: lato TOP, fuori dalle aree vietate di J4, lontano dalle linee RF se non c'entra.
7. **Verifiche**:
   ```bash
   grep -n '(model "' OVMS_Modem.kicad_pcb | grep -v 'KIPRJMOD}/3dmodels/'   # nessun risultato
   ```
   ogni file citato esiste in `3dmodels/`; anteprima 3D controllata; DRC ed ERC rilanciati.
8. Annota in `LEGGIMI.md`: componente, codice, origine del footprint e del modello.

Se sostituisci un modello, lascia il vecchio in `3dmodels/` solo se è ancora usato; altrimenti chiedi
all'utente prima di toglierlo.
