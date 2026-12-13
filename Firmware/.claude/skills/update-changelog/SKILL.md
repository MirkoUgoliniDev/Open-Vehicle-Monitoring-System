---
name: update-changelog
description: Aggiunge la voce corretta in changes.txt del firmware OVMS per una modifica funzionale (nuove metriche, config, comandi, fix). Usala a fine di ogni modifica visibile all'utente.
---

# Aggiornare changes.txt

`changes.txt` è il changelog di rilascio. Le modifiche non ancora rilasciate vanno sotto il blocco in testa:
```
????-??-?? ???  ???????  OTA release
```
Se il blocco non esiste, crealo sopra l'ultima release datata (es. `2026-05-17 MB   3.3.006  OTA release`).

## Formato (righe max ~110 caratteri, indent 4 spazi per le continuazioni)
```
- <Veicolo o componente>: <descrizione breve al presente>
    <dettaglio opzionale>
  New metrics:
    x??.b.cell.dmax                       -- Max cell voltage deviation [V]
  New config:
    [x??] soc.limit (int)                 -- Charge SOC limit; default 80
  New commands:
    x?? status                            -- Show module status
```
- Un trattino per modifica, raggruppato per veicolo/componente, in inglese.
- Colonna `--` allineata come nelle voci esistenti.
- Non modificare le voci delle release già datate.
