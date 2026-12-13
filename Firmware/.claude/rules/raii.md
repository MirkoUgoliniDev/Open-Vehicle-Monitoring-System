---
paths:
  - "main/**/*.{c,cpp,h}"
  - "components/**/*.{c,cpp,h}"
---

# RAII — gestione delle risorse

Ogni risorsa (memoria, file, directory, mutex, handle di driver, registrazioni) ha **un proprietario**
il cui distruttore la rilascia. Il firmware compila **senza eccezioni**: qui RAII serve a rendere
corretti i `return` anticipati e i rami di errore, non lo stack unwinding.

## Regole

- **Mutex**: usa `OvmsMutexLock lock(&m_mutex);` / `OvmsRecMutexLock` (`main/ovms_mutex.h`). Niente
  coppie `Lock()`/`Unlock()` o `xSemaphoreTake`/`xSemaphoreGive` quando il blocco è lessicale. Per
  rilasciare prima della fine della funzione apri uno scope `{ … }`, non chiamare `Unlock()` a mano.
- **File e directory**: `FILE*` e `DIR*` vanno tenuti in un guard RAII (`main/ovms_raii.h`: `OvmsFile`,
  `OvmsDir`), mai `fopen` + `fclose` su più rami di uscita.
- **Buffer C** (`malloc`, `strdup`, `ExternalRamMalloc`, `heap_caps_malloc`…): guard RAII
  (`OvmsMallocPtr` / `std::unique_ptr` con deleter `free`) o, se la dimensione è dinamica, `std::string` /
  `std::vector` con `ExtRamAllocator` per i buffer grandi. Mai `free` sparsi sui rami di errore.
- **Oggetti C++ locali**: `std::unique_ptr<T>` invece di `new`/`delete` nello stesso scope.
- **Handle ESP-IDF** (`adc_oneshot_unit_handle_t`, `esp_http_client_handle_t`, `nvs_handle_t`,
  socket, timer, code): chi li crea li distrugge nel proprio distruttore; se sono locali a una funzione,
  usa un guard con il `*_del`/`*_close` corrispondente.
- **Registrazioni** (eventi, comandi, metriche custom, pagine web, poll list): ciò che il costruttore
  registra, il distruttore deregistra (`MyEvents.DeregisterEvent(TAG)`, ecc.).
- **Classi che possiedono una risorsa**: copia vietata (`= delete` su copy ctor e `operator=`),
  move solo se serve; distruttore idempotente (controlla `NULL`/handle non valido).
- **Costruttori che possono fallire**: senza eccezioni, lascia l'oggetto in uno stato "vuoto" valido
  (handle `NULL`) e fai controllare lo stato a chi lo usa (`IsOpen()`, `operator bool`).

## Quando NON applicarlo

- Oggetti a vita lunga creati all'avvio e distrutti su comando (veicolo attivo, periferiche, task
  `TaskBase`, singleton `My…`): restano `new`/`delete` espliciti, è il modello del framework.
- Memoria la cui proprietà passa a un altro task o a una coda (`xQueueSend` di un puntatore): il
  rilascio spetta a chi riceve; documentalo con un commento e usa `release()` sul guard prima dell'invio.
- Handler di panic/boot precoce e ISR: niente allocazioni né oggetti con distruttore.
- Codice di terzi e submodule (`mongoose`, `wolfssl`, `wolfssh`, `libzip`, `zlib`, `duktape`,
  `argtable3`, `microrl`).
- Moduli veicolo upstream: solo se si sta già modificando quella funzione o c'è un bug dimostrabile.

## Trappole note in questo codice

- **Duktape esce dagli errori con `longjmp`** (niente eccezioni C++): in una funzione chiamata da uno
  script, o raggiunta da una, i distruttori **non girano** se una `duk_*` fallisce (`duk_error`,
  `duk_require_*`, `duk_push_string` in OOM). Chiudi i guard in uno scope interno *prima* della
  chiamata che può fallire; vale anche per `OvmsRecMutexLock` e per le `std::string` locali.
- **Chiusure con esito controllato**: dove il codice registra il risultato di `fclose`/`closedir`/
  `close` (config, copia dello store, auth file del webserver) usa `Close()` esplicito sul guard, che
  restituisce l'esito e lo disarma. Il distruttore è solo la rete di sicurezza.
- **Sblocco prima della notifica**: nelle metriche (`SetValue` & simili) il mutex va rilasciato prima
  di `SetModified()`; il guard sta in uno scope interno, mai a livello di funzione.
- **Mutex che non sono sezioni critiche**: `pushover` `m_mgconn_mutex` (rilasciato dal task mongoose),
  i semafori binari di `vweup_t26`, `OvmsSemaphore`: sono segnali tra task, restano manuali.
- **Lock tenuto apposta**: `OvmsConfig::Restore` tiene il mutex dello store fino al riavvio.
- **`new` e OOM**: senza eccezioni un `new` fallito non restituisce `NULL` in modo affidabile; i
  controlli `if (!p)` dopo `new` sono codice morto. Passare a un guard `malloc` li rende vivi: è un
  cambio di comportamento, va deciso caso per caso e va mantenuto l'allocatore (interna / SPIRAM).
- **Proprietà passata a un callee**: `script_ovms()` chiude il `FILE*` che riceve; chi lo apre deve
  fare `release()`.
- Il nome `OvmsBuffer` è già una classe (`components/ovms_buffer`, buffer circolare): il guard per la
  memoria `malloc` si chiama `OvmsMallocPtr`.

## Vincoli del progetto

- I guard stanno sullo stack: tienili piccoli (un puntatore + al più un flag). Nessuna allocazione
  heap nascosta nel guard stesso.
- Niente `std::shared_ptr` nei percorsi caldi (task CAN/poller, listener eventi): costo del contatore
  atomico e proprietà poco chiara.
- Una conversione RAII non deve cambiare il comportamento osservabile: stesso ordine di rilascio,
  stessi valori di ritorno, stessi log.
