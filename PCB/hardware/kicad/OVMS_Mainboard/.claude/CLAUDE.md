# CLAUDE.md — OVMS Mainboard (ESP32-S3, 3 bus CAN, modem su JP1)

Guida per Claude Code su questo progetto KiCad. Rispondi all'utente in **italiano**, con frasi semplici
e professionali. Nomi di net, riferimenti, footprint e file restano come sono nel progetto.

## Cos'è

Scheda madre del progetto Open Vehicle Monitoring System, ricostruita in KiCad dalla OVMS v3.3
(`Mainboard_SCH_v3.3_20211213.pdf`, origine Altium) e poi riprogettata:

- MCU **ESP32-S3-WROOM-1U-N16R8** (U5, 16 MB flash, 8 MB PSRAM ottale, antenna esterna U.FL verso RF3).
- **Tre bus CAN**: CAN1 con il TWAI interno + SN65HVD233 (U12), CAN2 e CAN3 con MCP2515 (U13, U14) sullo
  stesso SPI + SN65HVD233 (U10, U11). Prese **RJ12** schermate J2 (CAN1), J9 (CAN2), J11 (CAN3).
- **Alimentazione** dal Micro-Fit J10 (12 V del veicolo) con protezioni automotive, buck **AOZ1280** (U1)
  per il `+3V3`, interruttore del ramo modem (Q5).
- **Modem**: la scheda figlia **OVMS_Modem** (SIM7600G, progetto `../OVMS_Modem`) si innesta sul
  connettore **JP1** 2×14 passo 2,00 mm. Ha **sostituito** il modulo Waveshare SIM7600G-H (U15) il
  12/12/2026 (schematico e PCB). Il modello 3D del modem è sull'impronta a parte **MDM3D**
  (`OVMS:OVMS_Modem_3D`, senza pad, tipo non specificato): nel visualizzatore 3D si mostra attivando i
  modelli "non specificati/virtuali" (pannello Aspetto) e si nasconde togliendo la spunta. Con la spunta
  tolta (impostazione predefinita di Mirko) e con `kicad-cli pcb render` il modem non compare.
- microSD J7 (SDMMC 1 bit), connettore di programmazione J8 (ESP-Prog 2×3), pulsanti S1 RESET e S2 BOOT,
  LED RGB D11, SMA RF1 (GPS), RF2 (GSM), RF3 (Wi-Fi) solo come passaparete per i pigtail.

Dati generali (letti il 12/12/2026; **la fonte di verità sono i file KiCad e `LEGGIMI.md`**: se
differiscono da qui valgono loro, e questo file va aggiornato):

- File in formato **KiCad 10** (`version 20260206`). Progetto gerarchico: radice `OVMS_Mainboard.kicad_sch`
  e fogli `power_usb`, `mcu`, `expansion_can`, `connectors`, `storage`, `modem_ws`.
- Scheda **2 strati**, contorno 87,05 × 117,22 mm (X 108–195,05; Y 21,8–139,02), fori M3 H1–H4 da 3,1 mm
  negli angoli a 4 mm dai bordi.
- **Tutti i componenti sul lato TOP.** Sotto escono solo i piedini dei THT.
- Cartella di lavoro: `PCB/hardware/kicad/OVMS_Mainboard` dentro il repository.
- Contenitore: `..\..\..\..\Case` (`OVMS_case.py`, `LEGGIMI.md`).
- Firmware: `..\..\..\..\Firmware` — **non si modifica da qui**. I documenti per il firmware sono
  `ESP32_CONNESSIONI.md`, `MAPPA_PIN_ESP32S3_FIRMWARE.md`, `HANDOFF_FIRMWARE.md`.

## Blocchi principali

