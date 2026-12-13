# CLAUDE.md — OVMS v3 Firmware

Guida per Claude Code su questo repository. Rispondi all'utente in **italiano**; codice, commenti, log e
messaggi di commit restano in **inglese** come nel resto del progetto upstream.

## Cos'è

Firmware **Open Vehicle Monitoring System v3** (progetto CMake `ovms3`) basato su **ESP32-S3**
(scheda di riferimento: mainboard OVMS con ESP32-S3-WROOM-1U-N16R8 e scheda modem OVMS_Modem; i moduli OVMS originali hw 3.0 / 3.1
con ESP32 classico non sono più supportati da questa copia). Il modulo si collega
alla presa OBD-II / ai bus CAN del veicolo, legge dati (SOC, temperature, ricarica, GPS…), li espone come
**metriche** e li pubblica verso server OVMS v2/v3 (MQTT), app, web UI integrata, Home Assistant.

Linguaggio: **C++ (gnu++11/14)** con un po' di C. Framework: **ESP-IDF** + FreeRTOS.

## Toolchain e versione ESP-IDF — attenzione

- Questa copia locale compila **solo con ESP-IDF 6.1** (verificata con **6.1.1**, GCC 15,
  Mbed TLS 4, picolibc). Per decisione dell'utente (2026-12-04) il codice per le versioni di
  ESP-IDF precedenti è stato rimosso e il firmware è stato portato a IDF 6: **non compila con
  versioni precedenti**. Non reintrodurre guardie `ESP_IDF_VERSION` di compatibilità. L'ultimo
  stato che compila con IDF 5.4.5 è il tag git `last-idf-5.4`.
