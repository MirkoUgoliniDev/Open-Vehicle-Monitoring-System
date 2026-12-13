---
name: revisione-indipendente
description: Fa verificare una modifica alla scheda OVMS Modem da un agente indipendente (modello Fable) che non ha fatto il lavoro. Usala alla fine di ogni modifica importante, prima di dire all'utente che è finita.
---

# Revisione indipendente

1. Prepara per il revisore **solo**:
   - la richiesta dell'utente, con le sue parole;
   - i percorsi dei file attuali e della copia di sicurezza precedente;
   - `CLAUDE.md` per le regole fisse.
   Non scrivere che cosa pensi sia corretto, né l'esito dei tuoi controlli.
2. Lancia l'agente `revisore-indipendente`. Per modifiche che toccano più aree lancia in parallelo
   anche gli specialisti (`revisore-layout-pcb`, `revisore-rf-antenne`, `revisore-alimentazione`,
   `verificatore-schematico-netlist`, `revisore-conformita-simcom`).
3. Leggi i rapporti. Per ogni problema: verifica che sia reale guardando il file, poi correggi con la
   skill `modifica-sicura-kicad`.
4. Dopo le correzioni fai ricontrollare **solo i punti corretti** e rilancia il DRC.
5. Riporta all'utente il verdetto, i problemi trovati e corretti, quelli aperti e ciò che nessuno ha
   potuto verificare. Se i revisori non sono d'accordo, mostra entrambe le posizioni.

Regola: se un revisore dice "da correggere", la modifica non è finita.
