---
paths:
  - "main/ovms_metrics.*"
  - "main/metrics_standard.*"
  - "main/ovms_config.*"
  - "main/ovms_events.*"
  - "main/ovms_command.*"
  - "components/**/*.{cpp,h}"
---

# Metriche, config, eventi, comandi

- Metriche standard: `main/metrics_standard.h` (`StdMetrics`/`StandardMetrics`). Aggiungerne una nuova
  standard impatta server v2/v3, app e web: fallo solo se richiesto, e documentalo.
- Metriche custom: `MyMetrics.InitFloat/InitInt/InitBool/InitString(name, autostale, value, unit, persist)`;
  autostale con `SM_STALE_MIN/MID/HIGH`; nomi `x<sigla>.…`.
- Config: `MyConfig.RegisterParam(param, title, writable, readable)`;
  `GetParamValue*(param, instance, default)`; nomi istanza in minuscolo con punti (`bms.alert.above.cycles`).
- Eventi: nomi con punti (`vehicle.charge.start`); registrazione con `TAG` come caller per poter fare
  `DeregisterEvent(TAG)`.
- Comandi: callback `void(int verbosity, OvmsWriter* writer, OvmsCommand* cmd, int argc, const char* const* argv)`;
  output via `writer->printf/puts`; usage con `min`/`max` argomenti; `secure=true` se cambia stato.
- Mai rinominare/riusare nomi già rilasciati: sono API pubbliche per utenti, script e server.
