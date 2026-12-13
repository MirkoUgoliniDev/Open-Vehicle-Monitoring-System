# OVMS Modem: file per JLCPCB (12-12-2026)

## Cosa caricare

| Passo su jlcpcb.com | File |
|---|---|
| PCB (2 strati, 1,6 mm, rame 1 oz) | `OVMS_Modem_gerber_JLCPCB.zip` |
| Montaggio SMT, lato **Top**: distinta | `OVMS_Modem_BOM_JLCPCB.csv` |
| Montaggio SMT, lato **Top**: posizioni | `OVMS_Modem_CPL_JLCPCB.csv` |

- 73 componenti montati, 36 righe di distinta, forature PTH 0,3 e 0,8 mm.
- DRC del 12-12-2026: restano solo i 4 avvisi noti rame–bordo della presa USB J5 (voluti: la presa
  sporge dal bordo), 0 collegamenti mancanti, parità schematico–PCB pulita.

## Non montati da JLCPCB

- **JP1** (pettini maschi passo 2,00 mm verso la mainboard): li saldi tu. Vedi
  `../../OVMS_Mainboard/produzione_2026-12-12/DA_COMPRARE.csv`.
- C8–C11 e R21 (0 Ω): non montati (DNP). TP1–TP6: punti di prova.

## Da controllare nell'anteprima di montaggio JLCPCB

- **U2 SIM7600G** (C5355477): JLCPCB lo vuole ruotato di 90° rispetto a KiCad. Controlla che il pin 1
  del modulo coincida con il segno del pin 1 sulla scheda. È il pezzo più caro: guardalo per primo.
- **C26** (condensatore polimerico, C5346023): JLCPCB non ha l'impronta; controlla a mano la polarità.
- **L1**, **S1**: controlla il verso. ANT1–ANT3: calcolati bene, solo un'occhiata.
- Come sempre: diodi D1–D9, LED D5, U1, U3, U4, U5, Q1–Q3.

## Note sui codici LCSC

- **D1, D2, D8, D9**: ESD5Z5.0T1G (C82044) ha giacenza incerta; messo l'equivalente **C5199848**
  (stessa funzione, contenitore SOD-523).
- **U5** (C55266): disponibile (circa 17 000 pezzi), tipo Extended.
- **U2** SIM7600G-H (C5355477): circa 60 pezzi alla ricerca. Se finisce, il montaggio si blocca:
  conviene ordinare presto.
- **D5**: LED giallo-verde (C2986030), tensione circa 2 V; se vuoi un altro colore dimmelo.
- Le giacenze vere le controlla JLCPCB quando carichi la distinta: se una riga è rossa, scrivimelo.
