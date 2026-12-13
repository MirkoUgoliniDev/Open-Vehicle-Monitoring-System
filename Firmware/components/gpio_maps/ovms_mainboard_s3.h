//
// GPIO Map for the OVMS mainboard with an ESP32-S3-WROOM-1U-N16R8 module (U5)
// (KiCad project PCB/hardware/kicad/OVMS_Mainboard, production version of 2026-12-12)
// and the OVMS_Modem daughter board (SIMCOM SIM7600G) on connector JP1.
//
// On board:
//    can1      ESP32 TWAI + SN65HVD233 (U12), Rs pin driven by a GPIO
//    can2      MCP2515 (U13, 16 MHz) + SN65HVD233 (U10), Rs driven by RX0BF of the MCP2515
//    can3      MCP2515 (U14, 16 MHz) + SN65HVD233 (U11), Rs driven by RX0BF of the MCP2515
//    microSD   SDMMC 1-bit, 10k pull-ups on CLK/CMD/D0..D3, card detect (low = inserted)
//    12 V ADC  divider 500k / 100k (1/6) on GPIO 1
//    modem     SIM7600G board on JP1: UART with RTS/CTS through TXS0104E level shifters,
//              PWRKEY and RESET through NPN transistors, STATUS, DTR,
//              12 V supply switch (P-MOSFET Q5, driven through Q6) controlled by GPIO 10
//    RGB LED   WS2812B-2020 (D11), supply switched by a P-MOSFET (Q4)
//    buttons   S1 = RESET (EN), S2 = BOOT (GPIO 0)
//    console   UART0 (GPIO 43/44) on the PROG header J8 (ESP-Prog pinout). No USB on the board.
//
// Not on board: MAX7317 I/O expander, SWCAN module (can4), switched 12 V output (EXT12V).
//
// GPIOs not available:
//    0              BOOT button (strapping)
//    3, 45, 46      strapping pins, not connected
//    26..32         SPI flash
//    33..37         octal PSRAM (33 and 34 are not on the module pins)
//    43, 44         UART0 (console)
//    20             not connected (USB D+)
//

#ifndef __OVMS_MAINBOARD_S3_H__
#define __OVMS_MAINBOARD_S3_H__

// Components that have no hardware on this board
#ifdef CONFIG_OVMS_COMP_MAX7317
#error "ovms_mainboard_s3.h: this board has no MAX7317, disable CONFIG_OVMS_COMP_MAX7317"
#endif
#ifdef CONFIG_OVMS_COMP_EXTERNAL_SWCAN
#error "ovms_mainboard_s3.h: this board has no SWCAN module, disable CONFIG_OVMS_COMP_EXTERNAL_SWCAN"
#endif
#if defined(CONFIG_USJ_ENABLE_USB_SERIAL_JTAG) || defined(CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG_ENABLED)
#error "ovms_mainboard_s3.h: GPIO 19 (USB D-) is the modem STATUS input, disable the USB-Serial-JTAG and its console"
#endif
#ifdef CONFIG_OVMS_COMP_EXT12V
#error "ovms_mainboard_s3.h: this board has no switched 12 V output, disable CONFIG_OVMS_COMP_EXT12V"
#endif

// SPI bus of the two MCP2515 (can2, can3)
#define VSPI_PIN_MISO             13
#define VSPI_PIN_MOSI             11
#define VSPI_PIN_CLK              12

#define VSPI_PIN_MCP2515_1_CS      9     // can2 (U13), 10k pull-up
#define VSPI_PIN_MCP2515_1_INT     8     // can2, active low, no pull-up on the board (internal pull-up used)
#define VSPI_PIN_MCP2515_2_CS      6     // can3 (U14), 10k pull-up
#define VSPI_PIN_MCP2515_2_INT     7     // can3, active low, no pull-up on the board (internal pull-up used)

// microSD (SDMMC, 1-bit mode)
#define SDCARD_PIN_CLK            14
#define SDCARD_PIN_CMD            15
#define SDCARD_PIN_D0              2
#define SDCARD_PIN_CD             16     // low = card inserted

// can1 (ESP32 TWAI)
#define ESP32CAN_PIN_TX            4
#define ESP32CAN_PIN_RX            5
#define ESP32CAN_PIN_RS           40     // Rs of U12: 0 = normal (TX enabled), 1 = standby (listen). 10k pull-up

// Cellular modem (OVMS_Modem board on JP1), UART1
#define MODEM_GPIO_RX             17     // input:  JP1 pin 13, TXD of the modem
#define MODEM_GPIO_TX             18     // output: JP1 pin 11, RXD of the modem
#define MODEM_GPIO_RTS            21     // output: JP1 pin 20, RTS of the modem (low = modem may send)
#define MODEM_GPIO_CTS            39     // input:  JP1 pin 18, CTS of the modem (low = we may send)
#define MODEM_GPIO_PWR            38     // output: JP1 pin 15, high = PWRKEY pressed (NPN on the modem board).
                                         //         10k pull-down on the mainboard: released during reset
#define MODEM_GPIO_DTR            42     // output: JP1 pin 19, DTR of the modem. 10k pull-up
#define MODEM_GPIO_RESET          41     // output: JP1 pin 17, high = modem in reset (NPN on the modem board)
#define MODEM_GPIO_RESET_ACTIVE    1     //         level that resets the modem
#define MODEM_GPIO_STATUS         19     // input:  JP1 pin 16, STATUS of the modem (pull-down used: reads 0
#define MODEM_GPIO_STATUS_ON       1     //         while the level shifter is off, i.e. modem off)
#define MODEM_GPIO_SUPPLY         10     // output: modem 12 V supply switch (Q6 -> Q5). 100k pull-up:
#define MODEM_GPIO_SUPPLY_ON       1     //         supplied during reset; low = supply cut off
// RI and NETLIGHT of the modem only go to test points (TP9, TP8): MODEM_GPIO_RING is not defined.

// Without a MAX7317 the modem driver takes the plain GPIOs (see gpio_maps/Readme.md)
#define MODEM_EGPIO_PWR           MODEM_GPIO_PWR
#define MODEM_EGPIO_DTR           MODEM_GPIO_DTR

// RGB status LED (WS2812B-2020, GRB, 800 kHz)
#define RGBLED_PIN_DATA           48     // data, 470R in series. Keep low while the LED is not supplied
#define RGBLED_PIN_POWER          47     // P-MOSFET gate, 100k pull-up: LED off during reset
#define RGBLED_POWER_ON_LEVEL      0     // level of RGBLED_PIN_POWER that supplies the LED

// 12 V measurement: ADC1 channel 0 (GPIO 1), divider 500k / 100k (1/6), 12 dB attenuation.
// Default conversion factor (raw ADC counts per volt): estimate for the ESP32-S3 ADC
// (about 4095 counts at 3.1 V) and the 1/6 divider. Calibrate each board with
// "config set system.adc factor12v <value>".
#define ADC_FACTOR12V_DEFAULT     220.0

#endif // __OVMS_MAINBOARD_S3_H__
