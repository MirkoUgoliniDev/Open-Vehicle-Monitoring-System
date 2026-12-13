---
name: revisione-rf
description: Revisione delle tre linee d'antenna (MAIN, AUX, GNSS) della scheda OVMS Modem con l'agente esperto RF. Usala dopo ogni modifica alle net RF, ai connettori U.FL, alla massa vicina o alla classe di net RF.
---

# Revisione RF

## 1. Raccogli i dati dal PCB
Con uno script che legge `OVMS_Modem.kicad_pcb` estrai:
- per ogni net RF (`/MAIN_ANT`, `/ANT2_MID`, `/ANT2_RF`, `/AUX_ANT`, `/ANT3_MID`, `/ANT3_RF`,
  `/GNSS_ANT`, `/ANT1_C6`, `/ANT1_RF`, `/ANT1_BIAS`): segmenti con coordinate, larghezza, livello, lunghezza;
- pad dei componenti sulle linee (ANT1–3, R4–R9, C6, C8–C11, L2, U2 pad 59/79/82 e pad GND vicini);
- zone di massa su TOP e BOTTOM e loro isolamento; vie di massa entro 3 mm dalle linee;
- qualunque pista di altre net che passa sotto o accanto alle linee RF;
- classe `RF` da `OVMS_Modem.kicad_pro`.
Salva i dati in un file di testo dentro `_backup_<data>_<motivo>/` (per esempio `rf_dati.txt`).

## 2. Lancia l'agente `revisore-rf-antenne` (modello Fable)
Dagli: il file dei dati, i percorsi di PCB e progetto, lo stackup (FR4 1,6 mm, 2 strati, rame e εr del
produttore se noti). **Non** dargli la conclusione che ti aspetti.

## 3. Correggi
Applica le correzioni con la skill `modifica-sicura-kicad`. Dopo: riempi le zone, rilancia il DRC,
rigenera i dati RF e fai ricontrollare i punti corretti.

## 4. Revisione indipendente
Chiudi con la skill `revisione-indipendente`.

## 5. Rapporto all'utente
Per ogni antenna: impedenza calcolata, larghezza e isolamento, lunghezza, numero di vie di cucitura,
problemi trovati e corretti, problemi aperti. Indica cosa è calcolato e cosa è stimato, e che la
conferma finale si ha solo con una misura sulla scheda reale (analizzatore di reti).
