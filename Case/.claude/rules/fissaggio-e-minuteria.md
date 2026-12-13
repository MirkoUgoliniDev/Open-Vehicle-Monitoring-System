---
paths:
  - "OVMS_case.py"
  - "LEGGIMI.md"
---

# Fissaggio del PCB e minuteria

Regola dell'utente: **nessun distanziale o torretta metallica**. Il sistema è questo e va mantenuto:

- **Fondo**: 4 torrette stampate sotto H1-H4 con **inserto a caldo M3 in ottone** (foro `INS_D` 4,0 mm,
  profondità `INS_DEPTH` 7 mm, invito in testa). Il PCB appoggia sulle torrette.
- **Coperchio**: 4 colonne che scendono **fino a battuta sul PCB**. Il piede `COL_FOOT_D` deve restare dentro
  la zona libera del foro (raggio 3,5 mm) ed è pieno per `COL_SEAT_H` sopra il PCB. Sopra il piede la colonna
  si allarga a `COL_D` e contiene la sede della testa (`HEAD_BORE`).
- **Vite M3x16 DIN 912** dall'alto, testa incassata: attraversa colonna e PCB e stringe nell'inserto.
  Controlla sempre la presa: **filetto nell'inserto ≥ 4 mm** e punta della vite **sopra il fondo del foro** dell'inserto.
- **Luce `LID_GAP` tra coperchio e fondo** sulla linea di divisione: il serraggio deve chiudersi sul PCB.
  Se colonne e pareti andassero a contatto insieme, il sistema sarebbe iperstatico.
- Se cambi `COL_SEAT_H`, `STANDOFF`, `PCB_T` o lo spessore del cielo, ricalcola la lunghezza della vite e
  aggiorna la tabella minuteria in `LEGGIMI.md`.
- Inserti di riferimento: M3 × 5,7 mm, Ø esterno 4,6 mm (Ruthex RX-M3x5.7 o equivalenti). Se l'utente ne
  sceglie altri, adegua `INS_D` e `INS_DEPTH` alle tabelle del produttore.
