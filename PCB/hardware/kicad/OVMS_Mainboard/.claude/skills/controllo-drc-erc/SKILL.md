---
name: controllo-drc-erc
description: Lancia ERC e DRC (con zone riempite e parità schematico-PCB) sulla OVMS Mainboard con kicad-cli e interpreta il risultato rispetto alle voci già accettate. Usala dopo ogni modifica a PCB o schematico e prima di dire all'utente che la scheda è a posto.
---

# ERC e DRC

## Comandi (KiCad 10)
`kicad-cli` è in `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`. I rapporti vanno in `_tmp_claude/`.
```bash
KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
"$KC" sch erc --format json --severity-all -o _tmp_claude/erc_<motivo>.json OVMS_Mainboard.kicad_sch
"$KC" pcb drc --format json --severity-all --schematic-parity --refill-zones \
  -o _tmp_claude/drc_<motivo>.json OVMS_Mainboard.kicad_pcb
```
- `--refill-zones` riempie le zone solo per il controllo; non salva il PCB. Se l'utente vuole le zone
  riempite nel file, riempile con lo strumento MCP `refill_zones` o chiedi di farlo in KiCad.
- Controlla le opzioni con `"$KC" pcb drc --help`: cambiano tra le versioni.
- Se `kicad-cli` non risponde, usa gli strumenti KiCad MCP (`run_drc`, `run_erc`) o chiedi all'utente di
  lanciarli da KiCad e salvare il rapporto.

## Come leggere il risultato
- Devono essere **0**: errori ERC, net non collegate, corti, isolamenti violati, differenze di parità.
- Le voci accettate sono quelle elencate nell'**ultima** sezione di `LEGGIMI.md` (all'11/12/2026: 49 voci,
  cioè 27 courtyard sotto il modulo Waveshare, 12 fori dei via termici di U5, 10 avvisi impronta diversa
  dalla libreria). Con la scheda modem al posto del Waveshare le 27 voci di courtyard **vanno rivalutate
  da zero**: non accettarle per abitudine.
- Avvisi ERC noti: "simbolo diverso dalla libreria" (12 all'11/12/2026). Segnala se aumentano.
- Per ogni altra voce: tipo, elementi coinvolti, coordinate, causa, correzione.
- Confronta il numero di voci con il rapporto precedente in `_tmp_claude/`: nessun aumento non spiegato.
- Non nascondere voci con esclusioni e non allentare le regole in `.kicad_pro`, salvo richiesta esplicita.

## Controlli in più che il DRC non fa
```bash
# modelli 3D non locali (deve restare solo l'eccezione temporanea KiCadGen e, finché non corretto, D11)
grep -n '(model "' OVMS_Mainboard.kicad_pcb | grep -v 'KIPRJMOD}/OVMS.3dshapes/'
# impronte sul lato inferiore (non deve stampare nulla)
python - <<'EOF'
import re;s=open('OVMS_Mainboard.kicad_pcb',encoding='utf8').read()
print([m.group(1) for m in re.finditer(r'\n\t\(footprint "([^"]+)"\s*\n\t\t\(layer "B\.Cu"\)',s)])
EOF
# elementi grafici sui livelli User.* (devono essere 0 o motivati)
grep -c '(layer "User\.' OVMS_Mainboard.kicad_pcb
```

Riporta all'utente: data e ora del controllo, numeri (ERC errori/avvisi, DRC per tipo), elenco delle
voci non accettate.
