# Case OVMS Mainboard (ESP32-S3 + scheda modem OVMS_Modem su JP1)

Case in due gusci (fondo + coperchio) più 2 pulsanti, parametrico in CadQuery.
Tutte le quote vengono da `PCB/hardware/kicad/OVMS_Mainboard/OVMS_Mainboard.kicad_pcb`
(rev. 12-12-2026: scheda 87,05 x 117,22 mm, CAN1-3, LED RGB D11 in fila con S1/S2, fori da 3,1 mm,
scheda modem `OVMS_Modem` su JP1) e dai modelli 3D dei componenti.

**Ingombro:** 94,6 x 124,7 x 31,6 mm (152,7 mm in Y con le alette di fissaggio).

## Contenuto

| Cartella / file | Cosa c'è |
|---|---|
| `OVMS_case.py` | Sorgente parametrico (CadQuery 2.x). `python OVMS_case.py out` rigenera STEP e STL |
| `STEP/OVMS_case_fondo.step`, `..._coperchio.step`, `..._pulsante.step` | Parti singole per CAD |
| `STEP/OVMS_case_assieme.step` | Fondo + coperchio + pulsanti montati |
| `STEP/OVMS_case_assieme_con_PCB.step.zip` | Assieme completo con PCB, modem, viti e tutti i componenti |
| `STL/OVMS_case_fondo.stl` | Da stampare così com'è (fondo sul piatto) |
| `STL/OVMS_case_coperchio.stl` | Già capovolto: cielo sul piatto |
| `STL/OVMS_case_pulsante_x2.stl` | Stampare 2 pezzi, flangia sul piatto |
| `anteprime/` | Render: chiuso lato connettori, lato microSD, esploso, fondo, coperchio interno, sezione sull'SMA, sezione su LED e pulsanti, sezione sul fissaggio |
| `strumenti/` | Script di estrazione dal PCB, controllo collisioni e render |

## Come è fatto

**Fissaggio: il coperchio blocca il PCB, niente distanziali.**
- Fondo: quattro torrette Ø 8,5 mm sotto i fori H1-H4, ciascuna con un inserto a caldo M3 in ottone
  (foro Ø 4,0 x 7 mm con invito) e due nervature verso le pareti. Il PCB appoggia sulle torrette.
- Coperchio: quattro colonne che scendono **fino a battuta sul PCB**, attorno a ogni foro. Il piede è Ø 7,
  cioè dentro la zona libera di raggio 3,5 mm del foro, ed è pieno per 10 mm sopra il PCB. Sopra il piede
  la colonna si allarga a Ø 10 e contiene la sede della testa.
- Vite **M3x16 DIN 912** (testa cilindrica, brugola 2,5) inserita dall'alto e **incassata 11,5 mm** nel
  coperchio. Attraversa il piede della colonna e il PCB e stringe nell'inserto del fondo con 4,4 mm di filetto.
  Serrando le 4 viti, il PCB resta stretto tra colonna e torretta e il case si chiude.
- Tra coperchio e fondo, sulla linea di divisione, restano 0,2 mm di luce: così tutta la forza di serraggio va sul PCB
  e non sulle pareti. La fessura è coperta dalla gonna di centraggio.
- Il piede pieno arriva a 10 mm sopra il PCB, in modo che la parte larga della colonna resti sopra l'SMA LTE
  (RF2, alto 9,65 mm) e il Micro-Fit J10. Il piede da Ø 7 resta a 0,5 mm da J10.
- Tre appoggi sotto la scheda, a 0,3 mm dal PCB e a più di 6 mm da pin THT e via, limitano la flessione da
  vibrazioni. Sono stati ricalcolati sul tracciato nuovo.

**Linea di divisione** a 6,5 mm sopra il PCB, cioè sull'asse dei tre SMA: gli SMA, i tre RJ12 e il
Micro-Fit hanno aperture divise tra fondo e coperchio, così il PCB si cala dall'alto senza inclinarlo.
Il coperchio ha una gonna di centraggio di 3 mm che entra in una battuta del fondo (gioco 0,15 mm).

**Aperture** (dal modello 3D di ogni connettore, +0,5 mm per lato):
- lato destro: Micro-Fit J10 (12V), RJ12 J11 (CAN3), J9 (CAN2) e J2 (CAN1), SMA RF3 (WIFI), RF1 (GPS), RF2 (LTE).
  Fori SMA Ø 6,9 con lamatura esterna Ø 10,5 x 1,3 mm per il dado dell'antenna: restano circa 5,6 mm di filetto libero;
- lato basso: finestra 18 x 6,4 mm in corrispondenza della microSD J7 e del rientro del PCB, per
  inserire ed espellere la scheda (push-push) col polpastrello o l'unghia;
- coperchio: LED, RESET e BOOT in fila, a passo 6,5 mm come sul PCB.

**LED, RESET e BOOT: un unico blocco guide.** D11 è sulla linea di S1/S2 a (32,75; 4,77) nelle coordinate del case.
A passo 6,5 mm, tre tubi separati (Ø 5,6 per il LED e Ø 6,4 per i pulsanti) si sarebbero toccati, con circa 0,5 mm
tra uno e l'altro: non stampabile. Al loro posto c'è un solo blocco pieno largo 6,4 mm, che scende dal cielo fino a 9 mm
sopra il PCB, con tre fori. Le pareti tra i fori sono di 2,85 mm tra LED e RESET e di 2,4 mm tra RESET e BOOT.
- Sotto il blocco, il LED ha un tubo opaco Ø 4,4 che scende fino a 0,45 mm dalla sua faccia, così la luce non si disperde
  dentro il case. Il tubo passa libero da Q4, C39 e dalla flangia del pulsante RESET, quindi non serve più il taglio a mezzaluna.
