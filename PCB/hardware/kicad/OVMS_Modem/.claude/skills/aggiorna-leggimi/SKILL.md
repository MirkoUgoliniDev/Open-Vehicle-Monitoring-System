---
name: aggiorna-leggimi
description: Aggiorna LEGGIMI.md (e CLAUDE.md se cambiano i fatti di base) dopo una modifica alla scheda OVMS Modem. Usala alla fine di ogni modifica a schematico, PCB, footprint o modelli 3D.
---

# Aggiornare LEGGIMI.md

1. Rileggi `LEGGIMI.md` subito prima di scrivere (altri possono averlo aggiornato).
2. Aggiungi **in fondo** una riga datata, in italiano:
   ```
   - GG/MM/AAAA HH:MM: <cosa è cambiato>. DRC: <non collegati>, <corti>, <avvisi rimasti>. Copia: <cartella _backup_…>.
   ```
3. Se la modifica cambia lo stato generale (versione del routing, valori di componenti, footprint),
   aggiorna anche il paragrafo "Stato al …".
4. Per un nuovo modello 3D o footprint, aggiungi l'origine nella sezione "Origine dei modelli".
5. Se cambia qualcosa che è scritto in `CLAUDE.md` (tabella dei blocchi, JP1, classi di net, dimensioni
   della scheda, elenco di agenti/skill/rules), aggiorna `CLAUDE.md` nella stessa sessione.
6. Non cancellare le righe vecchie del diario e non riscrivere `PCB_LEGGIMI.md`.

Scrivi solo ciò che è stato fatto e verificato davvero. Se un controllo non è stato eseguito, scrivilo.
