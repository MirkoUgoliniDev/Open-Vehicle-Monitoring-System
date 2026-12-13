---
paths:
  - "components/vehicle*/**"
  - "components/poller/**"
---

# Moduli veicolo

- Un veicolo = un componente `components/vehicle_<nome>` con `src/`, `docs/index.rst` e
  `CMakeLists.txt`; sorgenti compilati solo se `CONFIG_OVMS_VEHICLE_<X>`.
- `CMakeLists.txt` con `PRIV_REQUIRES "main"` e **`WHOLE_ARCHIVE`**. Senza, la registrazione statica
  sparisce al link.
- Registrazione con oggetto statico `init_priority(9000)` → `MyVehicleFactory.RegisterVehicle<T>(code, name)`.
  Non cambiare codici tipo esistenti (sono salvati nella config utente `auto vehicle.type`).
- Metriche standard prima (`StdMetrics.ms_v_*`); custom con prefisso `x<sigla>` unico del veicolo.
  Non rinominare metriche/config già rilasciate.
- Parsing: controlla `length`/DLC prima di leggere, endianness esplicita, valida range e sentinelle.
  Niente `static` locali per stato del veicolo: usa membri della classe (il modulo può essere ricreato).
- Poller: in stato 0 (spento) polla il minimo indispensabile e con intervalli lunghi per non svegliare le
  ECU e non scaricare la 12 V; transizioni con `PollSetState()`.
- `IncomingFrameCanN` / `IncomingPollReply` girano nel task CAN/poller: veloci, niente I/O o attese.
- Bus in `CAN_MODE_LISTEN` se il veicolo non deve trasmettere; ogni trasmissione attiva (comandi,
  wakeup, TesterPresent) protetta da config e documentata.
- Il distruttore deregistra comandi, eventi (`DeregisterEvent(TAG)`), metriche custom e pagine web.
- Aggiorna `docs/index.rst` (tabella Support Overview) e `changes.txt`.
