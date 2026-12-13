---
name: controllo-drc-erc
description: Lancia DRC ed ERC sulla scheda OVMS Modem con kicad-cli e interpreta il risultato. Usala dopo ogni modifica a PCB o schematico e prima di dire all'utente che la scheda è a posto.
---

# DRC ed ERC

## Comandi (KiCad 10)
Su Windows `kicad-cli.exe` sta nella cartella `bin` di KiCad (per esempio
`C:\Program Files\KiCad\10.0\bin`). Controlla con `kicad-cli version`.

```bash
kicad-cli pcb drc --format json --severity-all --schematic-parity \
  -o OVMS_Modem_drc_violations.json OVMS_Modem.kicad_pcb
kicad-cli sch erc --format json --severity-all -o OVMS_Modem_erc.json OVMS_Modem.kicad_sch
```
Se `kicad-cli` non è disponibile, usa gli strumenti KiCad collegati alla sessione (DRC/ERC) o chiedi
all'utente di lanciarli da KiCad e salvare il rapporto.

## Come leggere il risultato
- Devono essere **0**: net non collegate, corti, isolamenti violati, differenze schematico–PCB.
- **Ammessi**: solo i 4 avvisi sul bordo della micro-USB J5 (il connettore sporge apposta).
- Per ogni altra segnalazione: tipo, elementi coinvolti, coordinate, causa, correzione.
- Confronta il numero di segnalazioni con il rapporto precedente: nessun aumento non spiegato.
- Non nascondere segnalazioni con esclusioni e non allentare le regole in `.kicad_pro` per farle
  sparire, salvo richiesta esplicita dell'utente.

## Controlli in più che il DRC non fa
```bash
# modelli 3D non locali (non deve stampare nulla)
grep -n '(model "' OVMS_Modem.kicad_pcb | grep -v 'KIPRJMOD}/3dmodels/'
# componenti sul lato inferiore (non deve stampare nulla)
grep -n -A3 '^\t(footprint ' OVMS_Modem.kicad_pcb | grep '(layer "B.Cu")'
```
Conta anche gli elementi grafici rimasti sui livelli User.* (rule `scheda-pulita`).

Riporta all'utente: data e ora del controllo, numeri, elenco delle segnalazioni non ammesse.
