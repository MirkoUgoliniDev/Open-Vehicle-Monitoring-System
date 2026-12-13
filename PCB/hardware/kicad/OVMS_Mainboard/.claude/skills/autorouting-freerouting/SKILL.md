---
name: autorouting-freerouting
description: Tracciamento automatico delle piste della OVMS Mainboard con Freerouting 2.6.0 (C:\tools\freerouting-2.6.0.jar), proteggendo le piste di potenza, del buck e del CAN fatte a mano. Usala quando l'utente chiede di tracciare o ritracciare dei collegamenti.
---

# Tracciamento con Freerouting

## Prima
- Skill `modifica-sicura-kicad` (KiCad chiuso, copia in `_tmp_claude/old/pre_freerouting_<motivo>/`).
- Piazzamento definitivo e approvato: l'autorouter non corregge un piazzamento sbagliato.
- Decidi con l'utente quali net tracciare. Le piste già fatte a mano **non si toccano**: catena
  d'ingresso 12 V, `EXT_PWR`, ramo modem (`MDM_PWR`), buck (`VIN_BUCK`, LX, BST, FB, `BUCK_OUT`), primo
  tratto `+3V3`, coppie CAN con terminazioni e TVS, ADC_IN.
- Verifica Java: `java -version` (serve Java 17 o superiore; sul PC c'è anche
  `C:\Program Files\Eclipse Adoptium\jdk-25.0.5.10002-hotspot\bin\java.exe`).

## Procedura
1. Esporta il DSN in `_tmp_claude/fr/` (strumento MCP `export_dsn` o KiCad: File → Esporta → Specctra DSN).
2. Prepara il DSN: classi di net con le larghezze (POWER_12V 1,0 mm, BUCK 0,8 mm, CAN_BUS 0,25 mm,
   Default 0,2 mm), piste esistenti protette (`fix`), piano F.Cu tolto per il routing, fasce di keepout
   di 0,6 mm sul bordo, costo B.Cu più alto (per esempio 4) per tenere il lato inferiore come piano di
   massa.
3. Lancia:
   ```bash
   java -jar C:/tools/freerouting-2.6.0.jar --gui.enabled=false \
     -de _tmp_claude/fr/board.dsn -do _tmp_claude/fr/board.ses -mp 100 -mt 3
   ```
   (aggiungi `-dr <file>.rules` se hai preparato un file di regole).
4. Importa la SES sulla scheda di partenza (strumento MCP `import_ses` o KiCad: File → Importa →
   Specctra Session).
5. Dopo l'importazione: riempi le zone, togli le vie inutili, aggiungi la cucitura GND (griglia circa
   4 mm, mai sotto i componenti), attacco pieno sui pad GND di potenza.

## Controlli
- Skill `controllo-drc-erc`: 0 non collegati, 0 isolamenti, parità pulita.
- Lunghezza delle piste su B.Cu (riferimento: 0,40 m dopo il tracciamento dell'8/12/2026) e tagli del
  piano di massa sotto segnali veloci.
- Piste sotto il connettore U.FL di U5 e sotto i pad di JP1: da evitare.
- Agente `revisore-layout-pcb`, poi skill `revisione-indipendente`.
- Annota in `PCB_LEGGIMI.md` comando, parametri, net escluse e risultato.
