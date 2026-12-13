---
paths:
  - "*.kicad_pcb"
---

# Scheda pulita

- Sulla scheda di lavoro non devono restare disegni di riferimento: niente rame, serigrafia o fori
  della scheda originale sui livelli `User.1`–`User.9`, niente livelli rinominati "Originale: …",
  niente immagini, testi di appoggio, quote provvisorie, footprint o piste di prova.
- Se serve un riferimento per lavorare, mettilo in una **copia** dentro `_backup_*` (nome che finisce
  con `_con_riferimenti_originali`), non nel file principale. Se lo aggiungi temporaneamente, toglilo
  prima di consegnare.
- Non lasciare file di prova nella cartella del progetto (`_probe*.kicad_pcb`, `_t1*`, immagini
  temporanee): vanno in `_backup_*` o vanno eliminati dopo avere chiesto all'utente.
- Prima di consegnare conta gli elementi grafici sui livelli User.* e Dwgs/Cmts/Eco: devono essere zero
  o motivati uno per uno.
- Serigrafia ordinata: riferimenti leggibili, non sopra pad o vie, nomi delle antenne (GNSS, MAIN, AUX)
  vicino ai connettori.
