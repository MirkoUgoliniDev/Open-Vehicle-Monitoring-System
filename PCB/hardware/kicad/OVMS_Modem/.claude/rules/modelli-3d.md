---
paths:
  - "*.kicad_pcb"
  - "OVMS.pretty/**"
  - "3dmodels/**"
---

# Modelli 3D: solo locali

- Ogni modello 3D usato dalla scheda sta in `3dmodels/` dentro il progetto.
- Nei footprint il percorso è sempre `${KIPRJMOD}/3dmodels/<nome>.step`.
- **Vietati**: `${KICAD10_3DMODEL_DIR}` e simili, percorsi assoluti (`C:\…`), percorsi verso
  `..\3dmodels` o altre cartelle fuori dal progetto.
- Per un componente nuovo: prima copia lo STEP in `3dmodels/`, poi inserisci il footprint e correggi il
  percorso del modello. Annota l'origine del modello in `LEGGIMI.md`.
- Controllo rapido (non deve trovare nulla):
  `grep -n '(model "' OVMS_Modem.kicad_pcb | grep -v 'KIPRJMOD}/3dmodels/'`
- Ogni file citato deve esistere in `3dmodels/`. Verifica allineamento, rotazione e lato del modello
  con un'anteprima 3D dopo averlo aggiunto.
- Modelli attuali di riferimento: `SIM7600G-H_simplified.step` per U2 (rotazione 0, 0, 0; blocco 30 x 30 x 2,9 mm fatto per il progetto,
  con CadQuery; il modello SnapEDA non si usa perché le sue condizioni ne limitano la ridistribuzione),
  `nanoSIM_GCT_SIM8060-6-0-14-00-A.step` per J4, due `PinHeader_1x14_P2.00mm_Vertical.step` sul lato
  inferiore per JP1.
