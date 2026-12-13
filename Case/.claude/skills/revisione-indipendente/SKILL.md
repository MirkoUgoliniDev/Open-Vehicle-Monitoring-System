---
name: revisione-indipendente
description: Fa verificare una modifica al case OVMS da agenti di revisione (Opus) che non hanno fatto il lavoro. Usala alla fine di ogni modifica importante (fissaggio, aperture, PCB nuovo, guide), prima di dire all'utente che è finita.
---

# Revisione indipendente del case

1. Prepara per i revisori **solo**:
   - la richiesta dell'utente, con le sue parole;
   - i percorsi di `OVMS_case.py`, degli STEP/STL, delle anteprime, di `strumenti/` e del PCB KiCad;
   - `CLAUDE.md` per le regole fisse.
   Non scrivere che cosa pensi sia corretto né l'esito dei tuoi controlli.
2. Lancia `revisore-indipendente`. In parallelo, secondo cosa è cambiato:
   - `verificatore-allineamento-pcb` se sono cambiati PCB, aperture, fori, LED, pulsanti o modem;
   - `revisore-meccanico` se sono cambiati fissaggio, colonne, torrette, pareti o viti;
   - `revisore-stampabilita` se è cambiata la geometria da stampare.
3. Per ogni problema segnalato: verifica che sia reale sul modello, correggi, rigenera e ricontrolla le collisioni.
4. Fai ricontrollare **solo i punti corretti**.
5. Riporta all'utente verdetto, problemi corretti, problemi aperti e cosa nessuno ha potuto verificare.

Regola: se un revisore dice "da correggere", la modifica non è finita.
