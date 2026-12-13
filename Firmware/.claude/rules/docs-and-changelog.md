---
paths:
  - "changes.txt"
  - "components/**/docs/**"
  - "html/**"
  - "latex/**"
---

# Documentazione e changelog

- Ogni modifica visibile all'utente (metrica, config, comando, comportamento, fix) ha una voce in
  `changes.txt` sotto `????-??-?? ???  ???????  OTA release` (skill `update-changelog`).
- La documentazione utente è reStructuredText in `components/<comp>/docs/index.rst` (pubblicata su
  docs.openvehicles.com). Per i veicoli mantieni "Vehicle Type", tabella "Support Overview", installazione,
  elenco metriche custom.
- `html/` e `latex/` sono output Doxygen generati: non modificarli a mano.