- **Unico branch git: `main`** (decisione dell'utente, 2026-12-06). I vecchi branch `RAII`,
  `idf-6.1` ed `esp32s3` sono stati eliminati; i due stati storici restano come tag
  (`last-idf-5.4`, `last-esp32-classic`). Non ricreare branch di lunga durata.
- Conseguenze di IDF 6 da ricordare: cJSON è il componente gestito `espressif/cjson`
  (`main/idf_component.yml`); Mbed TLS 4 espone AES/HMAC/PBKDF2 solo come header privati
  (`mbedtls/private/…`, usati da libzip) e il resto passa da PSA; wolfSSL usa AES/SHA software;
  il C di default è C23 (zlib è compilato come gnu17).
- Unico build system: **CMake** (`CMakeLists.txt` in root e in ogni componente, `idf.py`). Il vecchio
  build con `make` è stato rimosso dal repository (decisione dell'utente, 2026-12-05): non
  reintrodurlo.
- `CONFIG_FREERTOS_ENABLE_BACKWARD_COMPATIBILITY` è disattivato: non usare i nomi FreeRTOS storici
  (`portTickType`, `portTICK_RATE_MS`, `xSemaphoreHandle`, `pcTaskGetTaskName`…); usa `TickType_t`,
  `portTICK_PERIOD_MS`, `SemaphoreHandle_t`, `pcTaskGetName`.
- Non usare i nomi deprecati delle opzioni sdkconfig (es. `CONFIG_CONSOLE_UART_NUM`,
  `CONFIG_TASK_WDT_TIMEOUT_S`); usa quelli attuali (`CONFIG_ESP_CONSOLE_UART_NUM`,
  `CONFIG_ESP_TASK_WDT_TIMEOUT_S`).
- **Unico target: `esp32s3`.** Per decisione dell'utente (2026-12-05) il
  supporto all'ESP32 classico è stato rimosso (codice del driver CAN, profili sdkconfig hw 3.x e
  LilyGO, mappe pin): non reintrodurre rami `CONFIG_IDF_TARGET_ESP32`. L'ultimo stato che compila
  per ESP32 classico è il tag git `last-esp32-classic`. Scheda di riferimento (dal 2026-12-12): **mainboard OVMS** (KiCad
  `../PCB/hardware/kicad/OVMS_Mainboard`) con ESP32-S3-WROOM-1U-N16R8 (16 MB flash, 8 MB PSRAM
  ottale) e scheda modem `OVMS_Modem` (SIM7600G) su JP1; profilo `support/sdkconfig.idf6.esp32s3`,
  mappa pin `components/gpio_maps/ovms_mainboard_s3.h` (ricavata dalla netlist). Sulla scheda: CAN1
  TWAI + 2 MCP2515 (CAN2/CAN3), microSD, ADC 12 V, modem con PWRKEY e RESET **attivi alti**, STATUS
  (GPIO19), interruttore di alimentazione del modem (GPIO10), LED WS2812B (dati 48, alimentazione 47),
  console solo su UART0 (header J8, nessuna USB). Non ci sono MAX7317, SWCAN ed EXT12V: la mappa
  blocca la build se sono attivi. La vecchia mappa `esp32s3_devkitc1.h` resta per il dev kit.
  Gli header ROM si includono tramite `main/ovms_rom.h`. I pin stanno **solo** nel file di mappa
  scelto con `CONFIG_OVMS_GPIO_MAP_FILE` (default `ovms_mainboard_s3.h`): la scelta hw 3.0 / 3.1
  (`OVMS_HW_BASE_*`), la mappa pin di default dell'ESP32 in `ovms_peripherals.h` e le opzioni
  `OVMS_HW_DEFAULT_GPIO_MAP` / `OVMS_HW_REMAP_GPIO` sono state rimosse: non reintrodurle.
  `GetOVMSProduct()` restituisce `esp32s3` (percorso degli URL OTA). Verificato su hardware (2026-12-05):
  avvio, PSRAM, WiFi AP sul dev kit; la mainboard nuova non è ancora stata provata.
- L'utente compila da VS Code in `build/` con `sdkconfig`; da terminale usa una cartella separata:
  `idf.py -B build-s3 -D SDKCONFIG=sdkconfig.s3 build` (entrambi ignorati da git), mai mentre
  l'utente sta compilando.
- Cartella di lavoro: `Firmware/` dentro il repository (sviluppo su Windows).

## Build, flash, monitor (riassunto — dettagli nella skill `build-firmware`)

```powershell
. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1   # attiva ESP-IDF 6.1.1
$env:CMAKE_PROGRAM_PATH='C:\Program Files\Git\usr\bin'
$env:IDF_TARGET='esp32s3'
cp support/sdkconfig.idf6.esp32s3 sdkconfig      # una volta; sdkconfig è in .gitignore
idf.py menuconfig                              # menu "OVMS" (main/Kconfig)
idf.py build
idf.py -p COMx -b 921600 flash monitor         # COM3, COM4…
```

Profilo sdkconfig in `support/`: `sdkconfig.idf6.esp32s3` (unico, verificato con IDF 6.1.1).
Partizioni (`partitions.csv`, flash 16 MB): `nvs` 0x9000, `otadata`, `phy_init`, `ota_0` 7M @0x10000,
`ota_1` 7M @0x710000, `store` (FAT, config utente) @0xe10000. Il vecchio layout 16M con `factory` e la tabella di update sono in `support/`.
La versione firmware viene da `git describe --always --tags --dirty` (macro `OVMS_VERSION`).

## Struttura del repository

| Percorso | Contenuto |
|---|---|
| `main/` | Core: avvio (`ovms_main.cpp`, `app_main`), `Housekeeping`, `Peripherals`, config, comandi/console, eventi, metriche, notify, timer, VFS, boot/crash handling (`ovms_boot.*`, `ovms_boot.ld`), `main/Kconfig` (tutte le opzioni OVMS). |
| `components/vehicle/` | Classe base `OvmsVehicle`, `MyVehicleFactory`, BMS (`vehicle_bms.cpp`), shell `vehicle …`, binding Duktape. |
| `components/poller/` | `OvmsPoller`: polling OBD-II/UDS su ISO-TP (std, ext-addr, 29-bit) e VW TP2.0. |
| `components/vehicle_*` | ~55 moduli veicolo (uno per componente). `vehicle_maxus_t90` (tipo `MT90`) è un modulo locale non upstream. |
| `components/can`, `esp32can`, `mcp2515`, `swcan`, `dbc`, `canopen` | Driver e framework CAN (CAN1 = ESP32 TWAI, CAN2/CAN3 = MCP2515 su SPI), logging/play CAN (crtd, gvret, pcap…), DBC. |
| `components/ovms_server_v2`, `ovms_server_v3` | Protocollo server OVMS v2 e MQTT v3. |
| `components/ovms_webserver` | Web UI (mongoose); pagine registrate con `MyWebServer.RegisterPage`. |
| `components/ovms_script`, `duktape`, `ovms_plugins` | Scripting JavaScript (Duktape) e plugin. |
| `components/ovms_cellular`, `simcom` | Modem SIMCOM 5360/7000/7600/7670, GPS, PPP. |
| `components/esp32wifi`, `esp32bluetooth`, `ovms_mdns`, `console_ssh`, `console_telnet`, `ovms_ota`, `sdcard`, `ovms_tls`, `pushover`, `powermgmt`, `ext12v`, `ovms_tpms`, `obd2ecu`, `retools*` | Servizi di sistema e strumenti di reverse engineering CAN. |
| `components/max7317`, `pcp`, `gpio_maps`, `esp32adc`, `spi` | I/O expander EGPIO, power control, mappe GPIO hardware. |
| `support/` | sdkconfig di riferimento, tabelle partizioni, `buildplugins.pl`, `a2l`. |
| `tests/` | Simulatori host (es. `sim_voltampera.pl`, risposte poll simulate). |
| `html/`, `latex/` | Output Doxygen generato: **non modificare**. |
| `changes.txt` | Changelog: ogni modifica funzionale va annotata qui (vedi rule). |
| `knownissues.txt`, `todo.txt` | Note progetto. |

## Architettura runtime

1. **Inizializzazione statica**: quasi tutti i sottosistemi sono singleton globali (`MyConfig`, `MyEvents`,
   `MyMetrics`, `MyCommandApp`, `MyVehicleFactory`, `MyWebServer`, …) costruiti prima di `app_main` con
   `__attribute__((init_priority(N)))`. L'ordine conta. Priorità di riferimento:
   150 watchdog · 1010 comandi · 1100 boot · 1200 eventi · 1400 config · 1500 time · 1800/1810 metriche e
   standard metrics · 1820 notify · 2000 vehicle factory · 4000 PCP · 4500–4580 CAN/log/play ·
   4600–4660 cellular/simcom · 5100 module · 6000–6200 server · 7000 poller/canopen/obd2ecu ·
   7100 plugins · 8000 wifi · 8010+ bluetooth · 8200 webserver · 8300 ssh/telnet · 8500 powermgmt ·
   8800 retools · 8999 netmanager · **9000 registrazione moduli veicolo** · 9900 version.
   Un oggetto può usare solo singleton con priorità più bassa (già costruiti).
2. `app_main` (`main/ovms_main.cpp`): NVS, `MyBoot.Init()`, mount config (`/store`), logging, crea
   `Housekeeping`, che avvia `Peripherals`, ticker e l'autostart (incluso il tipo veicolo da config
   `auto vehicle.type`).