| Blocco | Componenti | Note |
|---|---|---|
| Ingresso 12 V | J10 Micro-Fit, RI1 PTC 2920L260/33, L2 TDK ACM7060, D12 SMBJ33CA, C44, D1 STPS2H100A, Q7 AO4421 + Q8/D13/D14/R55–R57/C43 (stacco sopra circa 18,5 V), C1 330 µF 35 V, C45, D7 SMBJ18CA | Catena: J10 → RI1 → L2 → `EXT_12V` → D1 → `VIN_PROT` → Q7 → `EXT_PWR`. Partitore ADC R29 500k / R30 100k / C30 su IO1. Dettagli nella rule `alimentazione-ingresso-12v`. |
| Buck 3,3 V | U1 AOZ1280, L1, D3, FB1–FB3, C2–C4, C9, C16, C18, R1/R21 (partitore), R2 (EN) | `EXT_PWR` → FB2 → `VIN_BUCK` → U1 → `BUCK_OUT` → FB1 → `+3V3`. |
| Ramo modem | Q5 AO4407A, Q6 BSS138, R52–R54, C40–C42, D7, C31, FB4, C32 | `EXT_PWR` → Q5 → `MDM_PWR` → FB4 → JP1 pin 24. IO10 (`MDM_PWR_EN`) basso = modem senza alimentazione; alto o alta impedenza = alimentato. |
| MCU | U5 ESP32-S3-WROOM-1U-N16R8, C7/C20/C37, R26/C24 (EN), S1/R23/C22, S2/R24/C23, J8 PROG | Mappa completa in `MAPPA_PIN_ESP32S3_FIRMWARE.md`. IO35–37 riservati alla PSRAM. |
| CAN1 | U12 SN65HVD233 (IO4 TX, IO5 RX, IO40 Rs), R35 120 Ω + J4, D8 NUP2105L, J2 RJ12, R46/C34 schermo | |
| CAN2 | U13 MCP2515 (CS IO9, INT IO8, Y1 16 MHz) + U10, R36 + J5, D9, J9, R47/C35 | |
| CAN3 | U14 MCP2515 (CS IO6, INT IO7, Y2 16 MHz) + U11, R37 + J6, D10, J11, R49/C38 | SPI comune: MOSI IO11, CLK IO12, MISO IO13. |
| microSD | J7 Hirose DM3AT, R14–R20 pull-up, D5/D6 SP0504 | CLK IO14, CMD IO15, D0 IO2, rilevamento IO16. |
| LED di stato | D11 WS2812B-2020-V6, Q4 AO3401A, R50, R51, C39 | IO47 alimentazione (basso = acceso), IO48 dati. |
| Connessioni RF | RF1 GPS, RF2 GSM, RF3 Wi-Fi (SMA da pannello) | Nessuna linea RF sul PCB: il pin centrale non è collegato, i segnali passano con pigtail U.FL–SMA. |

## JP1 — connettore della scheda modem

Footprint `OVMS:OVMS_Modem_Socket_2x14_P2.00mm` (JP1 a X 119,16 Y 92,8, rotazione 90°): due file da 14 pin, passo 2,00 mm, file distanti
40,64 mm. Sulla mainboard: due zoccoli femmina 1×14 alti 4,3 mm (Kinghelm KH-2FH-1X14P-H4.3, LCSC
C2938436). **Pin dispari su una fila, pari sull'altra.** La piedinatura è **fissata dalla scheda modem**:
la fonte è il PCB e lo schematico di `../OVMS_Modem` (net dei pad di JP1), non questa tabella.

| Pin | Net sul modem | Funzione | Pin | Net sul modem | Funzione |
|---|---|---|---|---|---|
| 1 | `+3V3` | 3,3 V dalla mainboard (lato B dei TXS0104E) | 2 | `/GEP_3` | non usato |
| 3 | `/GEP_1` | non usato | 4 | `/GEP_4` | non usato |
| 5 | `/GEP_2` | non usato | 6 | `/GEP_5` | non usato |
| 7 | `/EXP_1` | non usato | 8 | `/GEP_6` | non usato |
| 9 | `/EXP_2` | non usato | 10 | `/GEP_7` | non usato |
| 11 | `/MDM_RXD` | RXD del modem (ESP TX, IO18) | 12 | `/EGPIO_8` | FLIGHTMODE, non collegato sulla mainboard |
| 13 | `/MDM_TXD` | TXD del modem (ESP RX, IO17) | 14 | `/EGPIO_7` | NETLIGHT |
| 15 | `/MDM_EN` | PWRKEY (alto = tasto premuto, transistor sul modem) | 16 | `/EGPIO_6` | STATUS → IO19 (`MDM_STATUS`, dal 12-12-2026) |
| 17 | `/EGPIO_1` | RESET (alto = modem in reset, transistor sul modem) | 18 | `/EGPIO_5` | CTS (uscita del modem) |
| 19 | `/EGPIO_2` | DTR | 20 | `/EGPIO_4` | RTS (ingresso del modem) |
| 21 | `/EGPIO_3` | RI | 22 | `/USB_5V` | non collegato (USB solo sul modem) |
| 23 | `/SP_MOSI` | non usato | 24 | `/EXT_PWR` | **12 V** verso il buck AP63300 del modem |
| 25 | `/SP_MISO` | non usato | 26 | `/EXT_12V` | non collegato |
| 27 | `/SP_CLK` | non usato | 28 | `GND` | massa |

Funzioni come dichiarate nella nota del foglio `modem_ws.kicad_sch` (12/12/2026). Ogni modifica a JP1
passa dalla rule `interfaccia-modem-jp1` e dall'agente `verificatore-interfaccia-modem`.

## Regole fisse dell'utente (valgono sempre)

1. **KiCad chiuso prima di modificare i file.** Chiedi a Mirko di chiudere KiCad prima di scrivere su
   `.kicad_pcb`, `.kicad_sch`, `.kicad_pro`, librerie. Se non può, avvisalo di **non salvare** da KiCad e
   di ricaricare il file dopo.
2. **Copia di sicurezza prima di ogni modifica** in `_tmp_claude/old/pre_<motivo>/` e nota datata in
   `LEGGIMI.md` e `PCB_LEGGIMI.md` dopo ogni modifica.
