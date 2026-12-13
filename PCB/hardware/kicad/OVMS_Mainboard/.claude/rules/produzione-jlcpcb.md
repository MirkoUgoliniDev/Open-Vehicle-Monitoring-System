---
paths:
  - "*.kicad_pcb"
  - "*.kicad_sch"
  - "produzione_*/**"
---

# Produzione e montaggio (JLCPCB)

- Produttore di riferimento: **JLCPCB** (PCB e montaggio SMD sul lato TOP). Ogni componente montato ha il
  campo **LCSC** nel simbolo (e quindi nell'impronta dopo "Aggiorna PCB da schematico").
- Prima dell'ordine ricontrolla su lcsc.com / jlcpcb.com codice, giacenza e tipo (Basic/Extended): le
  giacenze cambiano. Annota data e risultato in `LEGGIMI.md`.
- Componenti non montati (DNP): marcati nello schematico e esclusi da distinta e file di posizione.
- THT (JP1 zoccoli, RJ12, SMA, J10, J8): indicare chiaramente se li monta JLCPCB o si saldano a mano.
- Rotazioni nel file di posizione: verificale nell'anteprima di JLCPCB per i componenti polarizzati
  (diodi, elettrolitici, SOT-23, SO-8, LED D11, quarzi).
- Non mandare in produzione con DRC o ERC non rilanciati, parità schematico–PCB non pulita, punti aperti
  bloccanti non accettati dall'utente.
- File esportati in `produzione_<AAAA-MM-GG>/`, mai sopra una cartella esistente.