3. **Eventi** (`MyEvents`): stringhe come `ticker.1`, `ticker.60`, `vehicle.on`, `vehicle.charge.start`,
   `config.changed`, `system.modem.received.ussd`. Si ascoltano con `MyEvents.RegisterEvent(TAG, "name",
   std::bind(...))` e si emettono con `MyEvents.SignalEvent("name", data)`. Il task eventi è unico: i
   listener devono essere veloci e non bloccanti.
4. **Metriche** (`MyMetrics`, `main/ovms_metrics.*`): valori tipizzati con unità e timestamp.
   Standard in `main/metrics_standard.*` (`StdMetrics.ms_v_bat_soc`, `ms_v_env_on`, `ms_v_pos_odometer`…),
   custom per veicolo con prefisso `x<sigla>` (es. `xmt.v.hvac.temp`, `xvu.b.time.parked`).
5. **Config** (`MyConfig`): istanze `param/instance` persistite su `/store/ovms_config/`.
   `RegisterParam("xvu", "VW e-Up", true, true)`, `GetParamValue/Int/Float/Bool(param, inst, default)`.
6. **Comandi** (`MyCommandApp`): albero comandi della shell (seriale, SSH, telnet, web, SMS, server).
   `MyCommandApp.RegisterCommand(name, title, callback, usage, min, max, secure)` con callback
   `void fn(int verbosity, OvmsWriter* writer, OvmsCommand* cmd, int argc, const char* const* argv)`.
