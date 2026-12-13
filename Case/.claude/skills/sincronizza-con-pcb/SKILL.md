---
name: sincronizza-con-pcb
description: Rilegge il PCB KiCad della mainboard OVMS e aggiorna le costanti del case (contorno, fori, connettori sul bordo, LED, pulsanti, modem, appoggi). Usala quando il PCB è cambiato o l'utente dice che il case non corrisponde più alla scheda.
---

# Sincronizzare il case con il PCB

1. Leggi la revisione attuale: `..\PCB\hardware\kicad\OVMS_Mainboard\OVMS_Mainboard.kicad_pcb`, più
   l'ultimo `HANDOFF_*.md` e le sezioni recenti di `LEGGIMI.md` di quella cartella, solo per sapere cosa è cambiato.
   I numeri li prendi dal PCB.
2. Estrai i footprint: da `strumenti/` lancia `python parse.py <percorso>.kicad_pcb > parti.txt`. Il comando
   aggiorna `fps.json`.
3. Contorno `Edge.Cuts`: dimensioni, raccordi, rientro microSD, origine. Se l'origine cambia, aggiorna la conversione.
4. Confronta con le costanti di `OVMS_case.py`, una per una:
   `PCB_W/PCB_H`, `HOLES`, `RJ`, `J10_Y`, `SMA`, `SD_X`, `BTN`, `LED_XY`, altezza del modem (`HEADROOM`).
5. Aperture sui bordi: copia i modelli 3D mancanti in `strumenti/models/` e misura la faccia frontale dei connettori
   (sezione del solido a 1-1,5 mm dal bordo). Aggiungi +0,5 mm per lato.
6. Appoggi: `python tht.py <percorso>.kicad_pcb` e scegli punti a più di 4,5 mm da pin THT e via, sotto il modem e
   vicino al centro della scheda. Aggiorna `SUPPORTS`.
7. Verifica che colonne del coperchio (piede `COL_FOOT_D`, parte larga `COL_D` sopra `COL_SEAT_H`) non tocchino
   componenti vicini ai fori.
8. Poi `rigenera-case`, `controllo-collisioni`, `anteprime`, `aggiorna-leggimi`, e aggiorna la tabella di `CLAUDE.md`.

Riporta all'utente l'elenco delle differenze trovate (vecchio → nuovo) e cosa hai cambiato.
