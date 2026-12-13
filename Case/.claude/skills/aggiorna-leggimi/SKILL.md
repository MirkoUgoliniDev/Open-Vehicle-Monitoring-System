---
name: aggiorna-leggimi
description: Aggiorna LEGGIMI.md del case OVMS dopo una modifica (geometria, fissaggio, minuteria, stampa, montaggio, esito dei controlli). Usala alla fine di ogni modifica, prima di consegnare.
---

# Aggiornare LEGGIMI.md

Sezioni da tenere allineate al modello e ai controlli appena fatti:
1. **Intestazione**: revisione del PCB usata e ingombro (con e senza alette), presi dall'output di `OVMS_case.py`.
2. **Contenuto**: elenco file e anteprime realmente presenti.
3. **Come è fatto**: fissaggio (colonne, viti, inserti, `LID_GAP`), linea di divisione, aperture, blocco guide
   LED/RESET/BOOT con le misure dei fori e delle pareti, aerazione, appoggi.
4. **Verifiche**: numero di collisioni, componente più alto e margine, presa delle viti, parti non verificate.
5. **Minuteria**: viti (tipo e lunghezza), inserti, guida di luce (diametro e lunghezza), eventuali extra.
6. **Stampa** e **Montaggio**: passi numerati e coerenti con il fissaggio attuale.
7. **Cose da sapere**: limiti, accessi interni, parametri principali.

Regole: italiano semplice, numeri con la virgola, niente informazioni rimaste dalla revisione precedente. Rileggi
il file intero alla fine e cerca parole come "distanziale", "Waveshare" o quote vecchie.
