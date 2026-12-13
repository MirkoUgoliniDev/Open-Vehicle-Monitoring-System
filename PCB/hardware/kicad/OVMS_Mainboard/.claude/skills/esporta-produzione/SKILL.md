---
name: esporta-produzione
description: Esporta i file di produzione e documentazione della OVMS Mainboard per JLCPCB (Gerber, forature, posizioni, distinta con LCSC, PDF dello schematico, netlist, STEP e anteprime). Usala quando l'utente chiede i file per il produttore o un'anteprima della scheda.
---

# Esportazione per la produzione

## Prima di esportare
- ERC e DRC appena rilanciati e a posto (skill `controllo-drc-erc`), zone riempite e salvate.
- Scheda pulita, modelli 3D locali, tutti i componenti sul TOP.
- Interfaccia con il modem verificata (skill `verifica-interfaccia-modem`) e contenitore allineato (skill
  `verifica-contenitore`).
- Punti aperti bloccanti di `LEGGIMI.md` risolti o accettati dall'utente per iscritto.

## Comandi (KiCad 10)
Cartella nuova `produzione_<AAAA-MM-GG>/` (mai sopra una esistente):
```bash
KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; P=produzione_<data>
"$KC" pcb export gerbers -o $P/gerber/ \
  -l F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts OVMS_Mainboard.kicad_pcb
"$KC" pcb export drill -o $P/gerber/ --format excellon --excellon-separate-th OVMS_Mainboard.kicad_pcb
"$KC" pcb export pos -o $P/OVMS_Mainboard_pos.csv --format csv --units mm --side front OVMS_Mainboard.kicad_pcb
"$KC" sch export bom -o $P/OVMS_Mainboard_bom.csv \
  --fields "Reference,Value,Footprint,LCSC,MPN,QUANTITY" --labels "Designator,Comment,Footprint,LCSC,MPN,Qty" \
  --group-by "Value,Footprint,LCSC" --exclude-dnp OVMS_Mainboard.kicad_sch
"$KC" sch export pdf -o OVMS_Mainboard_schematico.pdf OVMS_Mainboard.kicad_sch
"$KC" sch export netlist -o OVMS_Mainboard.net OVMS_Mainboard.kicad_sch
"$KC" pcb export step -o $P/OVMS_Mainboard.step --subst-models OVMS_Mainboard.kicad_pcb
"$KC" pcb render -o $P/anteprima_top.png --side top OVMS_Mainboard.kicad_pcb
```
Controlla le opzioni con `"$KC" <comando> --help`: cambiano tra le versioni. Per il formato JLCPCB
(distinta "Comment, Designator, Footprint, LCSC" e posizioni "Designator, Mid X, Mid Y, Layer, Rotation")
converti i CSV con uno script.

## Controlli sui file esportati
- Riapri i Gerber nel visualizzatore di KiCad: contorno, fori H1–H4, fori di JP1, RJ12, SMA, J10, J8.
- Posizioni: solo lato TOP; THT (zoccoli JP1, RJ12, SMA, J10, J8) indicati a parte.
- Distinta: ogni componente montato ha LCSC; DNP esclusi; codici critici con giacenza ricontrollata.
- STEP: tutti i corpi presenti, connettori a filo del bordo destro.
- Lancia l'agente `revisore-produzione` (modello Opus) sulla cartella.

Consegna all'utente la cartella e l'elenco dei controlli da fare a mano nell'anteprima JLCPCB
(rotazioni dei polarizzati, pin 1 di U5, D11, RJ12).
