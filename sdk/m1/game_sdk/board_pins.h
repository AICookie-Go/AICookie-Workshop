#pragma once

#include "driver/gpio.h"

#define BOARD_KEY_VOLUME_UP    GPIO_NUM_0
#define BOARD_KEY_VOLUME_DOWN  GPIO_NUM_1
// WLX-TMDCJ-M1 V1.1 only. No independent digital F1 or F2.
#define BOARD_CHGB_DET         GPIO_NUM_2
#define BOARD_KEY_F1F2         GPIO_NUM_3  // ADC1_CH2, external divider
#define BOARD_KEY_F3           GPIO_NUM_4
#define BOARD_KEY_F4           GPIO_NUM_5
#define BOARD_KEY_UP           GPIO_NUM_6
#define BOARD_KEY_DOWN         GPIO_NUM_7
#define BOARD_KEY_LEFT         GPIO_NUM_8
#define BOARD_KEY_RIGHT        GPIO_NUM_9
#define BOARD_BAT_SENSE        GPIO_NUM_10  // 电池电压采样（470K/470K 分压，ADC1_CH9；原 USB 5V 检测脚）

#define BOARD_LCD_CS           GPIO_NUM_11
#define BOARD_LCD_SCLK         GPIO_NUM_12
#define BOARD_LCD_DC           GPIO_NUM_13
#define BOARD_LCD_MOSI         GPIO_NUM_14
#define BOARD_LCD_MISO         GPIO_NUM_NC
#define BOARD_LCD_RESET        GPIO_NUM_NC
#define BOARD_I2S_DIN          GPIO_NUM_15
#define BOARD_I2S_MCLK         GPIO_NUM_16
#define BOARD_I2S_BCLK         GPIO_NUM_17
#define BOARD_I2S_WS           GPIO_NUM_18
#define BOARD_I2S_DOUT         GPIO_NUM_21

#define BOARD_I2C_SCL          GPIO_NUM_41
#define BOARD_I2C_SDA          GPIO_NUM_42
#define BOARD_KEY_POWER        GPIO_NUM_45  // 电源，玩法不使用
#define BOARD_PA_MUTE          GPIO_NUM_44
#define BOARD_LCD_BACKLIGHT    GPIO_NUM_43
