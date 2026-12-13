---
name: build-firmware
description: Compila il firmware OVMS v3 con ESP-IDF 6.1 (CMake / idf.py), prepara lo sdkconfig e risolve gli errori di build. Usala quando l'utente chiede di compilare, configurare menuconfig o controllare la dimensione del firmware.
---

# Build del firmware OVMS v3

## 1. Verifica l'ambiente
```powershell
. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1
$env:CMAKE_PROGRAM_PATH='C:\Program Files\Git\usr\bin'
$env:IDF_TARGET='esp32s3'
idf.py --version
```
- Il firmware compila **solo con ESP-IDF 6.1** (verificato con 6.1.1, GCC 15) e solo con CMake /
  `idf.py`: il build con `make` è stato rimosso dal repository.
- `main/idf_component.yml` richiede `idf >=6.1.0`. L'ultimo stato che compila con IDF 5.4.5 è il
  tag git `last-idf-5.4`.

## 2. sdkconfig
`sdkconfig` è ignorato da git. Se manca, copia il profilo di riferimento (ESP32-S3, verificato con
IDF 6.1.1):
```powershell
cp support/sdkconfig.idf6.esp32s3 sdkconfig
```
Poi `idf.py menuconfig` → menu **OVMS** per abilitare veicoli/componenti (definiti in `main/Kconfig`).
Dopo modifiche a Kconfig: `idf.py reconfigure`.

## 3. Compila
```powershell
idf.py build
idf.py size                  # dimensione; idf.py size-components per componente
```
Il binario deve stare nella partizione OTA (7 MB con `partitions.csv` 16 MB; 4M/8M in `support/`).

## 4. Errori frequenti
- Veicolo non presente in `vehicle list` → `CONFIG_OVMS_VEHICLE_X` non attivo, sorgente non in
  `CMakeLists.txt`, o manca `WHOLE_ARCHIVE`.
- Header non trovato → `PRIV_REQUIRES`/`REQUIRES` nel `CMakeLists.txt` del componente.
- API ESP-IDF rimossa o rinominata → porta il codice all'API di IDF 6.1; niente guardie
  `#if ESP_IDF_VERSION_MAJOR`.
- Nome FreeRTOS non dichiarato (`portTickType`, `portTICK_RATE_MS`, `xSemaphoreHandle`,
  `pcTaskGetTaskName`…) → `CONFIG_FREERTOS_ENABLE_BACKWARD_COMPATIBILITY` è disattivato: usa
  `TickType_t`, `portTICK_PERIOD_MS`, `SemaphoreHandle_t`, `pcTaskGetName`.
- `CONFIG_…` non dichiarato → nome sdkconfig deprecato (es. `CONFIG_CONSOLE_UART_NUM`,
  `CONFIG_TASK_WDT_TIMEOUT_S`): usa quello attuale (`CONFIG_ESP_CONSOLE_UART_NUM`,
  `CONFIG_ESP_TASK_WDT_TIMEOUT_S`).
- `git describe` fallisce fuori da un repo git → `OVMS_VERSION` vuota: non è un errore di build.
- Managed components: `managed_components/` si rigenera da `dependencies.lock`; non editarla.

Riporta all'utente: IDF usato, profilo sdkconfig, esito, dimensione app vs partizione, eventuali warning
nuovi introdotti dalle modifiche.