- **Foro Ø 3,2 mm** per una guida cilindrica standard da **3,0 mm** (tondino in PMMA o guida di luce
  commerciale). I fori verticali stampati in FDM chiudono di 0,1-0,15 mm, quindi il foro reale viene
  circa 3,05-3,1 mm e la guida entra a scorrimento senza gioco visibile. Se balla, basta una goccia di colla in cima;
  se è stretta, si ripassa il foro con una punta da 3,1. Il parametro è `LP_BORE`.
- **Lunghezza della guida: 20,4 mm**, dal filo del coperchio a 0,3 mm sopra il LED. Si infila dall'alto
  a coperchio montato e va fermata a filo del coperchio, senza spingerla contro il LED.
- I pulsanti sono leggermente incassati per non premerli per sbaglio. La flangia li trattiene quando si apre il coperchio.

**Uso in auto.**
- Aerazione a camino: feritoie basse sotto il PCB e alte nel coperchio sui lati sinistro e alto. Su quei due lati
  c'è un gioco di 2 mm tra PCB e parete per far salire l'aria. Lato connettori e lato microSD restano chiusi.
- Robustezza: pareti, fondo e cielo da 2,5 mm, spigoli raccordati R4, nervature sulle torrette, appoggi centrali.
- Quattro alette con asola 9 x 4,5 mm per viti M4 o fascette.
- Diciture incise: OVMS, nome dei connettori, LED/RESET/BOOT sul coperchio, nota viti sotto il fondo.

**Verifiche.** L'assieme con il PCB attuale e tutti i 3D, compresi zoccoli JP1 e scheda modem, è stato controllato con
un'intersezione booleana su ogni componente: **0 collisioni** con fondo e coperchio. Nel controllo ci sono anche la
guida di luce da 3 mm e i due pulsanti, a riposo e sollevati. Il PCB non compenetra né il fondo né le colonne del coperchio.
Componente più alto: il modem, a 15,6 mm sopra il PCB. Il cielo interno è a 19 mm, quindi restano 3,4 mm.
Nel modello il LED è un blocchetto 2 x 2 x 0,84 mm, perché il suo 3D sta nella libreria di KiCad.

## Minuteria

| Q.tà | Parte |
|---|---|
| 4 | Inserto a caldo M3, L 5,7 mm, Ø est. 4,6 mm (es. Ruthex RX-M3x5.7, CNC Kitchen M3 standard) |
| 4 | Vite M3x16 DIN 912 (ISO 4762) testa cilindrica esagono incassato, inox A2 |
| 1 | Guida di luce cilindrica Ø 3,0 mm, lunga 20,4 mm (tondino PMMA trasparente o satinato) |
| opz. | 4 piedini adesivi in gomma, viti M4 o fascette per il fissaggio in auto |

Serve una chiave a brugola da 2,5 mm con gambo lungo almeno 15 mm: la testa è incassata di 11,5 mm.

## Stampa

- **Materiale: ASA** (o ABS/PC). Un'auto al sole supera gli 80 °C: il PETG è al limite, il PLA si deforma.
- Ugello 0,4 mm, layer 0,2 mm, 4 perimetri, 5 strati sopra e sotto, riempimento gyroid 30 %.
  Le colonne del coperchio lavorano a compressione: con 4 perimetri il piede Ø 7 è praticamente pieno.
- Fondo: senza supporti. Coperchio: capovolto, senza supporti; l'STL è già orientato.
- Pulsanti: flangia sul piatto, 100 % di riempimento.
- Inserti: saldatore a 220-240 °C per ASA, spingere in verticale fino a filo, lasciare raffreddare.

## Montaggio

1. Inserire a caldo i 4 inserti nelle torrette del fondo.
2. Collegare i pigtail U.FL-SMA (GSM almeno 150 mm, GPS almeno 80 mm) e innestare la scheda modem su JP1,
   rispettando la freccia "MODEM PIN 1".
3. Calare il PCB nel fondo: gli SMA entrano nei mezzi fori e il PCB si appoggia sulle 4 torrette.
4. Mettere i 2 pulsanti nei fori del blocco guide del coperchio, flangia verso l'interno.
5. Chiudere il coperchio: le colonne vanno in battuta sul PCB. Avvitare le 4 viti M3x16 a croce, con coppia
   moderata (circa 0,5-0,6 Nm): oltre si rischia di schiacciare il PCB o strappare l'inserto.
6. Infilare dall'alto la guida di luce nel foro LED fino a filo del coperchio.

## Cose da sapere

- Togliendo il coperchio si sfila anche il fissaggio del PCB: il PCB resta appoggiato e centrato nel fondo,
  ma non è più avvitato. Per SIM, modem e connettore PROG J8 serve aprire il coperchio.
- Parametri principali in testa a `OVMS_case.py`: `WALL`, `FLOOR`, `TOP`, `GAP`, `GAP_AIR`, `STANDOFF`,
  `HEADROOM`, `SPLIT`, `INS_D`, `INS_DEPTH`, `COL_FOOT_D`, `COL_SEAT_H`, `COL_D`, `HEAD_BORE`, `LID_GAP`,
  `LED_XY`, `LP_BORE`, posizioni di connettori, pulsanti e appoggi.
- Per rigenerare: `pip install cadquery`, poi `python OVMS_case.py out`. Per controllare le collisioni servono
  i modelli 3D di `OVMS.3dshapes` copiati in `strumenti/models/`; poi si esegue `python strumenti/check.py` da `strumenti/`.
