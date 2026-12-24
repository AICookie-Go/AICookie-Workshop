// Host-side checks of the shipping game_keys.c through its public API.
// Time is virtual. No board, serial, partition or flash access.
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "driver/gpio.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_timer.h"
#include "board_pins.h"
#include "game_keys.h"
#include "launcher_battery.h"

_Static_assert(BOARD_KEY_POWER == 45 && BOARD_LCD_BACKLIGHT == 43, "V1.1 required");
_Static_assert(BOARD_CHGB_DET == 2 && BOARD_KEY_F1F2 == 3 && BOARD_BAT_SENSE == 10, "V1.1 wiring");
_Static_assert(GAME_KEY_COUNT == 12, "11 key IDs including reserved power, plus the combo");
#define BIT64(n) (UINT64_C(1) << (n))
static const uint64_t key_mask = UINT64_C(0x3f3); // 0,1,4..9. Power is reserved.
enum { OPEN = 4095, F1 = 1850, F2 = 2340, BOTH = 1367 };
static int raw = OPEN;
static uint64_t low, configured;
static int64_t now_us, last_adc_us = -20000;
static unsigned reads, configs, hits[GAME_KEY_COUNT];
static bool adc_error, missing, bad_config, bad_gpio;
static struct adc_oneshot_unit_ctx_t { int unused; } shared;
static const char *scenario;

#define CHECK(x) do { if (!(x)) { \
    fprintf(stderr,"FAIL %s t=%lldus raw=%d line=%d: %s\n",scenario, \
        (long long)now_us,raw,__LINE__,#x); exit(1); \
} } while (0)

int64_t esp_timer_get_time(void) { return now_us; }
int gpio_get_level(gpio_num_t pin) {
    CHECK(pin >= 0 && pin < 64 && (configured & BIT64(pin)));
    return (low & BIT64(pin)) == 0;
}
esp_err_t gpio_config(const gpio_config_t *cfg) {
    CHECK(cfg->mode == GPIO_MODE_INPUT && cfg->pull_up_en == GPIO_PULLUP_ENABLE);
    CHECK(cfg->pull_down_en == GPIO_PULLDOWN_DISABLE && cfg->intr_type == GPIO_INTR_DISABLE);
    CHECK(!(cfg->pin_bit_mask & ~key_mask));
    if (bad_gpio) return ESP_FAIL;
    configured |= cfg->pin_bit_mask;
    return ESP_OK;
}
adc_oneshot_unit_handle_t launcher_battery_adc_unit(void) {
    return missing ? NULL : &shared;
}
esp_err_t adc_oneshot_config_channel(adc_oneshot_unit_handle_t unit, adc_channel_t ch,
                                     const adc_oneshot_chan_cfg_t *cfg) {
    CHECK(unit == &shared && ch == ADC_CHANNEL_2);
    CHECK(cfg->atten == ADC_ATTEN_DB_12 && cfg->bitwidth == ADC_BITWIDTH_12);
    ++configs;
    return bad_config ? ESP_FAIL : ESP_OK;
}
esp_err_t adc_oneshot_read(adc_oneshot_unit_handle_t unit, adc_channel_t ch, int *value) {
    CHECK(unit == &shared && ch == ADC_CHANNEL_2 && configs && !bad_config);
    CHECK(now_us - last_adc_us >= 20000);
    last_adc_us = now_us;
    ++reads;
    if (adc_error) return ESP_ERR_TIMEOUT;
    *value = raw;
    return ESP_OK;
}

static void poll(void) {
    game_keys_poll();
    for (int k = 0; k < GAME_KEY_COUNT; k++) {
        if (game_keys_pressed((game_key_t)k)) ++hits[k];
        CHECK(!game_keys_pressed((game_key_t)k));
    }
    CHECK((int)game_keys_down(GAME_KEY_F1) + game_keys_down(GAME_KEY_F2) +
          game_keys_down(GAME_KEY_F1F2) <= 1);
}

