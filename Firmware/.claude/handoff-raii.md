# Handoff — applicazione RAII al firmware OVMS v3

Scritto il 2026-12-04. **Nessuna riga di codice è stata ancora modificata per RAII.** Questo documento
contiene lo stato di partenza, il censimento completo fatto in sola lettura, il piano rivisto e le
decisioni ancora aperte. Leggere anche `.claude/rules/raii.md`, `.claude/agents/raii-refactorer.md`,
`.claude/skills/apply-raii/SKILL.md`.

## Stato di partenza

- Il firmware compila con **ESP-IDF 5.4.5** con **0 errori e 0 avvisi** (build completa, 1613 passi).
  `build/ovms3.bin` 4,2 MB, 42% libero nella partizione OTA.
- Verificato **solo in compilazione**: mai flashato né provato su un modulo.
- Dal 2026-12-04 il codice è in git: repository nella cartella padre
  (cartella del repository, con `Client`, `Firmware`, `PCB`), remoto
  `github.com/MirkoUgoliniDev/Open-Vehicle-Monitoring-System`. Il lavoro RAII era sul branch `RAII`
  (eliminato il 2026-12-06: ora è tutto in `main`, lo stato di allora è il tag `last-idf-5.4`). Le librerie di terze parti sono sorgenti normali (non submodule).
