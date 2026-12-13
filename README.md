# Open Vehicle Monitoring System (OVMS v3) — ESP32-S3 / ESP-IDF 6 fork

> **This is an independent fork that diverges from the original OVMS v3.** It is based on the
> [Open Vehicle Monitoring System v3](https://github.com/openvehicles/Open-Vehicle-Monitoring-System-3)
> but it is **not compatible** with the official OVMS hardware and firmware, and it is **not
> affiliated with or endorsed by Open Vehicles**. Firmware images and OTA updates from the official
> project do not run on this hardware, and this firmware does not run on the official module.

OVMS is an open source module that plugs into a vehicle's OBD-II port / CAN buses, reads data such as
state of charge, temperatures, charging status and GPS position, and makes it available through a
built-in web UI, the OVMS mobile apps, MQTT and Home Assistant.

This fork keeps all of that and moves the whole project to new hardware and a current toolchain:

- **ESP32-S3** (ESP32-S3-WROOM-1U-N16R8: 16 MB flash, 8 MB PSRAM) instead of the classic ESP32.
- **New mainboard** designed in KiCad, without the GPIO expander and the parts that the ESP32-S3 makes unnecessary.
- **New cellular modem board** built around a SIMCom **SIM7600G-H** (LTE Cat-4 with GNSS).
- Firmware on **ESP-IDF 6.1**, with a full **RAII** rework of resource handling and many bug fixes.
- A 3D-printable **case**, generated with CadQuery from the board data.

> **Status:** the firmware builds cleanly with ESP-IDF 6.1.1 (0 errors, no compiler warnings), but it
> has been **verified by compilation only**. The new boards passed ERC/DRC and the production files for
> JLCPCB are ready, but no board has been manufactured and tested yet. Use at your own risk.

## The hardware

| Mainboard with modem | Modem board (SIM7600G-H) |
|---|---|
| ![Mainboard with the modem board mounted](images/mainboard_iso.png) | ![Modem board](images/modem_iso.png) |

| Case, closed | Case, exploded view |
|---|---|
| ![Closed case, connector side](Case/anteprime/anteprima_1_chiuso_connettori.png) | ![Exploded view of the case](Case/anteprime/anteprima_3_esploso.png) |

More views: [mainboard top](images/mainboard_top.png), [modem top](images/modem_top.png) and the
[case previews](Case/anteprime/).

## Architecture

```mermaid
flowchart LR
    classDef vehicle fill:#fde68a,stroke:#b45309,color:#1f2937
    classDef board fill:#bfdbfe,stroke:#1d4ed8,color:#1f2937
    classDef modem fill:#c7d2fe,stroke:#4338ca,color:#1f2937
    classDef cloud fill:#d1fae5,stroke:#047857,color:#1f2937
    classDef user fill:#fbcfe8,stroke:#be185d,color:#1f2937

    subgraph CAR["Vehicle"]
        OBD["OBD-II / CAN buses"]:::vehicle
        BAT["12 V supply"]:::vehicle
    end

    subgraph MB["Mainboard (ESP32-S3)"]
        PWR["12 V input<br/>PTC, TVS, over-voltage cut-off<br/>buck converter"]:::board
        MCU["ESP32-S3-WROOM-1U<br/>16 MB flash, 8 MB PSRAM"]:::board
        CAN1["CAN1<br/>native TWAI"]:::board
        CAN23["CAN2 + CAN3<br/>2x MCP2515 on SPI"]:::board
        SD["microSD"]:::board
        UI["RGB LED, 2 buttons<br/>PROG header (UART0)"]:::board
        WIFI["Wi-Fi<br/>external antenna (SMA)"]:::board
        SW["Modem supply switch"]:::board
    end

    subgraph MD["Modem board"]
        SIM["SIMCom SIM7600G-H<br/>LTE Cat-4 + GNSS"]:::modem
        NANO["nano SIM"]:::modem
        ANT["GSM and GPS antennas<br/>U.FL to panel SMA"]:::modem
    end

    subgraph FW["Firmware (ESP-IDF 6.1)"]
        CORE["OVMS core<br/>metrics, events, config, scripting"]:::board
        VEH["~45 vehicle modules<br/>and the poller"]:::board
        NET["Web UI, OVMS v2/v3 server,<br/>MQTT, SSH, OTA"]:::board
    end

    CLOUD["OVMS server / MQTT broker<br/>Home Assistant"]:::cloud
    APP["Phone app / browser"]:::user

    BAT --> PWR --> MCU
    PWR --> SW --> SIM
    OBD <--> CAN1 & CAN23
    CAN1 & CAN23 <--> MCU
    MCU <--> SD
    MCU <--> UI
    MCU <-- "UART with RTS/CTS,<br/>PWRKEY, RESET, STATUS" --> SIM
    NANO --- SIM
    SIM --- ANT
    MCU --- WIFI
    MCU -. runs .-> FW
    SIM -- "4G" --> CLOUD
    WIFI -- "Wi-Fi" --> CLOUD
    CLOUD <--> APP
```

## Repository layout

| Folder | Content |
|---|---|
| [`Firmware/`](Firmware/) | OVMS v3 firmware for the ESP32-S3 (CMake project `ovms3`): core, CAN drivers, poller, about 45 vehicle modules, web server, scripting, cellular modem, OTA. |
| [`PCB/hardware/kicad/`](PCB/hardware/kicad/) | KiCad 10 projects of the new boards: `OVMS_Mainboard` (ESP32-S3) and `OVMS_Modem` (SIM7600G-H), with schematics as PDF and JLCPCB production files (Gerber, BOM, placement). |
| [`Case/`](Case/) | 3D-printable case: CadQuery script, STEP and STL files, preview images. |
| [`PCB/hardware/board/`](PCB/hardware/board/) | The original OVMS v3.3 schematics and layout PDFs, used as the starting point. |
| [`Client/`](Client/) | Upstream material that is not firmware: user and developer documentation (Sphinx), script plugins, the `ovms_v3shell.pl` client, logos and flyers. |
| [`LICENSES/`](LICENSES/) | Full text of the hardware and documentation licenses. |

Notes next to the hardware projects (`LEGGIMI.md`, `PCB_LEGGIMI.md`) and the `CLAUDE.md` / `.claude`
files used to develop them are in Italian.

## What is improved compared with the original OVMS v3

### Hardware

| | Original OVMS v3.3 | This fork |
|---|---|---|
| Microcontroller | ESP32-WROVER (dual-core Xtensa LX6, 16 MB flash, 4 MB PSRAM) | **ESP32-S3-WROOM-1U-N16R8** (LX7, 16 MB flash, 8 MB octal PSRAM, vector instructions) |
| Wi-Fi antenna | On the module, inside the case | **External antenna** through U.FL and a panel SMA connector |
| Console / programming | CP2102 USB-UART bridge with auto-reset circuit | Keyed **PROG header** on UART0 (ESP-Prog pinout); CP2102 and auto-reset parts removed, the freed pins are used for the modem |
| GPIO expansion | MAX7317 I/O expander on SPI | **Removed**: the ESP32-S3 has enough GPIOs, so every signal goes to a real pin |
| Modem | Plug-in modem board of v3.3 | **New modem board** with SIM7600G-H (LTE Cat-4, GNSS), nano SIM, hardware flow control (RTS/CTS), RESET and STATUS lines |
| Modem power | Always supplied from the 12 V rail | **Supply switch** controlled by the firmware: the modem is really off during deep sleep |
| 12 V input | Protection of the v3.3 design | **Automotive protection chain**: resettable fuse, common-mode choke, TVS diodes, 100 V reverse diode and an over-voltage cut-off MOSFET |
| CAN buses | 3 (1 native + 2 MCP2515) | 3 (1 native + 2 MCP2515), with **length-matched H/L pairs** and TVS protection |
| Status indication | — | **RGB LED** (WS2812B) with switchable supply, next to the two buttons |
| Production | Assembled boards from the original vendors | Ready-to-order **JLCPCB** files: Gerber, BOM with LCSC part numbers, placement and rotation checks |
| Enclosure | Original plastic case | **Parametric 3D-printable case** derived from the PCB data, with a collision check of every component |

### Firmware

- **ESP32-S3 port.** Classic ESP32 support and the original hardware configurations (hw 3.0/3.1,
  LilyGO T-Call) were removed. Pins come from a GPIO map per board
  ([`Firmware/components/gpio_maps`](Firmware/components/gpio_maps/)); the map of this mainboard,
  `ovms_mainboard_s3.h`, stops the build if an option that the board does not have (MAX7317, SWCAN,
  EXT12V) is enabled. The MAX7317 driver stays in the tree as an option (`OVMS_COMP_MAX7317`).
- **ESP-IDF 6.1.** All code paths for ESP-IDF 3.3 and 4 and the `ESP_IDF_VERSION` guards were
  removed, and the code was ported to ESP-IDF 6.1 (Mbed TLS 4, picolibc, GCC 15). The ADC uses the
  current `adc_oneshot` driver instead of the deprecated legacy one.
- **CMake / `idf.py` only.** The legacy GNU Make build was removed.
- **Warning-free build** with GCC 15, without suppressing warnings.
- **RAII rework.** A small header, `ovms_raii.h`, adds scoped guards for C resources (mutexes,
  semaphores, files, heap blocks, TLS contexts, SPI bus locks). They are used in OTA, the VFS
  commands, events, metrics, the web socket client list, TLS, the SSH key generator and the cellular
  modem, so a resource is released on every exit path.
- **Bug fixes** found during a full review of the code, among them:
  - memory corruption, use-after-free, double close and leaks in OTA, configuration, TLS, plugins,
    CAN logging and the SSH console;
  - a web server crash loop caused by a structure layout mismatch with `MG_ENABLE_IPV6`;
  - a deadlock and a queue race in the file logging task;
  - Duktape leaks when a script error skipped C++ destructors;
  - on a vehicle change: poll lists, timers, callbacks, shell commands and web pages that stayed
    bound to the removed vehicle (BMW i3, Mini SE, Renault Zoe Ph2, Kia Niro / Soul, Nissan Leaf,
    Tesla Roadster, VW e-Up and others);
  - an `OvmsRecMutex` race that could leave a mutex locked forever.

  Every change is listed in [`Firmware/changes.txt`](Firmware/changes.txt).
- **Modem support for the new board:** RTS/CTS flow control, RESET (active high), STATUS input and
  the supply switch, with clean output levels at boot.
- **`vehicle_maxus_t90`** (vehicle type `MT90`): a vehicle module that is not in upstream.
- **Vendored libraries.** mongoose, wolfSSL, wolfSSH, libzip and zlib are committed as plain sources
  (with small local changes) instead of git submodules, so a normal `git clone` is enough.

## Building the firmware

Requirements: ESP-IDF **6.1.1** with its toolchain, target `esp32s3`, and `bison`/`flex` on the path
(on Windows the ones shipped with Git for Windows work).

```bash
cd Firmware
idf.py set-target esp32s3
cp support/sdkconfig.idf6.esp32s3 sdkconfig # reference configuration for this mainboard
idf.py menuconfig                           # optional: "OVMS" menu, vehicle selection
idf.py build
idf.py -p <PORT> -b 921600 flash monitor    # COM3 on Windows, /dev/ttyUSB0 on Linux
```

The module uses a 16 MB flash with two 7 MB OTA slots and a FAT partition for the user configuration
(see [`Firmware/partitions.csv`](Firmware/partitions.csv)). A full build takes 10–15 minutes.
The default OTA server is still the official one, which does not publish ESP32-S3 builds: set your own
server before using OTA.

## Hardware files

- Open `PCB/hardware/kicad/OVMS_Mainboard/OVMS_Mainboard.kicad_pro` and
  `PCB/hardware/kicad/OVMS_Modem/OVMS_Modem.kicad_pro` with **KiCad 10**. All symbols, footprints and
  3D models are inside each project folder, so no external library is needed.
- Production files for JLCPCB are in the `produzione_<date>/` folder of each board. Check the notes in
  `LEGGIMI_PRODUZIONE.md` (parts to solder by hand, rotations to confirm) before ordering.
- The case is generated by `Case/OVMS_case.py` (CadQuery 2.x); the STL files are ready to print.

## Documentation

The upstream user and developer guide is published at
[docs.openvehicles.com](https://docs.openvehicles.com/); its sources are in
[`Client/docs/`](Client/docs/). Most of the user guide applies to this fork; the build instructions and
the hardware chapters describe the original module and do not apply here.

## Safety

The firmware can transmit on the vehicle's CAN buses. Sending frames to a real vehicle can have
physical consequences: test on a bench first and keep a bus in listen-only mode unless you know what
a command does. The boards are not certified (CE, FCC or similar).

## License and credits

OVMS is developed by the [Open Vehicles](https://www.openvehicles.com/) community, and the boards of
this fork start from the OVMS v3.3 schematics. This fork keeps their copyright notices and is not
affiliated with or endorsed by Open Vehicles.

| Part | License |
|---|---|
| Firmware and software (OVMS code and the changes of this fork) | MIT, see [`LICENSE`](LICENSE) and [`Client/LICENSE`](Client/LICENSE) |
| KiCad boards in `PCB/hardware/kicad/` | [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt) |
| 3D case in `Case/` | [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt) |
| Documentation written for this fork (README, LEGGIMI files, design notes, images) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Original OVMS documentation in `Client/` and `PCB/hardware/board/` | as upstream (MIT) |
| Third-party libraries in `Firmware/components/` | their own licenses, see each folder |
| Third-party 3D models | their own licenses, see [`THIRD_PARTY_3D_MODELS.md`](PCB/hardware/kicad/THIRD_PARTY_3D_MODELS.md) |

**GPL components.** As in upstream OVMS, the firmware includes mongoose 6.11 (GPLv2), wolfSSL 4.7.0
(GPLv2 or later) and wolfSSH 1.4.10 (GPLv3). They are enabled by the Kconfig options
`OVMS_SC_GPL_MONGOOSE` and `OVMS_SC_GPL_WOLF`. A firmware binary built with them is a combined work
under the GPL, and GPLv2-only mongoose and GPLv3 wolfSSH are not compatible with each other. If you
distribute binaries, check these licenses first, or build without `OVMS_SC_GPL_WOLF`.
