---
name: revisione-indipendente
description: Fa verificare una modifica della OVMS Mainboard da un agente indipendente (modello Opus) che non ha fatto il lavoro, insieme agli specialisti dell'area toccata. Usala alla fine di ogni modifica importante, prima di dire all'utente che è finita.
---

# Revisione indipendente

1. Prepara per il revisore **solo**:
   - la richiesta dell'utente, con le sue parole;
   - i percorsi dei file attuali e della copia `_tmp_claude/old/pre_<motivo>/`;
   - `.claude/CLAUDE.md` per le regole fisse.
   Non scrivere che cosa pensi sia corretto, né l'esito dei tuoi controlli.
2. Lancia l'agente `revisore-indipendente`. In parallelo lancia gli specialisti dell'area toccata:
   - piazzamento, piste, zone → `revisore-layout-pcb`;
   - ingresso 12 V, buck, ramo modem → `revisore-alimentazione`;
   - U5, GPIO, programmazione, microSD, LED → `revisore-esp32s3`;
   - CAN e prese RJ12 → `revisore-can-bus`;
   - JP1 e scheda modem → `verificatore-interfaccia-modem`;
   - schematico, simboli, impronte → `verificatore-schematico-netlist`;
   - prima di un ordine → `revisore-produzione`.
   Tutti usano il modello Opus: non cambiarlo.
3. Leggi i rapporti. Per ogni problema: verifica che sia reale guardando il file, poi correggi con la
   skill `modifica-sicura-kicad`.
4. Dopo le correzioni fai ricontrollare **solo i punti corretti** e rilancia ERC e DRC.
5. Riporta all'utente il verdetto, i problemi trovati e corretti, quelli aperti e ciò che nessuno ha
   potuto verificare. Se i revisori non sono d'accordo, mostra entrambe le posizioni con la tua
   raccomandazione.

Regola: se un revisore dice "da correggere", la modifica non è finita.
