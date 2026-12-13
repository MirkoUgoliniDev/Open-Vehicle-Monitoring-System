---
paths:
  - "*.kicad_pcb"
  - "*.kicad_sch"
  - "*.kicad_pro"
  - "*.kicad_prl"
  - "OVMS.kicad_sym"
  - "OVMS.pretty/**"
  - "fp-lib-table"
  - "sym-lib-table"
---

# Sicurezza dei file KiCad

- **Prima di scrivere** su un file KiCad chiedi all'utente di **chiudere KiCad**. Se preferisce tenerlo
  aperto, avvisalo in modo esplicito: non deve salvare da KiCad finché non hai finito, e dopo deve
  ricaricare il file ("File → Ripristina"), altrimenti sovrascrive le tue modifiche.
- **Rileggi il file subito prima di modificarlo.** Altri (l'utente o un'altra sessione di Claude)
  possono averlo cambiato. Se la data o la dimensione sono diverse da quelle che avevi letto, fermati
  e rileggi.
- **Copia di sicurezza** prima di ogni modifica in `_backup_<AAAA-MM-GG>_<motivo>/`. Non sovrascrivere
  copie esistenti.
- Modifiche **mirate**: cambia solo gli elementi richiesti. Non riformattare il file, non rigenerare
  UUID, non riordinare le sezioni.
- Mantieni il formato **KiCad 10** (`version 20260206`). Non salvare con versioni più vecchie.
- Dopo la modifica: controlla che le parentesi siano bilanciate e che il file si carichi
  (`kicad-cli pcb drc` o `kicad-cli sch erc` lo aprono), poi lancia DRC/ERC.
- Se schematico e PCB devono cambiare insieme, cambiali nella stessa sessione e verifica che le net
  coincidano.
- Non toccare `_backup_*/`, `.mcp-backups/`, `.history/`.
