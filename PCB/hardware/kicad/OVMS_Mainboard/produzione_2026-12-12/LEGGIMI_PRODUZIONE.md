# OVMS Mainboard: file per JLCPCB (12-12-2026)

## Cosa caricare

| Passo su jlcpcb.com | File |
|---|---|
| PCB (2 strati, 1,6 mm, rame 1 oz) | `OVMS_Mainboard_gerber_JLCPCB.zip` |
| Montaggio SMT, lato **Top**: distinta | `OVMS_Mainboard_BOM_JLCPCB.csv` |
| Montaggio SMT, lato **Top**: posizioni | `OVMS_Mainboard_CPL_JLCPCB.csv` |

Gli altri file servono a te: `*_rotazioni.csv` (come è stata calcolata ogni rotazione), `*_esclusi.csv`
(cosa non è nella distinta e perché), schematico PDF e anteprime.

- 117 componenti montati, 56 righe di distinta, forature da 0,3 mm in su (PTH 0,3–1,6; NPTH 3,0–3,25).
- DRC del 12-12-2026: 0 errori, 0 collegamenti mancanti, parità schematico–PCB pulita.

## Non montati da JLCPCB

- **JP1** (zoccoli del modem, passo 2,00 mm), **J2, J9, J11** (RJ12), **J10** (Micro-Fit), **RF1–RF3** (SMA), **J8** (PROG):
  li saldi tu. Codici e quantità in `DA_COMPRARE.csv`.
- J4, J5, J6: ponticelli a saldare delle terminazioni CAN (si chiudono a mano con una goccia di stagno).
- C18: non montato (DNP). TP1, TP2, TP5–TP9: punti di prova. H1–H4: fori. MDM3D: solo modello 3D.

## Componenti a foro passante montati da JLCPCB

Nessuno: il montaggio è tutto SMT sul lato Top. Puoi scegliere "Economic PCBA" se JLCPCB lo propone.

## Da controllare nell'anteprima di montaggio JLCPCB

Rotazioni calcolate confrontando l'impronta KiCad con quella EasyEDA di JLCPCB. Guarda con attenzione:

- **C1** (elettrolitico, polarità), **L1**, **Q4** (SOT-23: il pin 1 deve cadere sul pad giusto); D12 è bidirezionale, il verso non conta;
- **J7** (microSD), **L2** (filtro di modo comune), **S1**, **S2**: calcolati dalla forma, controlla il verso;
- e come sempre i polarizzati: diodi, D11 (LED RGB), quarzi Y1/Y2, U1, U5, U10–U14.

## Note sui codici LCSC

- **R29**: 500 kΩ non esiste a magazzino; messo **499 kΩ 0,1 %** (C515607). Il partitore ADC cambia di
  circa lo 0,2 %, trascurabile.
- **U1** AOZ1280CI (C41240): giacenza non certa. AOZ1280CI-MS (C52988840) **non** è un sostituto diretto
  (frequenza e ingresso diversi): se U1 manca, scrivimelo e valuto.
- **U10–U12** SN65HVD233DR (C61643): circa 529 pezzi al momento della ricerca.
- **D5, D6**: equivalente compatibile di SP0504BAHTG (C7434166).
- Sostituiti con codici Basic o Preferred (stesso valore e contenitore, per ridurre il costo fisso degli
  Extended): C45 → C29823 (4,7 µF 50 V X7R 1206), Q6 → C7420339 (BSS138), D12 → C19077587 (SMBJ33CA),
  D13 → C19077447 (BZT52C12S). Lo schematico ha ancora i codici vecchi: la sostituzione è nella mappa
  `../../_tools/lcsc_OVMS_Mainboard.csv` (righe che iniziano con "!").
- Le giacenze vere le controlla JLCPCB quando carichi la distinta: se una riga è rossa, scrivimelo.