3. **Tutti i componenti sul TOP.** Nessuna impronta su `B.Cu`.
4. **Modelli 3D solo locali**: `${KIPRJMOD}/OVMS.3dshapes/<nome>.step` (o `.wrl`). Mai
   `${KICADn_3DMODEL_DIR}` né percorsi assoluti.
5. **Scheda pulita**: nessun disegno di riferimento sui livelli User.*, nessun file di prova nella
   cartella principale (vanno in `_tmp_claude/`).
6. **Revisioni con agenti esperti (modello Opus)** di `.claude/agents/`. Ogni modifica importante si
   chiude con una **revisione indipendente**: un agente che non ha fatto il lavoro e che riceve i file, non
   le conclusioni.
7. **Criteri di layout** di `LEGGIMI.md` ("Criteri di layout richiesti"): blocchi ordinati, canali uguali
   con disposizione identica, protezioni vicino ai connettori, niente zone vuote grandi né affollamento.
8. **Dimensioni, fori e connettori sul bordo fermi** salvo richiesta: il contenitore dipende da loro.
9. **Italiano** in tutte le comunicazioni e nei documenti del progetto.
10. **Un'altra sessione può lavorare sugli stessi file.** Rileggi sempre il file subito prima di
    scriverlo e controlla i file di blocco `~*.lck`.

## Strumenti

- `kicad-cli`: `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`.
- Freerouting 2.6.0: `C:\tools\freerouting-2.6.0.jar` (Java installato). Procedura nella skill
  `autorouting-freerouting`.
- Strumenti KiCad MCP (`mcp__kicad__*`) quando disponibili; i file restano comunque la fonte.

## Struttura della cartella

| Percorso | Contenuto |
|---|---|
| `OVMS_Mainboard.kicad_pro/.kicad_sch/.kicad_pcb`, `*.kicad_sch` | Progetto, schematico gerarchico, PCB. |
| `OVMS.kicad_sym`, `OVMS.pretty/`, `OVMS.3dshapes/` | Simboli, impronte e modelli 3D locali. |
| `LEGGIMI.md`, `PCB_LEGGIMI.md` | Stato e diario datato di schematico e PCB. |
| `HANDOFF_*.md` | Consegne tra sessioni. |
| `produzione_2026-12-12/` | File per JLCPCB (Gerber, BOM, CPL, lista acquisti, note). Strumenti in `../_tools/`. |
| `ESP32_CONNESSIONI.md`, `MAPPA_PIN_ESP32S3_FIRMWARE.md`, `HANDOFF_FIRMWARE.md` | Documenti per il firmware. |
| `OVMS_Mainboard.net`, `OVMS_Mainboard_schematico.pdf` | Esportazioni. |
| `_tmp_claude/` | Lavoro temporaneo e copie di sicurezza (`_tmp_claude/old/`), da ricreare quando serve. Il 12-12-2026 il contenuto vecchio, `.mcp-backups/`, `.history/`, `_jlc/` e la libreria `KiCadGen` sono stati spostati in un archivio locale fuori dal repository. |
| `.mcp-backups/`, `.history/` | Copie automatiche degli strumenti: non toccarle. |

## Agenti, skill e rules disponibili

- Agenti (`.claude/agents/`, tutti modello **Opus**): `revisore-layout-pcb`, `revisore-alimentazione`,
  `revisore-esp32s3`, `revisore-can-bus`, `verificatore-interfaccia-modem`,
  `verificatore-schematico-netlist`, `revisore-produzione`, `revisore-indipendente`.
- Skill (`.claude/skills/`): `modifica-sicura-kicad`, `controllo-drc-erc`, `aggiungi-componente-3d`,
  `autorouting-freerouting`, `verifica-interfaccia-modem`, `verifica-mappa-gpio`,
  `verifica-contenitore`, `revisione-indipendente`, `esporta-produzione`, `aggiorna-leggimi`.
- Rules (`.claude/rules/`): `sicurezza-file-kicad`, `modelli-3d`, `scheda-pulita`, `layout-2-strati`,
  `alimentazione-ingresso-12v`, `esp32s3`, `bus-can`, `interfaccia-modem-jp1`, `revisioni`,
  `documentazione`, `produzione-jlcpcb`.

## Cose da non fare

- Non modificare i file KiCad con KiCad aperto senza avere avvisato l'utente.
- Non modificare il firmware né il progetto `../OVMS_Modem` da qui: segnala le conseguenze e basta.
- Non cambiare contorno, fori, posizione dei connettori sul bordo o piedinatura di JP1 senza richiesta.
- Non mettere componenti sul lato inferiore.
- Non usare IO35, IO36, IO37 (PSRAM) né IO26–32; non collegare gli strapping IO0, IO3, IO45, IO46 a
  qualcosa che li forzi all'avvio.
- Non allentare le regole DRC né aggiungere esclusioni per far sparire le segnalazioni.
- Non dichiarare "DRC pulito" o "ERC pulito" senza averli rilanciati dopo l'ultima modifica.
- Non cancellare `_tmp_claude/old/`, `.mcp-backups/`, `.history/`.
