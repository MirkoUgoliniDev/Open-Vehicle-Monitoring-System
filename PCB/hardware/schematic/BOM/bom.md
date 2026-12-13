\# Distinta Base (BOM) - Progetto Mainboard v33



\## Dettagli Progetto

\* \*\*Data:\*\* 13 Dicembre 2021

\* \*\*Descrizione:\*\* Progetto di sistema basato su ESP32 con espansione CAN, USB e SD.



\---



\## 🔌 Circuiti Integrati (IC) e Semiconduttori

| Riferimento | Componente / Valore | Descrizione |

| :--- | :--- | :--- |

| U1 | AOZ1280CI | Regolatore DC-DC Step-down |

| U2 | CP2102 | USB to UART Bridge |

| U4 | BTS452R | High-Side Power Switch |

| U5 | ESP32\_WROVER | Modulo Microcontrollore |

| U8 | 74AHC1G125 | Buffer / Line Driver |

| U9 | MAX7317AEE | I/O Expander SPI |

| U10, U11, U12 | SN65HVD233D | Transceiver CAN (3.3V) |

| U13, U14 | MCP2515 | Controller CAN SPI |

| D1, D2, D3 | STPS2L60 | Diodo Schottky |

| D4 | SP0503BAHTG | Protezione ESD USB |

| D5, D6 | SP0504BAHTG | Protezione ESD SD Card |

| Q1, Q2 | S8050 | Transistor NPN |



\## ⚡ Resistenze (SMD)

| Valore | Riferimenti | Qtà |

| :--- | :--- | :--- |

| 10K | R4, R5, R6, R8, R9, R10, R11, R12, R13, R14, R15, R16, R17, R18, R19, R20 | 17 |

| 12K | R26, R27, R28 | 3 |

| 15.8K | R1 | 1 |

| 49.9K | R21 | 1 |

| 100K | R30, R33, R34 | 3 |

| 120R | R35, R36, R37 | 3 |

| 470R | R22, R23, R24, R25 | 4 |

| 500K | R29 | 1 |



\## 🔋 Condensatori (SMD)

| Valore | Riferimenti | Qtà |

| :--- | :--- | :--- |

| 10pF | C22, C23 | 2 |

| 22pF | C25, C26, C27, C28 | 4 |

| 10nF | C16 | 1 |

| 100nF (104) | C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13, C14, C15, C17, C30 | 15 |

| 1uF | C24 | 1 |

| 10uF | C19, C20, C21 | 3 |

| 100uF | C29 | 1 |

| 220uF | C2 | 1 |

| 470uF | C1 | 1 |



\## 🧲 Componenti Passivi Vari e Connettori

| Componente | Riferimento | Specifiche |

| :--- | :--- | :--- |

| Induttore | L1 | 4.7uH |

| Common Mode Choke | L2 | Filtro CAN bus |

| Ferrite Bead | FB1, FB2, FB3 | 30R |

| Fusibile PTC | RI1 | 1A 16V |

| Cristallo | Y1, Y2 | 16MHz |

| Slot SD | J7 | MicroSD |

| Connettore | J1 | DA26 (High Density) |

| Connettore | J2 | DB9 |

| Connettore | J3 | USB |

| Header | JP1 | 2x14 pin |

| Pulsanti | S1, S2 | Tattili |

