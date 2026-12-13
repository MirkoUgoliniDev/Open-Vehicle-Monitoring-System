---
name: apply-raii
description: Applica la metodologia RAII a un file o componente del firmware OVMS, sostituendo la gestione manuale di memoria, file, directory, mutex e handle ESP-IDF con guard che rilasciano nel distruttore. Usala quando l'utente chiede di applicare RAII, di eliminare leak/use-after-free o di ripulire coppie malloc/free, fopen/fclose, Lock/Unlock.
---

# Applicare RAII a un file o componente

Regole di riferimento: `.claude/rules/raii.md`. Per lavori su più componenti delega all'agente
`raii-refactorer`, uno per componente, in parallelo.

## 1. Delimita il perimetro

Un file o un componente per volta. Ordine consigliato (dal più utile al più rischioso):
`main/` → `ovms_ota` → `ovms_script` → `ovms_webserver` → `ovms_server_v2/v3` → `can` →
`ovms_cellular` → altri servizi. Moduli veicolo solo su richiesta esplicita.

## 2. Censisci le risorse

```bash
F=components/<comp>/src
grep -nE '\b(malloc|calloc|realloc|strdup|strndup|heap_caps_malloc|ExternalRamMalloc|InternalRamMalloc)\s*\(' $F/*
grep -nE '\bfree\s*\(|\bdelete\b' $F/*
grep -nE '\b(fopen|fclose|opendir|closedir)\s*\(' $F/*
grep -nE '(\.|->)(Lock|Unlock)\s*\(|xSemaphore(Take|Give)' $F/*
```

Per ogni acquisizione leggi la funzione intera e decidi: convertire (più uscite), lasciare (una sola
uscita e codice chiaro), **non convertire** (proprietà trasferita a coda/task/membro a vita lunga),
oppure bug (leak su un ramo, doppio rilascio, uso dopo rilascio).

## 3. Scegli il guard

| Risorsa | Guard |
|---|---|
| Mutex OVMS | `OvmsMutexLock lock(&m_mutex);` / `OvmsRecMutexLock` |
| `FILE*` | `OvmsFile f(path, "r"); if (!f) return …;` poi `f.get()` |
| `DIR*` | `OvmsDir d(path);` |
| Buffer `malloc`/`strdup` | `OvmsMallocPtr<char> buf(len);` oppure `std::unique_ptr<char, decltype(&free)>` |
| Buffer di dimensione variabile | `std::string`, `std::vector<T, ExtRamAllocator<T>>` |
| Oggetto C++ locale | `std::unique_ptr<T>` |
| Handle ESP-IDF locale | guard dedicato con il `*_del`/`*_close` corrispondente |

`OvmsFile`, `OvmsDir`, `OvmsMallocPtr` stanno in `main/ovms_raii.h`. Se il file non esiste ancora,
crealo (header MIT OVMS, include guard `__OVMS_RAII_H__`, solo header, niente allocazioni nel guard,
classi non copiabili con `get()`, `release()`, `operator bool`).

## 4. Converti

Prima:
```cpp
FILE* f = fopen(path, "r");
if (!f) return false;
char* buf = (char*) malloc(size);
if (!buf) { fclose(f); return false; }
if (fread(buf, 1, size, f) != size) { free(buf); fclose(f); return false; }
Process(buf, size);
free(buf);
fclose(f);
return true;
```

Dopo:
```cpp
OvmsFile f(path, "r");
if (!f) return false;
OvmsMallocPtr<char> buf(size);
if (!buf) return false;
if (fread(buf.get(), 1, size, f.get()) != size) return false;
Process(buf.get(), size);
return true;
```

Mutex — prima `m_mutex.Lock(); … m_mutex.Unlock();` su ogni ramo; dopo:
```cpp
  {
  OvmsMutexLock lock(&m_mutex);
  // critical section
  } // released here, before any blocking call
```

Proprietà trasferita — il guard cede il puntatore solo se l'invio riesce:
```cpp
OvmsMallocPtr<char> msg(len);
…
char* raw = msg.get();
if (xQueueSend(m_queue, &raw, 0) == pdTRUE)
  msg.release(); // receiver frees it
```

## 5. Controlli prima di chiudere

- Nessun rilascio manuale residuo per le risorse convertite (cerca di nuovo `free(`/`fclose(`).
- Ordine dei distruttori = ordine inverso di dichiarazione: coerente con l'ordine di rilascio di prima.
- Nessun puntatore ottenuto con `get()` sopravvive al guard.
- Un lock non resta tenuto durante `vTaskDelay`, I/O o chiamate di rete se prima non lo era.
- Comportamento invariato: stessi valori di ritorno e stessi log.

## 6. Verifica e chiusura

1. Compila con la skill `build-firmware`: 0 errori, 0 avvisi. Non lanciare la build mentre l'utente
   compila da VS Code.
2. Se la conversione ha corretto un bug reale (leak, use-after-free, lock non rilasciato), aggiungi la
   voce in `changes.txt` (skill `update-changelog`). Le conversioni senza effetto visibile si
   raggruppano in una sola voce `Code: RAII resource management in <componenti>`.
3. Nel resoconto all'utente distingui: funzioni convertite, casi lasciati manuali e perché, bug
   trovati, e che la verifica è solo di compilazione finché non si prova su un modulo.
