---
paths:
  - "*.kicad_pcb"
  - "*.kicad_sch"
  - "*.kicad_pro"
  - "*.kicad_prl"
  - "*.kicad_sym"
  - "OVMS.pretty/**"
  - "KiCadGen.pretty/**"
  - "fp-lib-table"
  - "sym-lib-table"
---

# Sicurezza dei file KiCad

- **Prima di scrivere** su un file KiCad chiedi all'utente di **chiudere KiCad** (editor PCB e schematico).
  Se preferisce tenerlo aperto, avvisalo in modo esplicito: non deve salvare da KiCad finché non hai
  finito, e dopo deve ricaricare il file ("File → Ripristina"), altrimenti sovrascrive le tue modifiche.
- **Controlla che nessun altro stia scrivendo**: file di blocco `~*.lck` nella cartella, data e dimensione
  del file. Su questa scheda lavorano anche altre sessioni di Claude: se il file è cambiato dopo la tua
  ultima lettura, fermati e rileggi. L'ultimo che scrive vince.
- **Copia di sicurezza** prima di ogni modifica in `_tmp_claude/old/pre_<motivo>/` (convenzione già in
  uso: `pre_can3`, `pre_led`, `pre_modem_sw`, `pre_input`, `pre_prot`, `pre_lcsc`, `pre_c1`…). Copia tutti
  i file che toccherai. Non sovrascrivere una copia esistente: aggiungi un suffisso.
- **Rileggi il file subito prima di modificarlo.**
- Modifiche **mirate**: cambia solo gli elementi richiesti. Non riformattare, non rigenerare UUID, non
  riordinare le sezioni, non ricostruire il file a mano da un estratto.
- Mantieni il formato **KiCad 10** (`version 20260206`).
- Schematico **gerarchico**: un simbolo vive in un sottofoglio (`power_usb`, `mcu`, `expansion_can`,
  `connectors`, `storage`, `modem_ws`). Le istanze (`instances … path`) vanno mantenute coerenti con la
  radice: non copiare simboli tra fogli senza correggere il percorso.
- Dopo la modifica: parentesi bilanciate, file che si apre con `kicad-cli` (`pcb drc` o `sch erc`), poi
  DRC/ERC completi (skill `controllo-drc-erc`).
- Se schematico e PCB devono cambiare insieme, cambiali nella stessa sessione e verifica la parità
  (`--schematic-parity`). Rigenera `OVMS_Mainboard.net` e `OVMS_Mainboard_schematico.pdf`.
- Non toccare `_tmp_claude/old/`, `.mcp-backups/`, `.history/`, né i file di `../OVMS_Modem`.
