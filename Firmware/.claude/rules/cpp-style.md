---
paths:
  - "main/**/*.{c,cpp,h}"
  - "components/**/*.{c,cpp,h}"
---

# Stile C/C++ del firmware OVMS

- **Mantieni lo stile del file che modifichi.** Il codice upstream usa lo stile **Whitesmiths** con
  indentazione di **2 spazi**: le graffe sono indentate al livello del corpo.
  ```cpp
  void OvmsVehicleDemo::Ticker1(uint32_t ticker)
    {
    if (StandardMetrics.ms_v_env_on->AsBool())
      {
      ...
      }
    }
  ```
  Alcuni file locali (es. `vehicle_maxus_t90`) usano Allman/K&R: in quei file resta coerente con loro.
- Nessun tab; niente spazi finali.
- File nuovi: header licenza MIT OVMS (blocco `/* ; Project: Open Vehicle Monitor System …*/`, copia da
  `components/vehicle_demo/src/vehicle_demo.cpp`), include guard `#ifndef __NOME_FILE_H__`.
- Logging: `#include "ovms_log.h"` come primo include, poi `static const char *TAG = "…";`
  (veicoli: `"v-<nome>"`). Usa `ESP_LOGE/W/I/D/V(TAG, …)`; `ESP_LOGI` solo per eventi rari,
  dati periodici a `ESP_LOGD`/`ESP_LOGV`.
- Classi: `OvmsVehicle<Nome>`, membri `m_…`, callback shell statiche; `override` sui virtuali.
- Usa `std::string` e `<cstdint>`; evita eccezioni, `dynamic_cast` e iostream.
- Codice, commenti e messaggi di log in inglese.