- Codice per IDF 3.3/4 e guardie `ESP_IDF_VERSION` rimossi (decisione dell'utente): serve IDF ≥ 5.4.
  Il build Make legacy (`Makefile`, `component.mk`) è sul disco ma non più mantenuto.
- L'ADC usa il driver `adc_oneshot` (`components/esp32adc`).

### Come compilare (PowerShell)

```powershell
. C:\Espressif\tools\Microsoft.v5.4.5.PowerShell_profile.ps1
$env:CMAKE_PROGRAM_PATH='C:\Program Files\Git\usr\bin'; $env:IDF_TARGET='esp32'
idf.py build *> <scratchpad>\buildN.log
```

- Build completa ≈ 15 minuti, incrementale 1–5: lanciarla in background e leggere il log.
- Avvisi: cercare `warning:`, `error:`, `FAILED` nel log. Una build incrementale mostra solo gli avvisi
  dei file ricompilati.
- **Mai compilare mentre l'utente compila da VS Code**: stessa cartella `build/`.

## Cosa esiste già

- Rule `raii.md` (con la sezione "Trappole note"), agent `raii-refactorer`, skill `apply-raii`.
- `OvmsMutexLock` / `OvmsRecMutexLock` (`main/ovms_mutex.h`): costruttore con timeout, `Lock()`,
  `Unlock()` idempotente, `IsLocked()`, `operator bool`, move ctor; **niente** `release()`. Un lock
  scaduto prosegue senza blocco: chi usa un timeout deve controllare `IsLocked()`.
- `ExternalRamAllocated` / `InternalRamAllocated`, `ExtRamAllocator`, `extram::string` (`main/ovms.h`).
  Tutta la memoria `malloc`/`ExternalRamMalloc`/`InternalRamMalloc`/`strdup`/`vasprintf` si libera con
  `free()`: basta un solo deleter.
- `MyConfig.Lock()` (Transaction) e `MongooseLock()` sono già RAII.
- **Non esistono**: `main/ovms_raii.h`, guard per `FILE*`, `DIR*`, buffer C.
- **`OvmsBuffer` è un nome già usato** (`components/ovms_buffer/src/ovms_buffer.h`, buffer circolare):
  il guard per la memoria si chiama `OvmsMallocPtr`.

## Censimento (lettura delle funzioni, 4 revisori, 2026-12-04)

Classi: **A** risorsa locale con più uscite (conversione ad alto valore) · **B** locale a uscita
singola · **C** proprietà trasferita o oggetto a vita lunga (resta manuale) · **D** bug già presente.

| Area | A | B | C | D |
|---|---|---|---|---|
| `main/` — vfs, config, command, test_framework, module | 2 | 19 | 23 | 11 |
| `main/` — resto | 2 | 29 | ~57 | 9 |
| ota, script, tls, ssh, can, obd2ecu, plugins, sdcard, zip | 14 | 27 | 36 | 15 |
| webserver, server v2/v3, pushover, poller, vehicle, canopen, cellular, wifi, bt | 3 | ~37 | ~66 | 8 |
| **Totale** | **21** | **~112** | **~182** | **~43** |

Più 16 punti con `new[]` liberato con `delete` senza `[]`.

Lettura: **RAII "classico" serve in una ventina di funzioni**, 10 delle quali in `ovms_ota`. Il valore
maggiore di questo lavoro sono i ~43 bug. Tutti i risultati vengono da lettura del codice: **nessuno
è stato riprodotto**. Copertura parziale dichiarata dai revisori: `console_ssh.cpp` 430-560 e 690-800,
`sdcard.cpp` e alcuni `canformat_*`/`canlog_*` solo via grep, `ovms_metrics.cpp` e
`ovms_netmanager.cpp` letti a tratti.

### Bug — gravi (crash, corruzione heap, esaurimento handle su percorsi raggiungibili)

| # | Dove | Problema |
|---|---|---|
| 1 | `components/can/src/canformat_gvret.cpp:134-183` | `free()` su puntatore avanzato dal parsing, a ogni riga GVRET ASCII: corruzione heap |
| 2 | `components/ovms_ota/src/ovms_ota.cpp:238,249` | doppio `fclose` sul percorso di successo di `ota_flash_vfs` |
| 3 | `components/ovms_ota/src/ovms_ota.cpp:986-995` | `AutoFlashSD`: file non chiuso se più grande della partizione, a ogni tentativo |
| 4 | `components/ovms_tls/src/ovms_tls.cpp:184-196` | `fclose(NULL)` se una voce di `/store/trustedca` non si apre |
| 5 | `components/ovms_plugins/src/ovms_plugins.cpp:948` | `fopen` non controllato in `OvmsPlugin::Download` |
| 6 | `main/ovms_config.cpp:775-776` | `DeregisterParam`: iteratore usato dopo `erase`, puntatore errato accodato per `delete` |
| 7 | `components/can/src/canlog_udpserver.cpp:262-275` | `erase` dentro il ciclo, poi `++it` |
| 8 | `components/ovms_plugins/src/ovms_plugins.cpp:1078-1085` | come sopra, in `UpdateRepo` |
| 9 | `main/ovms_module.cpp:535-552` | `allocate()`: placement new su `NULL`, puntatori statici non azzerati dopo `free`, `delete` su memoria `heap_caps_malloc` |
| 10 | `components/console_ssh/src/console_ssh.cpp:341-348` | `scp` interrotto: `m_file` e le directory di `m_dirs` restano aperti (max 5 file per volume) |
| 11 | `components/pushover/src/pushover.cpp:386-395` | `m_mgconn_mutex` resta bloccato se `MongooseLock` fallisce: nessun invio fino al riavvio |
| 12 | `main/ovms_utils.cpp:711-717` | `string_format`: buffer `vasprintf` in `unique_ptr<char[]>` (liberato con `delete[]`) |
| 13 | `main/ovms_netmanager.cpp:338-346` | `network connections list`: su timeout il chiamante libera un buffer ancora in uso dal task mongoose (RAII non basta) |

### Bug — leak

| # | Dove | Problema |
|---|---|---|
| 14 | `main/file_writer.cpp:80-101` | `FileWriter::printf` non libera mai il buffer; file non chiuso se `vasprintf` fallisce |
| 15 | `main/ovms_vfs.cpp:437` | `vfs stat`: contesto MD5 mai liberato |
| 16 | `main/ovms_vfs.cpp:707` | `VfsTailCommand`: fd non chiuso se il task non parte (manca il distruttore) |
| 17 | `main/ovms_command.cpp:805-809` | `cmd_run`: `BackgroundShell` perso se `Init()` fallisce |
| 18 | `main/background_shell.h:108-111` | stessa forma in `BackgroundShell::ExecuteCommand` |
| 19 | `main/ovms_command.cpp:1429-1439` | `OpenLogfile`: `FILE*` orfano se `StartLogTask` fallisce |
| 20 | `main/test_framework.cpp:272-277` | `test_heapcorruption`: `outbuf` perso sul ritorno anticipato |
| 21 | `main/buffered_shell.cpp:64-66` | `~BufferedShell` non rilascia `m_output` (latente) |
| 22 | `components/can/src/can.cpp:1237-1241` | `DeregisterCallback`: `CanFrameCallbackEntry` mai liberati (a ogni cambio veicolo) |
| 23 | `components/ovms_webserver/src/ovms_websockethandler.cpp:85-97` | `~WebSocketHandler`: job TX in corso non rilasciato |
| 24 | `components/esp32wifi/src/esp32wifi.cpp:1331-1336` | `EventWifiScanDone`: lista non liberata se `get_ap_records` fallisce |
| 25 | `components/ovms_script/srcduk/ovms_duktape.cpp:486-560` | `DukOvmsLoadModule`: `longjmp` salta `std::string`, `script`, `sf` |
| 26 | `components/ovms_script/srcduk/ovms_duktape.cpp:628-631` | `DuktapeObject::Couple`: oggetto e lock abbandonati se `duk_require_object` fallisce |
| 27 | `components/ovms_script/srcduk/ovms_duktape.cpp:844-853` | `DuktapeCallback`: `params` non liberati se Duktape è spento |
| 28 | `components/ovms_tls/src/ovms_tls.cpp:301-305` | certificato parziale non liberato su errore di parsing |
| 29 | `components/console_ssh/src/console_ssh.cpp:1114-1191` | `RSAKeyGenerator`: RNG e chiave non liberati sui ritorni di errore |
| 30 | `components/vehicle_smarted/src/ed_can_poll.cpp:871-878` | 4 array BMS mai liberati (distruttore assente) |
| 31 | `components/canopen/src/canopen_worker.cpp:103-107` | `CANopenNodeMetrics` non liberati |
| 32 | `components/vehicle_vweup/src/vweup_t26.cpp:189-197` | 3 semafori binari mai eliminati |
| 33 | `main/ovms_notify.cpp:495-500` | `RegisterReader` sovrascrive una voce senza liberarla (solo su doppio start) |

### Bug — altri

- **Concorrenza nel task di log** (`main/ovms_command.cpp`): `StopLogTask` tiene `m_logtask_mutex`
  durante un'attesa bloccante e può andare in deadlock con `CycleLogfile` (1374-1391); un LogTask che
  termina da solo corre con chi accoda (1290-1334).
- **Corsa alla distruzione**: `canlog::~canlog` e `obd2ecu::~obd2ecu` fanno `vTaskDelete` di un task
  che può avere un lock o un buffer in mano (confidenza bassa).
- **`new[]` + `delete` senza `[]`** (16 punti): `components/vehicle/vehicle_bms.cpp:54-62,200-208`,
  `vehicle_smarted/src/ed_can_poll.cpp:871-877`, `vehicle_boltev.cpp:204`, `vehicle_voltampera.cpp:195`.
- **Non di risorse, ma reale**: `vehicle_kiasoulev/src/kia_common.cpp:100` — `RestoreStatus` apre il
  file di stato con `"w"` e poi fa `fread`: lo tronca a ogni ripristino.
- **Allocazioni non controllate** (crash solo in OOM): `ovms_events.cpp` 649/679/709/739/743/407,
  `ovms_command.cpp:1728`, `buffered_shell.cpp:130`, `ovms_notify.cpp:175`, `ovms_commandstream.cpp:250`,
  `esp32bluetooth*.cpp`, `ovms_tls.cpp:82,190`, `obd2ecu.cpp:114`.
- **Altri difetti notati di passaggio** (da verificare, fuori tema RAII): `ovms_config.cpp:1298`
  (`buf[strlen-1]`), `ovms_partitions.cpp:426` (`upgrade_store` ritorna true anche se la riscrittura
  fallisce) e cicli sulla tabella senza limite, `zip_archive.cpp:258`, `canlog_udpserver.cpp:295`,
  `ovms_server_v2.cpp:538` e `:361`, `ovms_websockethandler.cpp:688`, `ovms_module.cpp:950`.

## Avanzamento

**2026-12-04 — bug corretti** (build pulita: 0 errori, 0 avvisi; verificati solo in compilazione).
Ogni segnalazione è stata riletta sul codice prima della correzione. Originali salvati in
`<scratchpad>/orig-bugfix/` (cartella temporanea della sessione, può sparire).

- Tabella "gravi": righe **1-12 corrette**. Riga 13 (`network connections list`) **aperta**.
- Tabella "leak": righe **14-20, 22-24, 30 corrette**. **Aperte**: 21 (`~BufferedShell`: proprietà
  ambigua quando il `LogBuffers` è fornito dal chiamante), 25-27 (Duktape/`longjmp`, Fase 5),
  28 (certificato parziale), 29 (`RSAKeyGenerator`), 31 (`CANopenNodeMetrics`), 32 (semafori
  `vweup_t26`), 33 (`RegisterReader`).
- `new[]`/`delete`: **tutti i 16 punti corretti**. Kia `RestoreStatus`: **corretto** (`"r"`).
- **Aperti**: concorrenza nel task di log, corse alla distruzione, allocazioni non controllate,
  "altri difetti notati di passaggio".

**2026-12-04 — RAII, Fasi 0 e 2-5 fatte sul branch `RAII`** (build completa 5.4.5: 0 errori, 0 avvisi;
solo compilazione, mai provato su hardware).

- **Fase 0**: `main/ovms_raii.h` con `OvmsFile`, `OvmsDir`, `OvmsMallocPtr<T>`. `OvmsOtaHandle` e
  `OvmsPartitionTable` stanno in `components/ovms_ota/src/ovms_partitions.h`; `FdGuard` è locale a
  `ovms_partitions.cpp`.
- **Fase 2 (OTA)**: `ota_flash_vfs`, `ota_flash_http`, `AutoFlashSD`, `AutoFlash`, `ovms_partition_copy`,
  `get_type`, `list`, `upgrade_store`, `downgrade_store`, `upgrade_factory`, `copy_store_one_file`,
  `copy_store`. Manuali: `ota_erase`, `table_read`, `table_rewrite`.
- **Fase 3**: `vfs_cp/cat/head/write/stat`, `HandleQueueAddHandler`, `ScheduleEvent`, `Parent`
  (`m_mutex` ora `OvmsMutex`), i `printf` con `vasprintf` (BackgroundShell, BufferedShell,
  StringWriter, FileWriter, NotifyStringf/Commandf, `string_format`), `tls_list`, `OvmsTLS::Reload`,
  `RSAKeyGenerator::Service`. Bug 28, 29, 33 corretti. **`OvmsConfig::Restore` resta manuale**
  (servirebbe `release()` su `OvmsMutexLock`).
- **Fase 4**: le 7 coppie nelle metriche; `OvmsWebServer::m_client_mutex` ora `OvmsMutex`.
  **`CANopenClient::m_mutex` resta grezzo**: `SevconClient` (Twizy) distrugge il client senza attendere
  i job in corso e `~OvmsMutex` andrebbe in abort.
- **Fase 5**: bug 25, 26, 27 corretti, più le stringhe degli header in `DuktapeHTTPRequest`.
- **Fase 6**: non iniziata (facoltativa).

**Trovati durante il lavoro, non corretti** (da decidere):
- `ovms_websockethandler.cpp` `EventListener`, ramo senza lock: cicla su `m_client_cnt` invece che su
  `m_client_slots.size()` e legge `m_client_slots` senza lock.
- `canopen_client.cpp` + `rt_sevcon.cpp:153`: `CANopenClient` distrutto con un task ancora in `ExecuteJob`.
- `ovms_partitions.cpp` `upgrade_store`: ritorna `true` anche se la riscrittura fallisce;
  `downgrade_store`: messaggio fuorviante se la riscrittura fallisce.
- Duktape, non sicuri rispetto a `longjmp`: `DuktapeObject::Push/Register/Deregister/Decouple/CallMethod`
  (lock tenuto attraverso chiamate `duk_*`), `RegisterDuktapeConsoleCommand`, `DukGetCallInfo`,
  `DukOvmsPrint`, i `CallMethod` di HTTP/VFS, `ovms_command.cpp` 850-908. `DukOvmsCommandRun` usa
  `duk_call` non protetta: un'eccezione JS in un comando registrato da script porta ad `abort()`.
- `ftell()` che restituisce -1 nel caricamento degli script (`new char[0]` e `fread` enorme).

## Piano rivisto

### Fase 0 — `main/ovms_raii.h`
Solo header, licenza MIT OVMS, guard `__OVMS_RAII_H__`. Classi non copiabili, distruttore idempotente,
`get()`, `release()`, `operator bool`, nessuna allocazione nel guard:
- `OvmsFile` — `FILE*`; `Close()` restituisce l'esito di `fclose` e disarma.
- `OvmsDir` — `DIR*`; `Close()` con esito.
- `OvmsMallocPtr<T>` — memoria liberabile con `free()`; costruttore che adotta un puntatore e accesso
  per out-parameter (`vasprintf(&p…)`, `FormatHexDump(&buf…)`); l'allocatore lo sceglie il chiamante.
- `OvmsOtaHandle` — `esp_ota_handle_t`; `End()` restituisce l'esito, il distruttore chiama
  `esp_ota_end` (non `abort`, per non cambiare comportamento). 13 punti di rilascio in 5 funzioni.
- Wrapper per la tabella partizioni (`ovms_partition_table_read` / `_free`), 5 utilizzatori.
Poi build completa a 0 avvisi.

### Fase 1 — Bug gravi (tabella "gravi", righe 1-12)
Correzioni piccole e locali, una voce in `changes.txt` ciascuna. La 13 richiede un progetto a parte.

### Fase 2 — `ovms_ota` (dove RAII rende di più)
`ota_flash_vfs`, `ota_flash_http`, `AutoFlashSD`, `AutoFlash`, `ovms_partition_copy`, le funzioni
`ovms_partition_table_*`, `copy_store`. Vincoli: ordine di rilascio lock → file → handle OTA; file
chiuso esplicitamente prima del commit; `AutoFlashSD` apre il file *prima* del lock; `closedir` a
`ovms_partitions.cpp:918` e `close`/`fsync` a 732-748 hanno esito controllato; la tabella per la
riscrittura resta in RAM interna.

### Fase 3 — Leak (righe 14-24, 28-29, 33) e casi A di `main/`
`vfs_cp`, `OvmsConfig::Restore` (attenzione: mutex tenuto apposta fino al riavvio), `ScheduleEvent`,
`HandleQueueAddHandler`, `Parent::DeleteChildren` (lock rilasciato prima di `DeleteTask`), più i
sei `printf` con `vasprintf` (un unico helper).

### Fase 4 — Mutex
- Le 7 coppie nelle metriche (`ovms_metrics.h:494,601,907,942,1004,1028`, `ovms_metrics.cpp:2361`):
  scope interno, `SetModified()` fuori. Percorso caldo (CAN/poller).
- `OvmsWebServer::m_client_mutex` e `CANopenClient::m_mutex`: sono `SemaphoreHandle_t` grezzi, vanno
  prima trasformati in `OvmsMutex` (attenzione: `~OvmsMutex` va in abort se un altro task lo tiene).
- Restano manuali: pushover `m_mgconn_mutex`, semafori `vweup_t26`, `DuktapeObject::Unref`.

### Fase 5 — `ovms_script/srcduk` (a parte)
Per via del `longjmp` di Duktape: righe 25-27 e `StartRequest`. Guard solo in scope interni chiusi
prima di ogni `duk_*` che può fallire.

### Fase 6 — Resto e casi B (facoltativa)
`server_v2`/`pushover` (`unique_ptr`, non oggetti sullo stack: sono sull'heap per risparmiare stack),
plugin, zip, tls, obd2ecu. I casi B si convertono solo dove semplificano.

### Moduli veicolo
Solo i bug dimostrati: righe 30 e 32, i `delete` senza `[]`, `kia_common.cpp:100`.

### Metodo
- Agente `raii-refactorer`, un componente per volta; copia dell'originale nello scratchpad prima.
- Build dopo ogni fase: 0 errori, 0 avvisi.
- Resoconto: funzioni convertite, casi lasciati manuali e perché, bug corretti.
- `changes.txt`: una voce per bug; conversioni senza effetto visibile in una voce unica.

## Da non convertire

Oggetti che si autodistruggono (`delete this`: `OvmsCommandTask`, `BackgroundShell`, `VfsTailCommand`,
`HttpDataSender`, `HttpCommandStream`), contatori di riferimento (`LogBuffers`, oggetti Duktape),
oggetti in `nc->user_data` di mongoose, payload della coda eventi (`FreeQueueSignalEvent` resta
l'unico punto di rilascio), registri e singleton, periferiche, array BMS, `test_realloc`, hook di
allocazione (Duktape, wolfSSL), handler di panic.

## Decisioni aperte (da chiedere all'utente prima di partire)

1. Partire dai bug (Fasi 1-3) e fare RAII dove serve, come nel piano rivisto, o RAII sistematico
   come pensato all'inizio? Raccomandazione: piano rivisto.
2. Moduli veicolo: solo i bug dimostrati (raccomandato) o anche le conversioni?
3. Controlli `if (!p)` dopo `new`: lasciarli come sono (raccomandato) o renderli vivi passando a
   `malloc`, cambiando il comportamento in OOM da riavvio a messaggio di errore?
4. Fermarsi per un controllo dopo ogni fase, o proseguire?
5. Aggiornare gli altri agent e skill che citano ancora IDF 3.3 e il build Make?
6. Eliminare i file del build Make legacy?

## Preferenze dell'utente (Mirko)

- Risposte in italiano; codice, commenti, log e changelog in inglese.
- Vuole lavoro autonomo fino a build pulita, con agenti esperti, senza interruzioni per scelte
  tecniche; le decisioni sopra sono però sue.
- Compila dall'estensione ESP-IDF di VS Code; configurazione in `.vscode/settings.json`.

## Verifica del 2026-12-06 (branch `esp32s3`, IDF 6.1.1)

Sei revisori in sola lettura su tutto il codice OVMS (non le librerie di terze parti), poi rilettura
e correzione dei punti confermati. Solo compilato, niente provato su hardware. Le voci sono in
`changes.txt` ("Resource management review of all OVMS components").

**Corretti**: `OvmsRecMutex::Unlock` (contatore dopo il give), copia vietata su `OvmsMutex` /
`OvmsRecMutex` / `OvmsSemaphore`, self-reset dei guard in `ovms_raii.h`, binding Duktape di
`ovms_config.cpp` (lock mai tenuto attraverso `duk_*`), `OvmsMetricString::DukPush`,
`test_heapcorruption`; `~dbcMessage`; ordine task/coda in `canopen`, `canopen_worker`, `retools`,
`retools_pid`; `CANopenNodeMetrics`; `retools` (filtro perso, `end()` dereferenziato),
`retools_testerpresent` (iteratore dopo `erase`); TAG di `canlog_udpserver`; serie standard del
poller e `m_pollsignal` al cambio veicolo; distruttori di bmwi3, minise, renaultzoe_ph2, kianiroev,
kiasoulev, nissanleaf, teslaroadster, vweup (anche `StartJobTask` ripetuto e i tre semafori, ex
riga 32), mitsubishi, hyundai_ioniq5, thinkcity, maxus_edeliver3, maxus_euniq56, niu_gtevo;
plugin duplicato; ordine di `delete MyOvmsServerV2` nel wizard.

**Segnalati e NON corretti** (richiedono una scelta di progetto o non sono riproducibili a banco):
- `network connections list` su timeout (ex riga 13) e job `static` condiviso.
- `PasswordContext` perso se la console muore al prompt `Password:` (`ovms_command.cpp`).
- `BackgroundShell` usato dopo `exit` in `cmd_run`; `TaskBase::Kill` in corsa con la fine del task;
  `~OvmsTimer` con callback in corso; mutex/semafori senza controllo dell'handle `NULL`.
- `OvmsConfig::Restore` ancora manuale; `~BufferedShell` (ex riga 21); `SetBuffer` senza chiamanti.
- Parser DBC (`dbc_parser.y`): token e segnale persi sui rami di errore e sulle regole
  `BA_DEF_`; chiavi duplicate in `AddNode` / `AddValueTable` / `AddMessage`; buffer flex perso con
  `LoadFile` seguito da `LoadString`.
- Logger CAN di rete: puntatore globale unico per tipo (un secondo logger fallito azzera il primo);
  `m_buslist` non invalidata da `swcan::Init`; corse alla distruzione di `canlog` e `obd2ecu`.
- `esp32bluetooth` `StartService` / `StopService`: init parziale non annullata sugli errori.
- `ovms_location`: `ReloadMap` / `location_action` liberano oggetti letti senza lock da
  `UpdateLocations`.
- `vehicle_duktape.cpp` `DukOvmsVehicleObdRequest` e `DukOvmsPollerPollAdd`: locali vive
  attraverso `duk_*`; gli altri punti Duktape già elencati sopra restano aperti.
- `ovms_http` / `ovms_nethttp`: `m_buf` sovrascritto su una seconda `Request()` senza `Reset()`.
- `ovms_duk_http.cpp`: richiesta persa se un redirect non riparte; guard usato dopo `Unref()`.
- `ovms_commandstream.cpp`: task non creato non gestito; `m_nc = NULL` prima di `ProcessQueue()`.
- `console_ssh`: contesto wolfSSH liberato prima delle sessioni allo stop della rete;
  `RSAKeyGenerator` ucciso a metà.
- `pushover`: doppio `Unlock` di `m_mgconn_mutex` su connessione fallita.
- `ovms_webserver`: `m_file_opts` riscritto senza `MongooseLock`; handler precedente orfano su una
  seconda richiesta; `EventListener` del websocket legge `m_client_slots` senza lock.
- Moduli veicolo: ~60 metriche `xse.*` di smarted create senza `Find`; filtri software del
  poller mai rimossi (renaultzoe_ph2, niu_gtevo); comandi `xnl`, `zoe`, `xse`, `xsq`, `xvu`, `xji`
  non deregistrati ma con controllo di tipo; `ed_savestatus.cpp:61` `fscanf` senza limiti.
- Conversioni solo estetiche lasciate: `EventWifiScanDone`, `tpms_set`,
  `OvmsNetTcpConnection::Connect`, `canformat_gvret_ascii::put`, `dbc::LoadFile`, `ProcessCommand`
  del server V2, `SendMessageOpt` di pushover, `printf` / `write` della console SSH.
