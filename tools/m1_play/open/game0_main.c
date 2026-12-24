#include "play.h"
#include "board_pins.h"
#include "driver/i2c_master.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "game_display.h"
#include "game_keys.h"
#include "launcher_battery.h"
#include "launcher_boot.h"
#include "launcher_config.h"
#include "launcher_eeprom.h"
#include "launcher_lcd.h"

_Static_assert(BOARD_LCD_BACKLIGHT == 43 && BOARD_KEY_POWER == 45 &&
               BOARD_KEY_F1F2 == 3 && BOARD_KEY_F4 == 5, "M1 V1.1 only");
_Static_assert(WIDTH == GAME_LCD_WIDTH && HEIGHT == GAME_LCD_HEIGHT, "LCD geometry");

extern void note(unsigned hz);
extern bool sound_start(i2c_master_bus_handle_t bus);
extern void sound_stop(void);

void tone(unsigned hz) {
    if (hz >= 40 && hz <= 8000) note(hz);
}
void rect(int x, int y, int w, int h, uint16_t color) {
    if (w <= 0 || h <= 0 || x >= WIDTH || y >= HEIGHT) return;
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (w <= 0 || h <= 0) return;
    if (w > WIDTH-x) w = WIDTH-x;
    if (h > HEIGHT-y) h = HEIGHT-y;
    game_display_fill_rect(x,y,w,h,color);
}
void text(int x, int y, const char *s, uint16_t fg, uint16_t bg) {
    if (s && x >= 0 && y >= 0 && x < WIDTH && y < HEIGHT)
        game_display_text(x,y,s,fg,bg);
}
void present(int x, int y, int w, int h) {
    if (x >= 0 && y >= 0 && w > 0 && h > 0 && w <= WIDTH-x && h <= HEIGHT-y)
        game_display_flush_rect(x,y,w,h);
}

typedef struct {
    unsigned held, pressed;
    bool exit_requested;
} input_t;

static portMUX_TYPE input_lock = portMUX_INITIALIZER_UNLOCKED;
static input_t pending;

// Keep scanning while the main task submits a long frame. Only this task
// consumes key edges after initialization. No SPI or ADC work under the lock.
static void scan_keys(void *unused) {
    (void)unused;
    static const struct {
        game_key_t key;
        unsigned bit;
    } bindings[] = {
        {GAME_KEY_F4, KEY_A}, {GAME_KEY_F3, KEY_B},
        {GAME_KEY_UP, KEY_UP}, {GAME_KEY_DOWN, KEY_DOWN},
        {GAME_KEY_LEFT, KEY_LEFT}, {GAME_KEY_RIGHT, KEY_RIGHT},
        {GAME_KEY_F1, KEY_MENU}, {GAME_KEY_F2, KEY_HOME}
    };
    for (;;) {
        game_keys_poll();
        bool quit = game_keys_held_ms(GAME_KEY_F1F2) >= GAME_KEY_EXIT_HOLD_MS;
        unsigned held = 0, pressed = 0;
        for (size_t i = 0; i < sizeof(bindings) / sizeof(bindings[0]); ++i) {
            if (game_keys_down(bindings[i].key)) held |= bindings[i].bit;
            if (game_keys_pressed(bindings[i].key)) pressed |= bindings[i].bit;
        }
        portENTER_CRITICAL(&input_lock);
        pending.held = held;
        pending.pressed |= pressed;
        pending.exit_requested |= quit;
        portEXIT_CRITICAL(&input_lock);
        vTaskDelay(pdMS_TO_TICKS(5));
    }
}

static input_t read_keys(void) {
    portENTER_CRITICAL(&input_lock);
    input_t result = pending;
    pending.pressed = 0;
    portEXIT_CRITICAL(&input_lock);
    return result;
}

static void run_play(i2c_master_bus_handle_t bus) {
    uint8_t slot = 0, failures = 0;
    if (launcher_eeprom_boot_get(&slot, &failures) && slot) {
        if (failures >= LAUNCHER_BOOT_MAX_FAIL ||
            launcher_eeprom_boot_fail_inc() == UINT8_MAX) return;
    }
    if (!launcher_lcd_init()) return;
    // V1.1 battery and F1/F2 share ADC1. The battery driver owns the unit.
    launcher_battery_init();
    if (!game_keys_init()) return;
    game_keys_poll();
    if (!game_keys_adc_ready() || game_display_init() != 0) return;
    (void)sound_start(bus);  // Audio is optional.
    game_display_clear(0);
    play_init();
    game_display_flush();
    if (!launcher_lcd_display_on()) return;
    if (xTaskCreate(scan_keys, "m1_keys", 4096, NULL, 5, NULL) != pdPASS) return;
    launcher_boot_confirm_running();

    const int64_t start = esp_timer_get_time();
    for (;;) {
        input_t keys = read_keys();
        if (keys.exit_requested) return;
        play_tick((uint32_t)((esp_timer_get_time() - start) / 1000), keys.held, keys.pressed);
        vTaskDelay(1);
    }
}

void app_main(void) {
    const i2c_master_bus_config_t cfg = {
        .i2c_port = I2C_NUM_0, .sda_io_num = BOARD_I2C_SDA, .scl_io_num = BOARD_I2C_SCL,
        .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7
    };
    i2c_master_bus_handle_t bus;
    if (i2c_new_master_bus(&cfg, &bus) == ESP_OK && launcher_eeprom_init(bus)) {
        run_play(bus);
        sound_stop();
    }
    launcher_boot_exit_to_launcher();
}
