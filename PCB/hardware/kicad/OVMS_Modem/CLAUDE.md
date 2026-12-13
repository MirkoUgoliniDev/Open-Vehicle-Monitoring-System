# CLAUDE.md — OVMS Modem (scheda figlia SIM7600G)

Guida per Claude Code su questo progetto KiCad. Rispondi all'utente in **italiano**, con frasi semplici.
Nomi di net, riferimenti, footprint e file restano come sono nel progetto.

## Cos'è

Scheda figlia **modem** del progetto Open Vehicle Monitoring System, ridisegnata in KiCad a partire dalla
OVMS Modem v3.3 (`Modem_SCH_v3.3_20211213.pdf`, origine Altium). Si innesta sulla mainboard OVMS tramite
il connettore di espansione **JP1** e porta il modulo cellulare/GNSS **SIMCom SIM7600G** (LCC, 87 pad
perimetrali).

- File KiCad formato **KiCad 10** (`version 20260206`): `OVMS_Modem.kicad_pro/.kicad_sch/.kicad_pcb`.
- Scheda **2 strati**, 1,6 mm. Contorno 72,1 × 45,52 mm (da x 86,4 a 158,5; y 50 a 95,52), con tacca
  0,91 × 8 mm sul lato della micro-USB.
- **Tutti i componenti sul lato TOP.** Unica eccezione: i pin di JP1 escono dal lato **inferiore**.
- Cartella di lavoro: `PCB/hardware/kicad/OVMS_Modem` dentro il repository.

I valori qui sotto sono stati letti dal PCB l'11/12/2026. **La fonte di verità sono i file KiCad e
`LEGGIMI.md`**: se differiscono da questo file, valgono loro, e questo file va aggiornato.

## Blocchi principali

| Blocco | Componenti | Note |
|---|---|---|
| Modem | U2 `OVMS:SIM7600G` | VBAT sui pad 38/39/62/63; antenne: pad 82 MAIN, 59 AUX, 79 GNSS; UART 68/71/72; USIM 17–20. I 48 pad GND interni (88–135) non sono nel footprint. |
| Alimentazione VBAT | U1 **AP63300WU-7** (buck 3 A, SOT-23-6), L1 4,7 µH SRN6045TA, FB1/FB2 30 Ω 3 A, C1 100 µF 35 V, C23 10 µF 50 V, C24/C25 22 µF, C2 470 µF, C26 100 µF polimero | 12 V da `/EXT_PWR` (JP1 pin 24) → FB2 → `/MVIN` → U1 → `/MBUCK_OUT` → FB1 → `/VBAT` **3,80 V**. Partitore: R3 49,9k / R2 13,3k (Vfb 0,8 V). Pin U1: 1 FB, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST. |
| Traslatori di livello | U3, U4 **TXS0104EPWR** (TSSOP-14) | Lato A = `/VDD_1V8P` (dal modem), lato B = `+3V3` (dalla mainboard, JP1 pin 1). OE su `/VDD_1V8P`. U3: RXD, TXD, DTR, CTS. U4: RTS, RI, STATUS, NETLIGHT. |
| Antenne | ANT1 **GNSS**, ANT2 **MAIN**, ANT3 **AUX** (U.FL Hirose U.FL-R-SMT-1) | MAIN: U2.82 → R6 → R7 → ANT2 (C8, C9 non montati). AUX: U2.59 → R8 → R9 → ANT3 (C10, C11 non montati). GNSS: U2.79 → R4 → C6 33 pF → ANT1. Alimentazione antenna attiva (dal 11/12/2026): VBAT → U5 TPS2553DBVR (limite ~75 mA, ILIM su IN) → `/ANT1_VSW` → R5 10 Ω 0,25 W → `/ANT1_BIAS` (C29 100 pF attaccato a L2, C30 100 nF, C31 10 µF) → L2 47 nH → linea RF. **Di serie spenta**: EN di U5 (`/ANT1_EN`) tirato a massa da R22 100k; per un'antenna attiva montare **R21 0 Ω** (DNP) che porta EN a VBAT. Nessun comando dal firmware. |
| SIM | J4 nano SIM a cerniera **GCT SIM8060-6-0-14-00** (`OVMS:NanoSIM_GCT_SIM8060`) | Contatti nell'ordine reale C1, C5, C2, C6, C3, C7. Serie R10–R12 22 Ω, ESD D6 SP0504. Le aree vietate del footprint vanno rispettate (niente vie sotto). |
| USB | J5 micro-USB Molex 47346-0001, ESD D4 SP0503 | Serve per **aggiornare il firmware del modem** e per la diagnostica. `/USB_5V` va anche a JP1 pin 22. Sporge dal bordo: i 4 avvisi DRC sul bordo USB sono voluti. |
| Protezioni e prove | D9 ESD5Z5.0T1G sul RESET (vicino al pad 4, con C27 100 nF), D8 ESD5Z5.0T1G su VBAT; TP1–TP6 piazzole 1 mm | Simbolo `OVMS:D_TVS_Uni`, pin 1 = catodo sulla rete protetta. TP1 `/USB_BOOT` (pad 85) e TP2 `/VDD_1V8P`: cortocircuitarli all'accensione per la modalità download. TP3 `/USB_D+`, TP4 `/USB_D-`, TP5 `/USB_5V`, TP6 GND. |
| Comandi | Q2 (PWRKEY, da `/MDM_EN` JP1 pin 15), Q3 (RESET, da `/EGPIO_1` JP1 pin 17), Q1 + D5 (LED di rete da NETLIGHT), S1 (pulsante PWRKEY), D7 (FLIGHTMODE da `/EGPIO_8`), D1/D2 (ESD su PWRKEY e FLIGHTMODE) | Transistor S8050 SOT-23: 1 = B, 2 = E, 3 = C. |

