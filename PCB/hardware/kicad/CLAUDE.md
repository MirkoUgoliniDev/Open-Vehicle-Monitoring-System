# OVMS KiCad projects

## Tools

- Freerouting 2.6.0 is at `C:\tools\freerouting-2.6.0.jar`. Use it for autorouting
  (Java is installed). Export the board as Specctra DSN, run
  `java -jar C:\tools\freerouting-2.6.0.jar -de board.dsn -do board.ses`,
  then import the SES and check the result with DRC.

## Progetti e configurazione Claude

- `OVMS_Mainboard/`: scheda madre (ESP32-S3, 3 bus CAN, ingresso 12 V, scheda modem su JP1).
  Guida, agenti, skill e rules in `OVMS_Mainboard/.claude/` (`CLAUDE.md`, `agents/`, `skills/`, `rules/`).
  Per lavorare sulla mainboard avvia Claude Code **dentro** `OVMS_Mainboard`, così vengono caricati.
- `OVMS_Modem/`: scheda figlia modem SIM7600G. Guida in `OVMS_Modem/CLAUDE.md`, agenti, skill e rules in
  `OVMS_Modem/.claude/`.
- Le due schede condividono il connettore **JP1** (2×14, passo 2,00 mm, file a 40,64 mm): la piedinatura
  è decisa dal modem e va verificata su entrambe le schede a ogni modifica.
- Regole comuni: rispondere in italiano; KiCad chiuso e copia di sicurezza prima di modificare i file;
  modelli 3D solo dentro la cartella del progetto; tutti i componenti sul lato TOP; revisioni con agenti
  esperti e revisione indipendente finale; agenti della mainboard sul modello Opus.
