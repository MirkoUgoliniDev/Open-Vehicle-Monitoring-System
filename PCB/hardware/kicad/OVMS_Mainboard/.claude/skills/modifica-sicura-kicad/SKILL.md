---
name: modifica-sicura-kicad
description: Procedura sicura per modificare i file KiCad della OVMS Mainboard (PCB, fogli dello schematico, progetto, librerie). Usala prima di ogni scrittura su un file KiCad, per evitare che KiCad aperto o un'altra sessione sovrascrivano il lavoro.
---

# Modifica sicura dei file KiCad

## 1. Avvisa l'utente
Chiedi di **chiudere KiCad** (editor PCB e schematico). Se non vuole chiuderlo, scrivi chiaramente:
"Non salvare da KiCad finché non ho finito. Poi ricarica il file con File → Ripristina."
Non procedere con modifiche grandi senza una risposta.

## 2. Controlla che nessun altro stia lavorando sul file
```bash
ls -la --time-style=+%Y-%m-%d_%H:%M *.kicad_pcb *.kicad_sch *.kicad_pro ~*.lck 2>/dev/null
```
- Un file `~*.lck` significa KiCad aperto su quel file.
- Annota data e dimensione dei file che toccherai. Se cambiano tra la lettura e la scrittura, un'altra
  sessione sta lavorando: fermati, rileggi, coordinati.

## 3. Copia di sicurezza
```bash
d=_tmp_claude/old/pre_<motivo>; [ -e "$d" ] && d="${d}_$(date +%H%M)"; mkdir -p "$d"
cp -p OVMS_Mainboard.kicad_pcb OVMS_Mainboard.kicad_pro *.kicad_sch OVMS.kicad_sym "$d"/
```
Aggiungi `OVMS.pretty/<impronta>` e `OVMS.3dshapes/<modello>` se li tocchi. Non sovrascrivere copie
esistenti.

## 4. Rileggi e modifica
- Rileggi il file **subito prima** di scrivere.
- Modifiche mirate con uno script (Python sulle s-expression) o con gli strumenti KiCad MCP. Non
  riscrivere il file a mano da un estratto, non riformattare, non cambiare UUID di ciò che non tocchi.
- Schematico gerarchico: lavora nel sottofoglio giusto e mantieni coerenti i percorsi delle istanze.
- Se cambiano insieme schematico e PCB, aggiorna il PCB dallo schematico senza spostare impronte.

## 5. Verifica
1. Il file si apre e i controlli girano: skill `controllo-drc-erc` (ERC, DRC con zone riempite e parità).
2. Regole fisse: componenti sul TOP, modelli 3D locali, scheda pulita, contorno/fori/connettori/JP1
   invariati salvo richiesta.
3. Confronto con la copia: sono cambiati solo gli elementi previsti (conta impronte, piste, vie, zone).
4. Se è cambiata una net di U5: skill `verifica-mappa-gpio`. Se è cambiato JP1 o il foglio modem: skill
   `verifica-interfaccia-modem`. Se cambiano bordo, connettori o altezze: skill `verifica-contenitore`.

## 6. Chiudi
- Fai rivedere la modifica (rule `revisioni`, skill `revisione-indipendente`).
- Aggiorna la documentazione (skill `aggiorna-leggimi`).
- Di' all'utente che può riaprire KiCad e che cosa guardare.
