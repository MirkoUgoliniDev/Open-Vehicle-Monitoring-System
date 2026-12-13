//
// GPIO Map for an ESP32-S3-DevKitC-1 style board with an ESP32-S3-WROOM-1(U)-N16R8 module
// (16 MB flash, 8 MB octal PSRAM) and externally wired OVMS peripherals: 3.3 V CAN transceiver
// for can1, MAX7317 I/O expander, two MCP2515 CAN controllers (can2, can3), cellular modem.
// Pins for the external SWCAN module (can4) and the SD card slot are assigned as well; they are
// only used if the corresponding component is enabled in menuconfig.
//
// The pins of the peripherals other than can1 are a proposed assignment: compiled, not yet
// tested on hardware. Adapt them to the actual wiring.
//
// GPIOs not available on this module / board:
//    0, 3, 45, 46   strapping pins (0 = SW2 / boot button)
//    19, 20         USB D- / D+
//    26..32         SPI flash
//    35, 36, 37     octal PSRAM
//    43, 44         UART0 (console)
//
// Fixed by the firmware:
//    1              12 V measurement (ADC1 channel 0), if the ADC component is enabled
//
// Still free with this map: 38, 40, 42
// Note: GPIO 48 (SWCAN INT) drives the RGB LED on the DevKitC-1 v1.0 (GPIO 38 on v1.1).
//

#define VSPI_PIN_MISO             13
#define VSPI_PIN_MOSI             11
#define VSPI_PIN_CLK              12

#define VSPI_PIN_MAX7317_CS       10
#define VSPI_PIN_MCP2515_1_CS      9
#define VSPI_PIN_MCP2515_1_INT     8
#define VSPI_PIN_MCP2515_2_CS      6
#define VSPI_PIN_MCP2515_2_INT     7

#define SDCARD_PIN_CLK            14
#define SDCARD_PIN_CMD            15
#define SDCARD_PIN_D0              2
#define SDCARD_PIN_CD             16

#define ESP32CAN_PIN_TX            4
#define ESP32CAN_PIN_RX            5

#define MODEM_GPIO_RX             17
#define MODEM_GPIO_TX             18
// Optional modem signals; the names are those of the modem pins they connect to:
#define MODEM_GPIO_RTS            21     // output: UART flow control, low = modem may send
#define MODEM_GPIO_CTS            39     // input:  UART flow control, low = we may send
// The modem board in use (Waveshare SIM7600X 4G Module) has no STATUS pin on its headers, so
// the STATUS input is not defined. To use it with another board, define the pin and its level:
//   #define MODEM_GPIO_STATUS      40     // input: modem power state
//   #define MODEM_GPIO_STATUS_ON    1     // level when the modem is on
// Do not define it while the pin is not wired: the firmware would see the modem as switched off
// and keep powering it on.
#define MODEM_GPIO_RESET          41     // output: modem hardware reset (MODEM_GPIO_RESET_ACTIVE = level to reset)
#define MODEM_GPIO_RESET_ACTIVE    0

// MAX7317 ports (same assignment as the original OVMS v3 module):
#define MAX7317_MDM_EN             0     // Modem power switch (MODEM_EGPIO_PWR)
#define MAX7317_SW_CTL             1     // EXT_12V power switch
#define MAX7317_CAN1_EN            2     // = EGPIO_1, CAN1 (ESP32CAN) transceiver control
#define MAX7317_MDM_DTR            3     // = EGPIO_2, Modem sleep control (MODEM_EGPIO_DTR)

#define MAX7317_EGPIO_1            2     // = CAN1_EN
#define MAX7317_EGPIO_2            3     // = MDM_DTR
#define MAX7317_EGPIO_3            4
#define MAX7317_EGPIO_4            5
#define MAX7317_EGPIO_5            6
#define MAX7317_EGPIO_6            7
#define MAX7317_EGPIO_7            8
#define MAX7317_EGPIO_8            9

#define MODEM_EGPIO_PWR            0
#define MODEM_EGPIO_DTR            3

// External SWCAN module (can4):
#define MAX7317_SWCAN_MODE0        4     // EGPIO_3
#define MAX7317_SWCAN_MODE1        5     // EGPIO_4
#define VSPI_PIN_MCP2515_SWCAN_CS  47
#define VSPI_PIN_MCP2515_SWCAN_INT 48
#define MAX7317_SWCAN_STATUS_LED   7     // EGPIO_6
#define MAX7317_SWCAN_TX_LED       8     // EGPIO_7
#define MAX7317_SWCAN_RX_LED       9     // EGPIO_8
