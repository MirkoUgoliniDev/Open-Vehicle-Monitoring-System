---
paths:
  - "*.md"
---

# Documentazione

- Tutto in **italiano**, frasi semplici, virgola decimale (3,3 V; 0,25 mm), date `GG-MM-AAAA` come nei
  documenti esistenti.
- Dopo ogni modifica alla scheda aggiungi una sezione datata in fondo a **`LEGGIMI.md`** (schematico e
  stato) e a **`PCB_LEGGIMI.md`** (piazzamento, piste, modelli 3D): motivo, componenti e posizioni,
  verifiche (ERC, DRC con parità, revisione), punti aperti, cartella della copia di sicurezza.
- Alla fine di una sessione di lavoro lunga scrivi o aggiorna `HANDOFF_<AAAA-MM-GG>.md`: riepilogo, stato
  delle verifiche, punti aperti, file toccati, copie di sicurezza, cosa manca su Git.
- Se cambia una net di U5: aggiorna `ESP32_CONNESSIONI.md`, `MAPPA_PIN_ESP32S3_FIRMWARE.md` e
  `HANDOFF_FIRMWARE.md` (rule `esp32s3`).
- Se cambia un fatto riportato in `.claude/CLAUDE.md` (blocchi, JP1, dimensioni, classi di net, elenco di
  agenti/skill/rules), aggiornalo nella stessa sessione.
- Se cambiano contorno, fori, connettori sul bordo o altezze massime, scrivi in `LEGGIMI.md` cosa va
  cambiato nel contenitore (`..\..\..\..\Case`).
- Dopo modifiche allo schematico rigenera `OVMS_Mainboard_schematico.pdf` e `OVMS_Mainboard.net`.
- Annota l'origine di ogni nuova impronta e di ogni nuovo modello 3D, e il codice LCSC con la data della
  verifica.
- Non riscrivere le sezioni vecchie del diario: se un valore è superato, scrivilo nella sezione nuova.
- Scrivi solo ciò che è stato fatto e verificato davvero. Se un controllo non è stato eseguito, scrivilo.
