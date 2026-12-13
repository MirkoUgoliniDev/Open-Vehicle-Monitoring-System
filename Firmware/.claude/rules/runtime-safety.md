---
paths:
  - "main/**/*.{c,cpp,h}"
  - "components/**/*.{c,cpp,h}"
---

# Sicurezza a runtime (ESP32 / FreeRTOS)

- **Ordine di init**: i singleton globali sono costruiti per `init_priority` (comandi 1010, eventi 1200,
  config 1400, metriche 1800, vehicle factory 2000, CAN ~4500, server 6000+, webserver 8200,
  veicoli 9000). Un costruttore statico può usare solo singleton con priorità inferiore.
- **Task**: callback CAN/poller, listener eventi e ticker non devono bloccare (no `vTaskDelay` lunghi,
  file I/O, rete). Lavoro pesante → task dedicato (`TaskBase`) o coda.
- **Concorrenza**: dati condivisi tra task protetti da `OvmsMutex` + `OvmsMutexLock` (RAII) o `std::atomic`.
- **Memoria**: heap interno limitato; strutture grandi in SPIRAM (`ExternalRamAllocated`,
  `ExtRamAllocator`, `ovms_malloc.h`). Niente array grandi su stack. Ogni `new` ha il suo `delete`.
- **Watchdog**: task watchdog a 120 s con panic; loop lunghi devono cedere la CPU.
- **Veicolo reale**: nessuna trasmissione CAN attiva nuova senza conferma esplicita dell'utente.
- **Persistenza**: la config sta in `/store` (FAT su flash): scritture frequenti la usurano; non salvare
  config in loop o nei ticker veloci.
