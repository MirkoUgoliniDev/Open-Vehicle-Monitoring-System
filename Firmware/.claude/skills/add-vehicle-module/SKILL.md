---
name: add-vehicle-module
description: Crea un nuovo modulo veicolo OVMS (components/vehicle_<nome>) con Kconfig, CMake, docs e registrazione nella factory. Usala quando l'utente vuole supportare un nuovo veicolo.
---

# Aggiungere un modulo veicolo

Prendi come modello `components/vehicle_maxus_t90` (OBD-II + UDS) o `vehicle_demo` (minimo).
Scegli: **nome componente** `vehicle_<marca_modello>`, **codice tipo** 2–4 lettere maiuscole (es. `MT90`),
**sigla metriche/config** `x<2 lettere>` non già usata (`grep -rn '"x..\.' components/vehicle_*`).

## 1. Kconfig (`main/Kconfig`, menu "Vehicle Support")
```
config OVMS_VEHICLE_<X>
    bool "Include support for <Name> vehicle"
    default y
    depends on OVMS
    depends on OVMS_COMP_POLLER        # se usa il poller
    help
        Enable to include support for <Name>.
```
Se deriva da `OvmsVehicleOBDII` aggiungi `depends on OVMS_VEHICLE_OBDII`. Aggiungi
`CONFIG_OVMS_VEHICLE_<X>=y` in `support/sdkconfig.idf6.esp32s3` se deve essere nel build standard.

## 2. File del componente
`CMakeLists.txt`:
```cmake
set(srcs)
set(include_dirs)

if (CONFIG_OVMS_VEHICLE_<X>)
  list(APPEND srcs "src/vehicle_<nome>.cpp")
  list(APPEND include_dirs "src")
endif ()

# requirements can't depend on config
idf_component_register(SRCS ${srcs}
                       INCLUDE_DIRS ${include_dirs}
                       PRIV_REQUIRES "main"
                       WHOLE_ARCHIVE)
```
`WHOLE_ARCHIVE` è obbligatorio: senza, il linker scarta l'oggetto di registrazione.

## 3. Header e sorgente (stile Whitesmiths, 2 spazi, licenza MIT OVMS in testa)
```cpp
#include "ovms_log.h"
static const char *TAG = "v-<nome>";

#include "vehicle_<nome>.h"
#include "metrics_standard.h"

OvmsVehicle<Nome>::OvmsVehicle<Nome>()
  {
  ESP_LOGI(TAG, "Start <Name> vehicle module");
  RegisterCanBus(1, CAN_MODE_ACTIVE, CAN_SPEED_500KBPS);   // LISTEN se non serve trasmettere
  m_xyz = MyMetrics.InitFloat("x??.b.xyz", SM_STALE_MID, 0, kWh);
  MyConfig.RegisterParam("x??", "<Name>", true, true);
  PollSetPidList(m_can1, <nome>_polls);
  PollSetState(0);
  }

OvmsVehicle<Nome>::~OvmsVehicle<Nome>()
  {
  ESP_LOGI(TAG, "Stop <Name> vehicle module");
  // deregistra comandi/eventi/metriche custom/pagine web creati nel costruttore
  }

class OvmsVehicle<Nome>Init
  {
  public: OvmsVehicle<Nome>Init();
  } MyOvmsVehicle<Nome>Init  __attribute__ ((init_priority (9000)));

OvmsVehicle<Nome>Init::OvmsVehicle<Nome>Init()
  {
  ESP_LOGI(TAG, "Registering Vehicle: <Name> (9000)");
  MyVehicleFactory.RegisterVehicle<OvmsVehicle<Nome>>("<CODE>", "<Name>");
  }
```
Poll list:
```cpp
static const OvmsPoller::poll_pid_t <nome>_polls[] =
  {
  // tx,   rx,    type,                      pid,    {off, on, charge}, bus, protocol
  { 0x7e4, 0x7ec, VEHICLE_POLL_TYPE_READDATA, 0x0101, {   0, 10,  10 },  0,   ISOTP_STD },
  POLL_LIST_END
  };
```
Override tipici: `IncomingFrameCan1`, `IncomingPollReply`, `Ticker1/10/60`, `Command*`.

## 4. Documentazione e changelog
- `docs/index.rst`: titolo, "Vehicle Type: **CODE**", tabella "Support Overview" (copia da `vehicle_demo`).
- Voce in `changes.txt` (skill `update-changelog`), con elenco nuove metriche e config.

## 5. Verifica
`idf.py reconfigure build`, poi sul modulo: `vehicle list` (deve comparire il codice),
`vehicle module <CODE>`, `metrics list x??`, `poller status` / `poller times`.
