# Revisioni obbligatorie

- Usa gli **agenti esperti con modello Fable** definiti in `.claude/agents/`:
  - layout, piste, vie, piani → `revisore-layout-pcb`;
  - antenne e linee RF → `revisore-rf-antenne`;
  - buck, VBAT, condensatori → `revisore-alimentazione`;
  - schematico, simboli, footprint, piedinature → `verificatore-schematico-netlist`;
  - rispetto del progetto di riferimento SIMCom (PDF in `Docs/`) → `revisore-conformita-simcom`.
- Ogni modifica importante si chiude con il **`revisore-indipendente`**. Dagli la richiesta dell'utente
  e i percorsi dei file, **non** le tue conclusioni né la tua ipotesi su cosa va bene.
- Gli agenti non modificano i file: producono rapporti. Le correzioni le fai tu, poi fai rivedere di nuovo
  i punti corretti.
- All'utente riporta: verdetto, problemi trovati, cosa hai corretto, cosa resta aperto e cosa non è
  stato possibile verificare. Non dire "verificato" per controlli non eseguiti.
- Se due revisori non sono d'accordo, mostra entrambe le posizioni all'utente con la tua raccomandazione.