## JP1 — connettore di espansione verso la mainboard

Footprint `OVMS:Header_2x14_Split_P2.00mm_Rows40.64mm`: due file da 14 pin, passo 2,00 mm, distanti
40,64 mm, **foro passante**, pin saldati dal lato inferiore. Pin **pari** su una fila, **dispari** sull'altra.

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | `+3V3` (dalla mainboard) | 2 | `/GEP_3` |
| 3 | `/GEP_1` | 4 | `/GEP_4` |
| 5 | `/GEP_2` | 6 | `/GEP_5` |
| 7 | `/EXP_1` | 8 | `/GEP_6` |
| 9 | `/EXP_2` | 10 | `/GEP_7` |
| 11 | `/MDM_RXD` | 12 | `/EGPIO_8` |
| 13 | `/MDM_TXD` | 14 | `/EGPIO_7` |
| 15 | `/MDM_EN` | 16 | `/EGPIO_6` |
| 17 | `/EGPIO_1` | 18 | `/EGPIO_5` |
| 19 | `/EGPIO_2` | 20 | `/EGPIO_4` |
| 21 | `/EGPIO_3` | 22 | `/USB_5V` |
| 23 | `/SP_MOSI` | 24 | `/EXT_PWR` (12 V, ingresso del buck) |
| 25 | `/SP_MISO` | 26 | `/EXT_12V` |
| 27 | `/SP_CLK` | 28 | `GND` |

La piedinatura è fissata dalla mainboard: **non spostare né rinumerare i pin di JP1**.

## Documento di riferimento SIMCom

In `Docs/` ci sono `SIM7600_Series_Hardware_Design_V1.08.pdf` (progetto hardware) e
`SIM7500_SIM7600_Series_AT_Command_Manual_V3.00.pdf` (comandi AT). Il primo è la **fonte** per tutto ciò
che sta attorno al modem. La lista di controllo completa è nella rule `simcom-hardware-design`.
I punti essenziali:

- **VBAT** 3,4–4,2 V (tipico 3,8 V), mai sotto 3,4 V durante i picchi da 2 A; più di 300 µF vicino ai
  pad; rame largo più di 2 mm; TVS su VBAT.
- **PWRKEY e RESET**: attivi bassi, con pull-up interno a 1,8 V, nessun pull-up esterno. ESD su
  PWRKEY; 100 nF più ESD su RESET.
- **Segnali digitali a 1,8 V** (massimo 2,1 V): verso la mainboard solo tramite traslatore o transistor.
- **Pin di configurazione**: pad 85 (USB_BOOT), 83, 86 (COEX1, COEX3) e 50 (GPIO43) mai alti all'avvio.
  I pin non usati restano aperti.
- **USB**: coppia a 90 Ω, protezione ESD sotto 1 pF, VBUS solo come rilevamento.
- **SIM**: nessun pull-up esterno su DATA, 0,1–1 µF su USIM_VDD, TVS fino a 60 pF, piste corte e
  schermate, portascheda lontano dalle antenne.
- **Antenne**: 50 Ω, rete a pi greco (serie 0 Ω, derivazioni non montate), AUX sempre collegata.
- **GNSS**: il pad non dà tensione; antenna attiva alimentata dalla scheda con induttanza e blocco
  della continua.

Le differenze trovate l'11/12/2026 tra la scheda e il PDF sono elencate in fondo alla rule
`simcom-hardware-design` (sezione "Stato rilevato").

## Regole di progetto (PCB)

- Classi di net in `OVMS_Modem.kicad_pro`: `Default` pista 0,2 / isolamento 0,2 mm; `Power` pista 0,8 mm;
  `RF` pista 0,8 mm, isolamento 0,15 mm. Vie 0,6 / 0,3 mm. Distanza rame–bordo 0,5 mm.
- Librerie del progetto: `OVMS.kicad_sym`, `OVMS.pretty/` (tabelle `sym-lib-table` e `fp-lib-table` con
  `${KIPRJMOD}`).