static void scan(int value, unsigned ms) {
    CHECK(ms % 5 == 0);
    raw = value;
    for (unsigned i = 0; i < ms; i += 5) {
        now_us += 5000;
        poll();
    }
}

static void start(void) {
    CHECK(game_keys_init() && configured == key_mask && configs == 0 && reads == 0);
    poll();
    CHECK(game_keys_adc_ready() && configs == 1 && reads == 1);
    scan(OPEN, 80);
    CHECK(reads == 5);
}

static void only(int key) {
    for (int k = 0; k < GAME_KEY_COUNT; ++k) CHECK(hits[k] == (unsigned)(k == key));
}

static void reset_hits(void) { memset(hits, 0, sizeof hits); }

static void gpio_test(void) {
    static const struct { int pin; game_key_t key; } map[] = {
        {0,GAME_KEY_VOL_UP},{1,GAME_KEY_VOL_DOWN},{4,GAME_KEY_F3},{5,GAME_KEY_F4},
        {6,GAME_KEY_UP},{7,GAME_KEY_DOWN},{8,GAME_KEY_LEFT},{9,GAME_KEY_RIGHT},
    };
    start();
    for (unsigned i = 0; i < sizeof map / sizeof map[0]; ++i) {
        const game_key_t key = map[i].key;
        reset_hits();
        low = BIT64(map[i].pin); scan(OPEN,5);
        low = 0; scan(OPEN,10);
        CHECK(!game_keys_down(key)); only(-1);
        low = BIT64(map[i].pin); scan(OPEN,5); CHECK(!game_keys_down(key));
        scan(OPEN,5); CHECK(game_keys_down(key)); only(key);
        scan(OPEN,25); CHECK(game_keys_held_ms(key) == 25);
        low = 0; scan(OPEN,5); CHECK(game_keys_down(key));
        scan(OPEN,5); CHECK(!game_keys_down(key) && game_keys_held_ms(key) == 0);
        only(key);
    }
    CHECK(reads == 1 + now_us/20000 && configs == 1);
    puts("PASS GPIO 0,1,4..9 only, low active, two reads, no repeats; 5 ms digital / 20 ms ADC");
}

static void sweep_test(void) {
    // Independent integer thresholds from the V1.1 mV table. 1057 and
    // 1058 truncate to exactly 800 mV, which must not trigger the combo.
    start();
    for (int v = 0; v <= 4095; ++v) {
        int key = v < 1059 ? -1 : v < 1612 ? GAME_KEY_F1F2 :
                  v < 2094 ? GAME_KEY_F1 : v < 3171 ? GAME_KEY_F2 : -1;
        reset_hits(); scan(v, 200); only(key);
        for (int k = 0; k < GAME_KEY_COUNT; ++k)
            CHECK(game_keys_down((game_key_t)k) == (k == key));
        scan(OPEN,80); only(key);
    }
    puts("PASS shared ADC1 CH2 12-bit 12dB, all 4096 raw codes including exact mV boundaries");
}

static void short_test(void) {
    start();
    scan(BOTH,20); scan(OPEN,80); only(-1);
    for (int i = 0; i < 2; ++i) {
        reset_hits(); scan(i ? F2 : F1,60); only(-1);
        scan(OPEN,180); only(i ? GAME_KEY_F2 : GAME_KEY_F1);
        CHECK(!game_keys_down(GAME_KEY_F1) && !game_keys_down(GAME_KEY_F2));
    }
    puts("PASS one ADC glitch filtered; short F1 / F2 taps each delivered once");
}

static void grace_test(void) {
    start();
    for (int i = 0; i < 2; ++i) {
        const int value = i ? F2 : F1;
        const game_key_t key = i ? GAME_KEY_F2 : GAME_KEY_F1;
        reset_hits();
        scan(value,40); // two consecutive samples at +20 and +40 ms
        scan(value,115); only(-1); CHECK(!game_keys_down(key));
        scan(value,5); only(key); CHECK(game_keys_down(key));
        scan(value,200); only(key);
        scan(OPEN,80); CHECK(!game_keys_down(key));
        reset_hits();
        scan(value,100); scan(BOTH,60); only(GAME_KEY_F1F2);
        scan(i ? F1 : F2,240); CHECK(!game_keys_down(GAME_KEY_F1F2));
        scan(OPEN,80); only(GAME_KEY_F1F2);
    }
    puts("PASS 120 ms grace in both orders, single and combination events exclusive");
}

