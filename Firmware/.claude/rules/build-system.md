---
paths:
  - "**/CMakeLists.txt"
  - "**/Kconfig"
  - "partitions.csv"
  - "support/**"
  - "main/idf_component.yml"
---

# Build system

- Unico build system: **CMake** (`idf.py`). Il build con `make` è stato rimosso dal repository: non
  reintrodurlo. Ogni nuovo sorgente, dipendenza o componente va nel `CMakeLists.txt` del componente.
- Comandi (PowerShell): `. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1`,
  `$env:CMAKE_PROGRAM_PATH='C:\Program Files\Git\usr\bin'`, `$env:IDF_TARGET='esp32s3'`,
  `cp support/sdkconfig.idf6.esp32s3 sdkconfig`, `idf.py build`.
- Opzioni OVMS solo in `main/Kconfig` (o nel `Kconfig` del componente, come `components/esp32can`),
  con `depends on` corretti (`OVMS`, `OVMS_COMP_POLLER`, `OVMS_VEHICLE_OBDII`…).
- Se un'opzione deve essere nel build standard, aggiungila anche ai profili in `support/sdkconfig.*`
  rilevanti (almeno `sdkconfig.idf6.esp32s3`, quello di riferimento).
- `sdkconfig`, `build/`, `managed_components/` non sono versionati: non modificarli come sorgente.
- Compatibilità: questa copia compila solo con ESP-IDF 6.1 (verificata con 6.1.1, GCC 15). Il codice
  per le versioni precedenti è stato rimosso: niente guardie `#if ESP_IDF_VERSION_MAJOR`.
- `CONFIG_FREERTOS_ENABLE_BACKWARD_COMPATIBILITY` è disattivato: non usare i nomi FreeRTOS storici
  (`portTickType`, `portTICK_RATE_MS`, `xSemaphoreHandle`, `pcTaskGetTaskName`…); usa `TickType_t`,
  `portTICK_PERIOD_MS`, `SemaphoreHandle_t`, `pcTaskGetName`.
- Non usare i nomi deprecati delle opzioni sdkconfig (es. `CONFIG_CONSOLE_UART_NUM`,
  `CONFIG_TASK_WDT_TIMEOUT_S`); usa quelli attuali (`CONFIG_ESP_CONSOLE_UART_NUM`,
  `CONFIG_ESP_TASK_WDT_TIMEOUT_S`).
- `partitions.csv` (16 MB, OTA 2×7M, `store` FAT): non cambiarlo senza valutare gli aggiornamenti OTA
  dei moduli esistenti (vedi `support/partition16M_update.csv` e la nota della release firmware
  `3.3.006` in `changes.txt`).
- Non aggiungere `-Wno-…` o disattivare warning per far passare il build.
