---
name: modifica-sicura-kicad
description: Procedura sicura per modificare i file KiCad della scheda OVMS Modem (PCB, schematico, progetto, librerie). Usala prima di ogni scrittura su un file KiCad, per evitare che KiCad aperto o un'altra sessione sovrascrivano il lavoro.
---

# Modifica sicura dei file KiCad

## 1. Avvisa l'utente
Chiedi di **chiudere KiCad** (editor PCB e schematico). Se non vuole chiuderlo, scrivi chiaramente:
"Non salvare da KiCad finché non ho finito. Poi ricarica il file con File → Ripristina."
Non procedere con modifiche grandi senza una risposta.

## 2. Controlla che nessun altro stia lavorando sul file
- Guarda data e dimensione del file e i file di blocco `~*.lck` nella cartella.
- Se un'altra sessione sta modificando lo stesso file, aspetta o coordina: l'ultimo che scrive vince.

## 3. Copia di sicurezza
Crea `_backup_<AAAA-MM-GG>_<motivo>/` e copiaci i file che toccherai (`.kicad_pcb`, `.kicad_sch`,
`.kicad_pro`, librerie). Se la cartella esiste già, aggiungi un suffisso al nome del file, non sovrascrivere.

## 4. Rileggi e modifica
- Rileggi il file **subito prima** di scrivere.
- Fai modifiche mirate con uno script (per esempio Python che lavora sulle s-expression) o con gli
  strumenti KiCad disponibili. Non riscrivere il file a mano da un estratto.
- Non cambiare UUID, ordine o formattazione di ciò che non tocchi.

## 5. Verifica
1. Il file si apre: `kicad-cli pcb drc …` oppure `kicad-cli sch erc …` (skill `controllo-drc-erc`).
2. Zone riempite di nuovo se hai toccato rame.
3. Regole fisse: modelli 3D locali, scheda pulita, componenti sul TOP, JP1 invariato.
4. Confronto con la copia di sicurezza: sono cambiati solo gli elementi previsti.

## 6. Chiudi
- Fai rivedere la modifica (rule `revisioni`).
- Aggiorna `LEGGIMI.md` (skill `aggiorna-leggimi`).
- Di' all'utente che può riaprire KiCad e che cosa guardare.
