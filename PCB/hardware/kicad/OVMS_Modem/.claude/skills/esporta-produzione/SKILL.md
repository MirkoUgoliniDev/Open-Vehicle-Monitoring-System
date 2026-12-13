---
name: esporta-produzione
description: Esporta i file di produzione e di documentazione della scheda OVMS Modem (Gerber, forature, posizioni, distinta, PDF dello schematico, STEP e anteprima 3D). Usala quando l'utente chiede i file per il produttore o un'anteprima della scheda.
---

# Esportazione per la produzione

## Prima di esportare
- DRC ed ERC appena rilanciati e a posto (skill `controllo-drc-erc`).
- Scheda pulita e modelli 3D locali (rules `scheda-pulita`, `modelli-3d`).
- Zone riempite.
- Verifica di conformità SIMCom fatta e differenze accettate dall'utente (skill `verifica-conformita-simcom`).

## Comandi (KiCad 10, `kicad-cli`)
Esporta in una cartella nuova `produzione_<AAAA-MM-GG>/`:
```bash
kicad-cli pcb export gerbers -o produzione_<data>/gerber/ \
  -l F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts OVMS_Modem.kicad_pcb
kicad-cli pcb export drill -o produzione_<data>/gerber/ --format excellon OVMS_Modem.kicad_pcb
kicad-cli pcb export pos -o produzione_<data>/OVMS_Modem_pos.csv --format csv --units mm --side front OVMS_Modem.kicad_pcb
kicad-cli sch export bom -o produzione_<data>/OVMS_Modem_bom.csv OVMS_Modem.kicad_sch
kicad-cli sch export pdf -o OVMS_Modem_schematico.pdf OVMS_Modem.kicad_sch
kicad-cli pcb export step -o produzione_<data>/OVMS_Modem.step --subst-models OVMS_Modem.kicad_pcb
kicad-cli pcb render -o produzione_<data>/anteprima_top.png --side top OVMS_Modem.kicad_pcb
```
Controlla le opzioni con `kicad-cli <comando> --help`: cambiano tra le versioni.

## Controlli sui file esportati
- Riapri i Gerber (visualizzatore Gerber di KiCad) e guarda contorno, tacca USB, fori di JP1.
- File posizioni: solo lato TOP; JP1 è a foro passante e si salda a mano dal lato inferiore.
- Distinta: C8–C11 "NC" **non montati**; U1 AP63300WU-7; R2 13,3k; C1 100 µF 35 V.
- STEP: tutti i modelli presenti (nessun componente senza corpo), JP1 con i pin verso il basso.
- Se il produttore è JLCPCB, verifica rotazioni e codici dei componenti nel loro formato.

Consegna all'utente la cartella e un elenco di ciò che deve controllare a mano.
