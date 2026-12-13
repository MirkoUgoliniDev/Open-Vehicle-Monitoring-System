---
paths:
  - "*.kicad_pcb"
  - "OVMS.pretty/**"
  - "OVMS.3dshapes/**"
---

# Modelli 3D: solo locali

- Ogni modello 3D usato dalla scheda sta in `OVMS.3dshapes/` dentro il progetto.
- Nei footprint e nel PCB il percorso è sempre `${KIPRJMOD}/OVMS.3dshapes/<nome>.step` (`.wrl` solo per i
  modelli semplificati già esistenti, come l'RJ12).
- **Vietati**: `${KICAD10_3DMODEL_DIR}` e simili, percorsi assoluti (`C:\…`), percorsi verso cartelle fuori
  dal progetto.
- L'eccezione per `${KIPRJMOD}/KiCadGen.3dshapes/` (vecchio modulo Waveshare U15) è chiusa il 12/12/2026: U15 è
  stato tolto e nel PCB non resta nessun riferimento a `KiCadGen`.
- Stato del 12/12/2026: tutti i modelli sono in `OVMS.3dshapes/` ed esistono. D11 usa
  `LED_WS2812B-2020_PLCC4_2.0x2.0mm.wrl`, disegnato per il progetto (la libreria KiCad non ha il 2020).
- Per un componente nuovo: prima copia lo STEP in `OVMS.3dshapes/` (libreria ufficiale KiCad, Espressif,
  JLCPCB/EasyEDA con `easyeda2kicad`, sito del produttore), poi inserisci il footprint e correggi il
  percorso. Annota l'origine del modello in `PCB_LEGGIMI.md`.
- Controllo rapido (non deve trovare nulla, a parte l'eccezione temporanea):
  `grep -n '(model "' OVMS_Mainboard.kicad_pcb | grep -v 'KIPRJMOD}/OVMS.3dshapes/'`
- Ogni file citato deve esistere. Verifica allineamento, rotazione e lato del modello con un'esportazione
  3D: corpi sopra la scheda, piedini sui pad, fronti dei connettori a filo del bordo destro (X 195,05).
- Modelli "indicativi" (SMA, choke, PTC scalato, RJ12 e Micro-Fit semplificati) vanno dichiarati come tali
  in `PCB_LEGGIMI.md`: servono per ingombri, non per la meccanica fine.
