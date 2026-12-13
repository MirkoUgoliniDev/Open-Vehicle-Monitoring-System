---
name: aggiorna-leggimi
description: Aggiorna LEGGIMI.md, PCB_LEGGIMI.md, l'handoff del giorno e, se serve, i documenti per il firmware e .claude/CLAUDE.md dopo una modifica alla OVMS Mainboard. Usala alla fine di ogni modifica a schematico, PCB, impronte o modelli 3D.
---

# Aggiornare la documentazione

1. Rileggi i file subito prima di scrivere (altre sessioni possono averli aggiornati).
2. Aggiungi **in fondo** a `LEGGIMI.md` una sezione nello stile esistente:
   ```
   ## GG-MM-AAAA: <titolo breve>

   - Motivo: …
   - Schematico (foglio …): componenti, valori, codici LCSC con data della verifica.
   - PCB: posizioni (X; Y), rotazioni, piste e vie aggiunte o tolte.
   - Controlli: ERC <errori/avvisi>; DRC con zone e parità <voci, quali>; revisione <esito>.
   - Punti aperti: …
   - Copia precedente in _tmp_claude/old/pre_<motivo>/.
   ```
3. Aggiungi la stessa sezione (parte PCB e modelli 3D) in fondo a `PCB_LEGGIMI.md`.
4. A fine sessione scrivi o aggiorna `HANDOFF_<AAAA-MM-GG>.md`: riepilogo, verifiche, punti aperti,
   contenitore, Git, copie di sicurezza, file toccati.
5. Se è cambiata una net di U5: skill `verifica-mappa-gpio` (documenti per il firmware).
6. Se cambia qualcosa scritto in `.claude/CLAUDE.md` (blocchi, JP1, dimensioni, classi di net, agenti,
   skill, rules), aggiornalo nella stessa sessione.
7. Se è cambiato lo schematico, rigenera `OVMS_Mainboard_schematico.pdf` e `OVMS_Mainboard.net`.
8. Non cancellare né riscrivere le sezioni vecchie.

Scrivi solo ciò che è stato fatto e verificato davvero. Se un controllo non è stato eseguito, scrivilo.
