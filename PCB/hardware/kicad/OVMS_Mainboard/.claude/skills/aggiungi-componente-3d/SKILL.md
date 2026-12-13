---
name: aggiungi-componente-3d
description: Aggiunge o sostituisce un componente sulla OVMS Mainboard con codice LCSC verificato, simbolo e impronta locali e modello 3D copiato in OVMS.3dshapes con percorso relativo. Usala per ogni nuovo componente, cambio di impronta o cambio di modello 3D.
---

# Aggiungere un componente con il suo modello 3D

1. **Scelta del componente**: codice del produttore esatto, scheda tecnica aggiornata, codice **LCSC**
   verificato su lcsc.com/jlcpcb.com (giacenza, Basic/Extended, data). Preferisci parti Basic e,
   sull'alimentazione, qualificate AEC-Q200/AEC-Q101 se disponibili.
2. **Simbolo** in `OVMS.kicad_sym` se manca: numeri dei pin come nella scheda tecnica. Campi: Value,
   Footprint, Datasheet, MPN, LCSC.
3. **Impronta** in `OVMS.pretty/` (sempre locale, richiamata come `OVMS:<nome>`):
   - da libreria ufficiale KiCad (copia il `.kicad_mod`), oppure
   - da JLCPCB/EasyEDA: `easyeda2kicad --full --lcsc_id=Cxxxxx` (vedi `scarica_modelli_jlc.bat`; i file
     originali vanno in `_jlc/`), poi ripulisci livelli User, stackup e grafiche fuori posto.
   Confronta piazzole e numerazione con il disegno della scheda tecnica.
4. **Modello 3D**, sempre prima del piazzamento:
   - copia lo STEP in `OVMS.3dshapes/`;
   - nell'impronta `(model "${KIPRJMOD}/OVMS.3dshapes/<nome>.step" …)`;
   - regola spostamento e rotazione finché il modello coincide con i pad.
5. Segui la skill `modifica-sicura-kicad` per scrivere su schematico e PCB.
6. **Piazzamento**: lato TOP, nel blocco funzionale giusto, allineato, ≈ 0,8 mm tra courtyard, fuori dai
   pad di JP1; sotto il modem solo se basso (skill `verifica-contenitore`).
7. **Verifiche**: skill `controllo-drc-erc`; esportazione 3D (`kicad-cli pcb export step` o `glb` in
   `_tmp_claude/`) e controllo visivo di posizione, rotazione e lato.
8. Annota in `LEGGIMI.md` e `PCB_LEGGIMI.md`: riferimento, codice, LCSC con data, origine di impronta e
   modello, posizione.

Se sostituisci un modello, lascia il vecchio in `OVMS.3dshapes/` solo se è ancora usato; altrimenti
chiedi all'utente prima di toglierlo.
