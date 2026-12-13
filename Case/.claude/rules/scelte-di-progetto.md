---
paths:
  - "OVMS_case.py"
  - "LEGGIMI.md"
  - "strumenti/**"
---

# Scelte di progetto approvate (case attuale, 12-12-2026)

L'utente considera **corretto** il case attuale. Queste scelte non si cambiano senza una sua richiesta esplicita.
Se una modifica le tocca, fermati e chiedi.

| # | Scelta | Valori nel modello | Perché |
|---|---|---|---|
| 1 | **Niente distanziali né torrette metalliche** | — | Richiesta dell'utente |
| 2 | Torrette **stampate** nel fondo con **inserto a caldo M3 in ottone** | `BOSS_D` 8,5, `INS_D` 4,0, `INS_DEPTH` 7, `STANDOFF` 6 | Filetto robusto e riutilizzabile nella plastica |
| 3 | **Colonne del coperchio in battuta sul PCB** | piede `COL_FOOT_D` 7 pieno per `COL_SEAT_H` 10, poi `COL_D` 10 | Il PCB resta stretto tra colonna e torretta. La parte larga resta sopra RF2 (9,65 mm) e J10 |
| 4 | **Vite passante dall'alto, molto incassata** | M3x16 DIN 912, sede `HEAD_BORE` 6,6, testa a 11,5 mm sotto il cielo, presa nell'inserto 4,4 mm | Una sola vite chiude il case e blocca il PCB, senza teste sporgenti |
| 5 | **Luce 0,2 mm tra coperchio e fondo** | `LID_GAP` 0,2 | Il serraggio deve chiudersi sul PCB e non sulle pareti, per evitare un sistema iperstatico |
| 6 | Linea di divisione sull'**asse degli SMA** | `SPLIT` 6,5 sopra il PCB | Il PCB con gli SMA sporgenti si cala dall'alto |
| 7 | **Gonna di centraggio** nel coperchio | `LIP_T` 1,2, `LIP_H` 3, `LIP_CLR` 0,15 | Allinea e copre la luce di 0,2 mm |
| 8 | **LED, RESET, BOOT in fila, in un blocco unico** con tre fori | passo 6,5. Pareti tra i fori 2,85 (LED-RESET) e 2,4 (RESET-BOOT) | Tubi separati lascerebbero 0,5 mm: non stampabile |
| 9 | Guida di luce **Ø 3,0** in foro **Ø 3,2**, tubo opaco fino a 0,45 mm dal LED | `LP_BORE` 3,2, `LP_OD_LOW` 4,4, `LP_GAP` 0,45 | +0,2 mm compensa la chiusura dei fori stampati. Il tubo opaco evita la luce dispersa |
| 10 | Pulsanti stampati con flangia di ritegno, incassati | stelo 3,6 in guida 4,1, flangia 5,0 | Non si perdono aprendo il coperchio e non si premono per sbaglio |
| 11 | **Posizioni lette dal PCB reale**, mai da note | conversione X − 108, 139,02 − Y | Le note restano indietro: è già successo con il LED |
| 12 | **Aperture dalla faccia dei modelli 3D**, +0,5 mm per lato | `edge_cutters()` | Il courtyard non rappresenta il corpo |
| 13 | **Controllo collisioni componente per componente**, modem su JP1 compreso, con guida di luce, pulsanti a riposo e sollevati, viti | `strumenti/check.py`: esito **0** | Nessuna consegna senza questo controllo |
| 14 | Spazio sopra il modem | `HEADROOM` 19, modem a 15,6: margine ≥ 3 mm | Serve per i cavetti U.FL |
| 15 | Aerazione a camino solo sui lati sinistro e alto | `GAP_AIR` 2, feritoie 2 mm | Lato connettori e lato microSD restano chiusi |
| 16 | Uso in auto | ASA, pareti 2,5, R4, alette con asola per M4, 3 appoggi a 0,3 mm dal PCB | Temperatura, vibrazioni, fissaggio nel veicolo |
| 17 | Stampa senza supporti | fondo dritto, coperchio capovolto, pulsanti con la flangia sul piatto | Qualità delle superfici in vista |

## Prima di consegnare una modifica
- Rigenerati STEP, STL e anteprime **dopo** l'ultima modifica.
- `check.py`: `collisioni: 0`, nessuna compenetrazione del PCB, presa delle viti ≥ 4 mm.
- Anteprime guardate una per una.
- `LEGGIMI.md` e, se servono, `CLAUDE.md` aggiornati.
- Nessun commit o push senza conferma dell'utente.
