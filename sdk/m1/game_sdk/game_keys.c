// WLX-TMDCJ-M1 V1.1. GPIO inputs and the divider have separate scan rates.
#include "game_keys.h"
#include "board_pins.h"
#include "launcher_battery.h"
#include "esp_timer.h"
#include <string.h>

static const struct { game_key_t key; gpio_num_t pin; } digital[] = {
    {GAME_KEY_VOL_UP, BOARD_KEY_VOLUME_UP}, {GAME_KEY_VOL_DOWN, BOARD_KEY_VOLUME_DOWN},
    {GAME_KEY_F3, BOARD_KEY_F3}, {GAME_KEY_F4, BOARD_KEY_F4}, {GAME_KEY_UP, BOARD_KEY_UP},
    {GAME_KEY_DOWN, BOARD_KEY_DOWN}, {GAME_KEY_LEFT, BOARD_KEY_LEFT},
    {GAME_KEY_RIGHT, BOARD_KEY_RIGHT}
};
_Static_assert(BOARD_KEY_F1F2 == 3 && BOARD_CHGB_DET == 2 &&
               BOARD_KEY_POWER == 45 && BOARD_LCD_BACKLIGHT == 43, "M1 V1.1 only");

typedef struct { bool sample, down, reported; int64_t since; } button_t;
static button_t keys[GAME_KEY_COUNT];

#define ADC_INTERVAL_US 20000
#define NO_KEY GAME_KEY_COUNT
static adc_oneshot_unit_handle_t adc;
static bool configured;
static struct {
    bool locked;
    game_key_t sample, active, pending, pulse;
    int64_t last_us, since_us, confirmed_us;
} aux;

static void set_key(game_key_t k, bool down, int64_t now)
{
    button_t *b = &keys[k];
    if (down == b->down) return;
    b->down = down;
    b->reported = false;
    b->since = now;
}

// 2026-12-23 mV windows for *uncalibrated* raw*3100/4095. Treat the
// undefined 800 mV boundary as a fault. Never substitute battery voltage.
static game_key_t f1f2_classify(int mv)
{
    if (mv <= 800 || mv >= 2400) return NO_KEY;
    if (mv < 1220) return GAME_KEY_F1F2;
    return mv < 1585 ? GAME_KEY_F1 : GAME_KEY_F2;
}

static void disarm(void)
{
    keys[GAME_KEY_F1] = keys[GAME_KEY_F2] = keys[GAME_KEY_F1F2] = (button_t){0};
    aux.locked = true;
    aux.active = aux.pending = aux.pulse = NO_KEY;
    aux.sample = GAME_KEY_POWER; // Impossible divider sample; require two releases.
    aux.confirmed_us = 0;
}

bool game_keys_init(void)
{
    memset(keys, 0, sizeof keys);
    configured = false;
    adc = launcher_battery_adc_unit();
    disarm();
    aux.last_us = -ADC_INTERVAL_US;
    uint64_t mask = 0;
    for (size_t i=0; i<sizeof digital/sizeof digital[0]; ++i)
        mask |= 1ULL << digital[i].pin;
    const gpio_config_t cfg = {
        .pin_bit_mask=mask, .mode=GPIO_MODE_INPUT, .pull_up_en=GPIO_PULLUP_ENABLE,
        .pull_down_en=GPIO_PULLDOWN_DISABLE, .intr_type=GPIO_INTR_DISABLE
    };
    if (gpio_config(&cfg) != ESP_OK || !adc) return false;
    const int64_t now = esp_timer_get_time();
    for (size_t i=0; i<sizeof digital/sizeof digital[0]; ++i) {
        button_t *b = &keys[digital[i].key];
        b->sample = b->down = b->reported = gpio_get_level(digital[i].pin) == 0;
        b->since = now;
    }
    return true;
}

bool game_keys_adc_ready(void) { return configured; }

static void poll_divider(int64_t now)
{
    if (aux.pulse != NO_KEY) {
        set_key(aux.pulse, false, now);
        aux.pulse = NO_KEY;
    }
    if (!adc || now - aux.last_us < ADC_INTERVAL_US) return;
    if (now - aux.last_us > 5 * ADC_INTERVAL_US) disarm(); // no hold across a stall
    aux.last_us = now;
    if (!configured) {
        const adc_oneshot_chan_cfg_t cfg = {.atten=ADC_ATTEN_DB_12, .bitwidth=ADC_BITWIDTH_12};
        if (adc_oneshot_config_channel(adc, ADC_CHANNEL_2, &cfg) != ESP_OK) return;
        configured = true;
    }
    int raw;
    if (adc_oneshot_read(adc, ADC_CHANNEL_2, &raw) != ESP_OK || raw < 0 || raw > 4095) {
        disarm();
        return;
    }
    const int mv = raw * 3100 / 4095;
    if (mv <= 800) { disarm(); return; }
    game_key_t k = f1f2_classify(mv);
    if (k != aux.sample) { aux.sample = k; return; }
    if (aux.locked) {
        if (k == NO_KEY) aux.locked = false;
        return;
    }
    if (k != aux.active) {
        const game_key_t prior = aux.active;
        if (prior != NO_KEY) set_key(prior, false, now);
        aux.active = k;
        if (prior == GAME_KEY_F1F2 && k != NO_KEY) {
            // A partial release cannot become a new single or restart the chord.
            disarm();
            return;
        }
        if (k == NO_KEY && aux.pending != NO_KEY) {
            // One poll pulse for a debounced tap shorter than the grace time.
            aux.pulse = aux.pending;
            set_key(aux.pulse, true, now);
        }
        aux.pending = NO_KEY;
        aux.since_us = now;
        if (k == GAME_KEY_F1F2) set_key(k, true, now);
        else if (k != NO_KEY) aux.pending = k;
    }
    if (aux.pending != NO_KEY && now - aux.since_us >= GAME_KEY_COMBO_GRACE_US) {
        set_key(aux.pending, true, aux.since_us);
        aux.pending = NO_KEY;
    }
    if (k == GAME_KEY_F1F2) aux.confirmed_us = now;
}

void game_keys_poll(void)
{
    const int64_t now = esp_timer_get_time();
    for (size_t i=0; i<sizeof digital/sizeof digital[0]; ++i) {
        const game_key_t k = digital[i].key;
        bool raw = gpio_get_level(digital[i].pin) == 0;
        if (raw == keys[k].sample) set_key(k, raw, now);
        keys[k].sample = raw;
    }
    poll_divider(now);
}

bool game_keys_down(game_key_t k)
{
    return (unsigned)k < GAME_KEY_COUNT && keys[k].down;
}

bool game_keys_pressed(game_key_t k)
{
    if (!game_keys_down(k) || keys[k].reported) return false;
    keys[k].reported = true;
    return true;
}

uint32_t game_keys_held_ms(game_key_t k)
{
    if (!game_keys_down(k)) return 0;
    // Never retire a 1.5 s hold using a stale ADC sample between polls.
    int64_t end = k == GAME_KEY_F1F2 ? aux.confirmed_us : esp_timer_get_time();
    return (uint32_t)((end - keys[k].since)/1000);
}
