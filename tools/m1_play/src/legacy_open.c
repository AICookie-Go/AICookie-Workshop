#include "play.h"
#include "board_pins.h"
#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "game_display.h"
#include "game_keys.h"
#include "launcher_lcd.h"

extern void note(unsigned hz);
extern bool sound_start(i2c_master_bus_handle_t bus);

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

static unsigned read_keys(void) {
    static const gpio_num_t pins[] = {
        BOARD_KEY_F4, BOARD_KEY_F3, BOARD_KEY_UP, BOARD_KEY_DOWN,
        BOARD_KEY_LEFT, BOARD_KEY_RIGHT, BOARD_KEY_F1, BOARD_KEY_F2
    };
    unsigned mask = 0;
    for (unsigned i=0; i<sizeof(pins)/sizeof(pins[0]); ++i)
        if (!gpio_get_level(pins[i])) mask |= 1u << i;
    return mask;
}

void app_main(void) {
    launcher_lcd_init();
    ESP_ERROR_CHECK(game_display_init());
    game_keys_init();
    game_display_clear(0);
    play_init();
    game_display_flush();
    launcher_lcd_display_on();
    i2c_master_bus_handle_t bus;
    i2c_master_bus_config_t cfg = {.i2c_port=0,.sda_io_num=BOARD_I2C_SDA,
        .scl_io_num=BOARD_I2C_SCL,.clk_source=I2C_CLK_SRC_DEFAULT,
        .glitch_ignore_cnt=7,.flags.enable_internal_pullup=true};
    if (i2c_new_master_bus(&cfg,&bus)==ESP_OK) sound_start(bus);
    const int64_t start=esp_timer_get_time();
    unsigned held=0, prev=0, older=0;
    for (;;) {
        unsigned raw=read_keys();
        unsigned stable=~((raw^prev)|(raw^older));
        unsigned pressed=stable & raw & ~held;
        held=(held & ~stable) | (raw & stable);
        older=prev;
        prev=raw;
        play_tick((uint32_t)((esp_timer_get_time()-start)/1000),held,pressed);
        vTaskDelay(1);
    }
}
