#pragma once
#include <stdbool.h>
#include <stdint.h>

// M1 V1.1. Application code must not bind POWER. F1 and F2 share ADC1_CH2.
typedef enum {
    GAME_KEY_VOL_UP = 0, GAME_KEY_VOL_DOWN, GAME_KEY_F1, GAME_KEY_F2,
    GAME_KEY_F3, GAME_KEY_F4, GAME_KEY_UP, GAME_KEY_DOWN, GAME_KEY_LEFT,
    GAME_KEY_RIGHT, GAME_KEY_POWER, GAME_KEY_F1F2, GAME_KEY_COUNT,
} game_key_t;

#define GAME_KEY_COMBO_GRACE_US 120000
#define GAME_KEY_EXIT_HOLD_MS   1500

// Initialize the battery before keys. Poll once to configure the ADC channel.
bool game_keys_init(void);
void game_keys_poll(void);
bool game_keys_adc_ready(void);
bool game_keys_down(game_key_t key);
bool game_keys_pressed(game_key_t key);
uint32_t game_keys_held_ms(game_key_t key);