- Stato documentato in `LEGGIMI.md` (routing v13 dell'11/12/2026: 0 non collegati, 0 corti, solo i 4
  errori voluti sul bordo USB; ERC con i soli 2 errori PWR_FLAG noti). Handoff: `HANDOFF_2026-12-11.md`.

## Regole fisse dell'utente (valgono sempre)

1. **Modelli 3D solo locali.** Ogni modello sta in `3dmodels/` dentro il progetto e i footprint lo
   richiamano con `${KIPRJMOD}/3dmodels/<nome>.step`. Mai `${KICADn_3DMODEL_DIR}` né percorsi assoluti.
   Prima si copia lo STEP in `3dmodels/`, poi si aggiunge il componente.
2. **Scheda pulita.** Nessun disegno di riferimento lasciato sulla scheda (livelli User.*, tracce della
   scheda originale, testi di appoggio, elementi di prova). Le copie con i riferimenti stanno solo nelle
   cartelle `_backup_*`.
3. **KiCad chiuso prima di modificare i file.** Prima di scrivere su `.kicad_pcb`, `.kicad_sch`,
   `.kicad_pro` o sulle librerie, chiedi all'utente di chiudere KiCad. Se non può, avvisalo chiaramente
   di **non salvare** da KiCad, altrimenti sovrascrive le modifiche, e di ricaricare il file dopo.
4. **Revisioni con agenti esperti Fable.** Per layout, RF e alimentazione usa gli agenti esperti di
   `.claude/agents/` (modello Fable). Ogni modifica importante passa anche da una **revisione
   indipendente**: un agente che non ha fatto la modifica e che riceve i file, non le conclusioni.
5. **Italiano** in tutte le comunicazioni con l'utente e nei documenti del progetto.
6. **Copia di sicurezza prima di ogni modifica** in `_backup_<data>_<motivo>/`, e nota datata in
   `LEGGIMI.md` dopo ogni modifica.

## Struttura della cartella

| Percorso | Contenuto |
|---|---|
| `OVMS_Modem.kicad_pro/.kicad_sch/.kicad_pcb` | Progetto, schematico (foglio unico), PCB. |
| `OVMS.kicad_sym`, `OVMS.pretty/` | Simboli e footprint locali. |
| `3dmodels/` | Tutti i modelli STEP usati dalla scheda. |
| `Docs/` | Documenti SIMCom: Hardware Design V1.08 e manuale dei comandi AT V3.00. Sola lettura. |
| `LEGGIMI.md` | Stato del progetto, regole e diario datato delle modifiche. |
| `PCB_LEGGIMI.md` | Storia della ricostruzione dai PDF originali (alcune parti sono superate: JP1 ora è THT). |
| `OVMS_Modem_schematico.pdf`, `OVMS_Modem_netlist.xml`, `OVMS_Modem.net` | Esportazioni dello schematico. |
| `OVMS_Modem_drc_violations.json`, `OVMS_Modem_3d.glb` | Ultimo DRC e ultimo modello 3D esportati. |
| `_backup_*/` | Copie di sicurezza, basi "prima del routing", elenchi piste `routing_tracks_v*.txt`. Non modificarle. |
| `.mcp-backups/`, `.history/` | Copie automatiche degli strumenti: non toccarle. |

## Agenti, skill e rules disponibili

- Agenti (`.claude/agents/`): `revisore-layout-pcb`, `revisore-rf-antenne`, `revisore-alimentazione`,
  `verificatore-schematico-netlist`, `revisore-conformita-simcom`, `revisore-indipendente`.
- Skill (`.claude/skills/`): `modifica-sicura-kicad`, `controllo-drc-erc`, `aggiungi-componente-3d`,
  `revisione-rf`, `verifica-conformita-simcom`, `revisione-indipendente`, `esporta-produzione`,
  `aggiorna-leggimi`.
- Rules (`.claude/rules/`): `sicurezza-file-kicad`, `modelli-3d`, `scheda-pulita`, `layout-2-strati`,
  `rf-antenne`, `alimentazione-vbat`, `simcom-hardware-design`, `revisioni`, `documentazione`.

## Cose da non fare

- Non modificare i file KiCad con KiCad aperto senza avere avvisato l'utente.
- Non cambiare la piedinatura di JP1, la posizione di JP1 o il contorno della scheda senza una richiesta
  esplicita: la scheda deve combaciare con la mainboard e con il contenitore.
- Non spostare componenti sul lato inferiore.
- Non lasciare sulla scheda disegni di riferimento, livelli rinominati "Originale: …" o footprint di prova.
- Non usare modelli 3D fuori da `3dmodels/`.
- Non dichiarare "DRC pulito" senza averlo rilanciato dopo l'ultima modifica.
- Non mettere pull-up su PWRKEY, RESET, USIM_DATA né sui pad 85, 83, 86, 50 del modem, e non portare
  3,3 V su nessun pad digitale del modem.
- Non cancellare le cartelle `_backup_*`.
