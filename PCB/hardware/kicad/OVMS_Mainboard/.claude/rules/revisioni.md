# Revisioni obbligatorie

- Usa gli **agenti esperti con modello Opus** definiti in `.claude/agents/`:
  - layout, piste, vie, piani, cucitura → `revisore-layout-pcb`;
  - ingresso 12 V, protezioni, buck, ramo modem → `revisore-alimentazione`;
  - ESP32-S3, strapping, GPIO, programmazione, microSD, LED → `revisore-esp32s3`;
  - CAN1/CAN2/CAN3, MCP2515, transceiver, prese RJ12 → `revisore-can-bus`;
  - JP1 e scheda modem (piedinatura, livelli, meccanica) → `verificatore-interfaccia-modem`;
  - schematico, simboli, footprint, netlist, piedinature → `verificatore-schematico-netlist`;
  - file di produzione, distinta, codici LCSC, montaggio JLCPCB → `revisore-produzione`.
- Ogni modifica importante si chiude con il **`revisore-indipendente`**. Dagli la richiesta dell'utente
  e i percorsi dei file (attuali e copia in `_tmp_claude/old/`), **non** le tue conclusioni né la tua
  ipotesi su cosa va bene.
- Gli agenti **non modificano i file**: producono rapporti. Le correzioni le fai tu (skill
  `modifica-sicura-kicad`), poi fai ricontrollare i punti corretti.
- Quando lanci un agente non cambiare il modello: tutti sono configurati con `model: opus`.
- Per modifiche che toccano più aree lancia gli specialisti in parallelo, poi l'indipendente.
- All'utente riporta: verdetto, problemi trovati, cosa hai corretto, cosa resta aperto e cosa non è stato
  possibile verificare. Non dire "verificato" per controlli non eseguiti.
- Se due revisori non sono d'accordo, mostra entrambe le posizioni con la tua raccomandazione.
- Se un revisore dice "da correggere", la modifica non è finita.