static void combo_test(void) {
    start();
    scan(BOTH,40); only(GAME_KEY_F1F2);
    CHECK(game_keys_down(GAME_KEY_F1F2));
    // Only fresh ADC samples count. At 1495ms the last one is 1480ms.
    scan(BOTH,1495); CHECK(game_keys_held_ms(GAME_KEY_F1F2) == 1480);
    scan(BOTH,5); CHECK(game_keys_held_ms(GAME_KEY_F1F2) == 1500);
    scan(F1,300); CHECK(!game_keys_down(GAME_KEY_F1F2));
    CHECK(!game_keys_down(GAME_KEY_F1));
    scan(OPEN,80); only(GAME_KEY_F1F2);
    reset_hits(); scan(F1,200); only(GAME_KEY_F1);
    puts("PASS F1F2 held 1495/1500 ms, partial release suppression and full-release rearm");
}

static void fault_test(void) {
    start();
    scan(BOTH,1480); CHECK(game_keys_down(GAME_KEY_F1F2));
    adc_error = true; scan(BOTH,20);
    CHECK(!game_keys_down(GAME_KEY_F1F2) && !game_keys_held_ms(GAME_KEY_F1F2));
    adc_error = false; reset_hits();
    scan(BOTH,1640); scan(OPEN,20); scan(BOTH,200); only(-1);
    scan(OPEN,80); scan(BOTH,80); only(GAME_KEY_F1F2);
    CHECK(game_keys_held_ms(GAME_KEY_F1F2) < 100);
    scan(BOTH,1400);
    scan(1058,20); // 800mV undefined boundary, never treated as a normal release
    CHECK(!game_keys_down(GAME_KEY_F1F2));
    reset_hits(); scan(0,200); scan(BOTH,200); only(-1);
    scan(OPEN,80); scan(BOTH,1480);
    CHECK(game_keys_down(GAME_KEY_F1F2));
    now_us += 120000; poll();
    CHECK(!game_keys_down(GAME_KEY_F1F2) && !game_keys_held_ms(GAME_KEY_F1F2));
    puts("PASS ADC timeout, short to ground and scan gap cancel hold; stable release required");
}

static void boot_test(void) {
    low = BIT64(5);
    raw = BOTH;
    CHECK(game_keys_init()); poll(); scan(BOTH,1700);
    only(-1); CHECK(game_keys_down(GAME_KEY_F4) && !game_keys_down(GAME_KEY_F1F2));
    low = 0;
    scan(OPEN,80); only(-1); scan(BOTH,80); only(GAME_KEY_F1F2);
    puts("PASS boot-held controls suppressed until release");
}

static void config_test(void) {
    bad_gpio = true; CHECK(!game_keys_init());
    bad_gpio = false; missing = true; CHECK(!game_keys_init());
    CHECK(!game_keys_adc_ready() && !reads);
    missing = false; bad_config = true; CHECK(game_keys_init());
    poll(); CHECK(!game_keys_adc_ready() && !reads && configs);
    puts("PASS GPIO init, missing battery ADC handle and channel setup failures detected");
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    scenario = argv[1];
    if (!strcmp(scenario,"gpio")) gpio_test();
    else if (!strcmp(scenario,"sweep")) sweep_test();
    else if (!strcmp(scenario,"short")) short_test();
    else if (!strcmp(scenario,"grace")) grace_test();
    else if (!strcmp(scenario,"combo")) combo_test();
    else if (!strcmp(scenario,"fault")) fault_test();
    else if (!strcmp(scenario,"boot")) boot_test();
    else if (!strcmp(scenario,"config")) config_test();
    else return 2;
    return 0;
}