7. **Veicolo**: una sola istanza attiva di una sottoclasse di `OvmsVehicle`, creata da `MyVehicleFactory`
   in base al tipo (`vehicle module MT90`). Riceve frame CAN (`IncomingFrameCan1..4`), risposte poll
   (`IncomingPollReply`), ticker (`Ticker1/10/60/300/600/3600`), comandi standard (`CommandLock`,
   `CommandStartCharge`… restituiscono `Success/Fail/NotImplemented`), notifiche di stato.

## Moduli veicolo — schema

```
components/vehicle_<nome>/
  CMakeLists.txt     # sorgenti solo se CONFIG_OVMS_VEHICLE_<X>; PRIV_REQUIRES "main"; WHOLE_ARCHIVE
  docs/index.rst     # pagina utente (tipo veicolo, tabella supporto, installazione)
  src/vehicle_<nome>.h/.cpp
```

- Opzione `config OVMS_VEHICLE_<X>` nel menu "Vehicle Support" di `main/Kconfig` (con
  `depends on OVMS_COMP_POLLER` / `OVMS_VEHICLE_OBDII` se serve).
- Registrazione: classe `…Init` statica con `init_priority(9000)` che chiama
  `MyVehicleFactory.RegisterVehicle<Classe>("CODE", "Nome leggibile")`.
- `WHOLE_ARCHIVE` in `idf_component_register` è **obbligatorio**: senza, il linker scarta l'oggetto
  di registrazione e il veicolo non compare.
- Riferimenti: `vehicle_demo` (minimo), `vehicle_maxus_t90` (OBDII + poll UDS 0x22), `vehicle_vweup`
  (completo: shell, web, config, poller multi-stato), `vehicle_hyundai_ioniq5` (eventi, BMS, web).

Poll list (`OvmsPoller::poll_pid_t`):
`{ txid, rxid, VEHICLE_POLL_TYPE_READDATA, pid, { t_stato0, t_stato1, t_stato2 }, pollbus, ISOTP_STD }`,
terminata da `POLL_LIST_END`; si attiva con `PollSetPidList(m_can1, lista)` e `PollSetState(n)`.
Intervalli in secondi, 0 = non pollare in quello stato. In stato "spento" polla il minimo per non tenere
sveglie le centraline e scaricare la 12 V.

## Convenzioni (dettagli in `.claude/rules/`)

- Header licenza MIT OVMS in testa ai file; include guard `__NOME_H__`.
- Stile **Whitesmiths, indent 2 spazi** (graffe indentate allo stesso livello del corpo) nel codice
  upstream; mantieni lo stile del file che modifichi.
- `#include "ovms_log.h"` + `static const char *TAG = "v-xxx";` e `ESP_LOGx(TAG, …)`.
- Niente eccezioni/RTTI pesanti; attenzione a stack dei task e heap interno (usa
  `ExternalRamAllocated` / SPIRAM per buffer grandi).
- Ogni cambiamento visibile → voce in `changes.txt` sotto il blocco `????-??-?? ??? ??????? OTA release`.

## Agent, skill e rules disponibili

- Agents (`.claude/agents/`): `firmware-reviewer`, `vehicle-module-engineer`, `can-protocol-analyst`,
  `build-engineer`, `raii-refactorer`, `board-manager-engineer`.
- Skills (`.claude/skills/`): `build-firmware`, `flash-monitor`, `add-vehicle-module`,
  `add-metric-config-command`, `decode-can-data`, `update-changelog`, `apply-raii`,
  `esp-board-manager` (ESP Board Manager: scheda descritta in YAML; non ancora nel progetto).
- Rules (`.claude/rules/`): `cpp-style`, `vehicle-modules`, `build-system`, `runtime-safety`,
  `metrics-config-events`, `docs-and-changelog`, `raii`, `board-manager`.

## Cose da non fare

- Non modificare `html/`, `latex/`, `managed_components/`, `build/`, `sdkconfig*` generati.
- Non cambiare `partitions.csv` senza considerare gli aggiornamenti OTA dei moduli già in campo.
- Non inviare frame CAN in scrittura (comandi, `CAN_MODE_ACTIVE` con TX) su un veicolo reale senza
  conferma esplicita dell'utente: rischio per il veicolo.
- Non rinominare metriche/config esistenti: app, server e script degli utenti dipendono dai nomi.
