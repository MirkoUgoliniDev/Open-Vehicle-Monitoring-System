---
paths:
  - "*.kicad_pcb"
  - "*.kicad_sch"
---

# Linee d'antenna (MAIN, AUX, GNSS)

- Net RF: `/MAIN_ANT`, `/ANT2_MID`, `/ANT2_RF`, `/AUX_ANT`, `/ANT3_MID`, `/ANT3_RF`, `/GNSS_ANT`,
  `/ANT1_C6`, `/ANT1_RF`. Tutte nella classe `RF`. `/ANT1_BIAS` è l'alimentazione dell'antenna GNSS.
- Corrispondenza: **ANT1 = GNSS** (U2 pad 79), **ANT2 = MAIN** (pad 82), **ANT3 = AUX** (pad 59).
- Linee a **50 Ω** come guida complanare con massa: larghezza e isolamento costanti, piano di massa
  pieno sul BOTTOM sotto tutta la linea, massa complanare ai lati cucita con vie.
- Solo sul TOP, senza vie sul segnale, senza angoli a 90°, il più corte possibile.
- Componenti in serie (R4, R6–R9, C6) in linea con la pista. Componenti in derivazione non montati
  (C8–C11) attaccati alla linea con moncone minimo.
- Nessuna pista di altro tipo che attraversa sotto le linee RF. Tenere lontani `/MBUCK_LX`, L1, USB e SIM.
- **Ogni modifica** a queste net, ai connettori ANT1–3, alla massa vicina o alle regole della classe
  `RF` richiede la skill `revisione-rf` (agente `revisore-rf-antenne`) prima di consegnare.
- Se cambiano spessore della scheda o produttore, l'impedenza va ricalcolata.

## Requisiti SIMCom (PDF in `Docs/`, capitoli 4.2 e 4.3)
- Perdita tra pad e antenna: sotto 0,5 dB (700–960 MHz), 0,9 dB (1710–2170 MHz), 1,2 dB (2300–2650 MHz).
- Reti a pi greco: serie 0 Ω, derivazioni non montate. Non togliere i posti riservati alla taratura.
- AUX sempre collegata. Connettori vicino ai pad del modulo.
- Il pad GNSS non dà tensione: l'alimentazione dell'antenna attiva passa da R5 e L2, C6 blocca la continua.
- Lista completa nella rule `simcom-hardware-design`.
