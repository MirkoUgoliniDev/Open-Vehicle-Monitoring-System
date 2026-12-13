---
name: add-metric-config-command
description: Aggiunge a un modulo OVMS una metrica custom, un parametro di config, un comando shell, un listener di eventi o una pagina web, con la pulizia corretta nel distruttore. Usala per estendere un veicolo o un componente esistente.
---

# Metriche, config, comandi, eventi, web

Lavora nel costruttore del modulo e rispecchia ogni registrazione nel distruttore.

## Metrica custom (`main/ovms_metrics.h`, stale in `main/metrics_standard.h`)
```cpp
m_cell_dmax = MyMetrics.InitFloat("x??.b.cell.dmax", SM_STALE_MID, 0, Volts);
m_trip_cnt  = MyMetrics.InitInt("x??.v.trip.count", SM_STALE_NONE, 0, Other, true /*persist*/);
```
- Prima cerca un equivalente in `StdMetrics.ms_v_*` (`main/metrics_standard.h`): usa quello.
- Nome `x<sigla>.<area>.<nome>`: aree usate `b` batteria, `c` ricarica, `v`/`e` veicolo/ambiente,
  `p` posizione, `m` motore, `i` inverter, `t` TPMS.
- Unità da `metric_unit_t` (`Volts`, `Amps`, `kW`, `kWh`, `Celcius` — sic —, `Kilometers`, `Percentage`…).
- `persist=true` solo per contatori che devono sopravvivere al reboot (spazio RTC limitato).
- Distruttore: `MyMetrics.DeregisterMetric(m_cell_dmax);`

## Config
```cpp
MyConfig.RegisterParam("x??", "<Name> configuration", true, true);
int limit = MyConfig.GetParamValueInt("x??", "soc.limit", 80);
```
Reagisci ai cambi con l'override `ConfigChanged(OvmsConfigParam* param)` (filtra
`param->GetName() == "x??"`). Il dato è salvato in `/store/ovms_config/x??`.

## Comando shell
```cpp
OvmsCommand* cmd = MyCommandApp.RegisterCommand("x??", "<Name> commands");
cmd->RegisterCommand("status", "Show status", ShellStatus, "", 0, 0, true);

void OvmsVehicle<Nome>::ShellStatus(int verbosity, OvmsWriter* writer, OvmsCommand* cmd,
                                   int argc, const char* const* argv)
  {
  OvmsVehicle<Nome>* v = (OvmsVehicle<Nome>*) MyVehicleFactory.ActiveVehicle();
  if (!v) { writer->puts("ERROR: vehicle not active"); return; }
  writer->printf("SOC: %.1f%%\n", StdMetrics.ms_v_bat_soc->AsFloat());
  }
```
Callback `static`. `secure=true` per comandi che cambiano stato. Distruttore:
`MyCommandApp.UnregisterCommand("x??");`

## Eventi
```cpp
using namespace std::placeholders;
MyEvents.RegisterEvent(TAG, "vehicle.charge.start",
  std::bind(&OvmsVehicle<Nome>::EventListener, this, _1, _2));
MyEvents.SignalEvent("vehicle.<nome>.something", NULL);
```
Distruttore: `MyEvents.DeregisterEvent(TAG);`. Listener brevi, niente blocchi.

## Pagina web (solo se `CONFIG_OVMS_COMP_WEBSERVER`)
```cpp
#ifdef CONFIG_OVMS_COMP_WEBSERVER
MyWebServer.RegisterPage("/x??/features", "Features", WebCfgFeatures, PageMenu_Vehicle, PageAuth_Cookie);
#endif
```
Mettila in un file `src/<sigla>_web.cpp` (aggiungilo a CMakeLists) e deregistra con
`MyWebServer.DeregisterPage("/x??/features")`. Modelli: `vehicle_vweup/src/vweup_web.cpp`,
`vehicle_boltev/src/va_web.cpp`.

Finito: aggiorna `docs/index.rst` del veicolo e `changes.txt` elencando nuove metriche/config/comandi.
