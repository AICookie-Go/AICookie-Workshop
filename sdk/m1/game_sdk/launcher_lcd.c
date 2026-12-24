// JD9853 SPI 屏驱动（game_sdk 版，与 Launcher 修复版同步的裸 SPI 传输层）。
// 横屏 320x240 RGB565：软复位(0x01) + 厂商初始化序列 -> 白底 -> 背光/显示延后开启。
// GPIO43 = 纯背光脚（硬件 RESET 悬空，面板复位只靠软复位 0x01）：
// init 阶段保持低（背光灭、屏黑），玩法首帧 flush 后经
// launcher_lcd_display_on() 拉高背光并发 Display On，之后不再改动。
// 传输层照抄 WLX 自检固件（hw_test.c）在同板验证过的裸 SPI 写法：
// CS/DC 手动 GPIO 成帧 + spi_device_polling_transmit，不用 esp_lcd 组件
// （esp_lcd 分帧方式在该面板上出现过色条/噪点/白屏等不稳定表现）。
// 与 Launcher 版差异：不挂载 assets 分区、不画 boot logo（玩法用 game_display 绘制）。
#include "launcher_lcd.h"

#include <string.h>

#include "board_pins.h"
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "launcher_config.h"

static const char *const TAG = "launcher_lcd";

// 横屏方向：MV|MX=0x60；若方向/镜像不对，改 launcher_config.h 的 LAUNCHER_LCD_MADCTL
#ifndef LAUNCHER_LCD_MADCTL
#define LAUNCHER_LCD_MADCTL 0x60
#endif

#define LCD_WIDTH   320
#define LCD_HEIGHT  240

// SPI 时钟：40MHz 整屏约 31ms（撑得起 30fps）；若真机出现花屏/色条，
// 在 launcher_config.h 里定义 LAUNCHER_LCD_SPI_HZ 降回 10MHz（WLX 自检验证值）。
#ifndef LAUNCHER_LCD_SPI_HZ
#define LAUNCHER_LCD_SPI_HZ (40 * 1000 * 1000)
#endif

static spi_device_handle_t lcd_spi;
static bool transfer_failed;

// ---- 底层传输（厂商 hw_test.c 同款：手动 CS/DC 成帧）----

static esp_err_t lcd_spi_tx(const void *data, size_t bytes)
{
    spi_transaction_t t = {
        .length = bytes * 8,
        .tx_buffer = data,
    };
    const esp_err_t status = spi_device_polling_transmit(lcd_spi, &t);
    if (status != ESP_OK) transfer_failed = true;
    return status;
}

static void lcd_write_cmd(uint8_t cmd, const uint8_t *data, uint8_t len)
{
    uint8_t data_buf[32];
    gpio_set_level(BOARD_LCD_CS, 0);
    gpio_set_level(BOARD_LCD_DC, 0);
    esp_err_t ret = lcd_spi_tx(&cmd, 1);
    if (ret == ESP_OK && data && len) {
        memcpy(data_buf, data, len);  // 确保发送缓冲位于内部 RAM
        gpio_set_level(BOARD_LCD_DC, 1);
        ret = lcd_spi_tx(data_buf, len);
    }
    gpio_set_level(BOARD_LCD_CS, 1);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "命令 0x%02X 发送失败: %s", cmd, esp_err_to_name(ret));
    }
}

static void set_window(uint16_t x0, uint16_t y0, uint16_t x1, uint16_t y1)
{
    const uint8_t column[4] = {(uint8_t)(x0 >> 8), (uint8_t)x0, (uint8_t)(x1 >> 8), (uint8_t)x1};
    const uint8_t row[4] = {(uint8_t)(y0 >> 8), (uint8_t)y0, (uint8_t)(y1 >> 8), (uint8_t)y1};
    lcd_write_cmd(0x2A, column, 4);
    lcd_write_cmd(0x2B, row, 4);
}

// 横屏全屏填色（init 白屏用）
static void fill_screen(uint16_t color)
{
    static uint8_t block[8192];  // 内部 RAM，DMA 可达
    set_window(0, 0, LCD_WIDTH - 1, LCD_HEIGHT - 1);
    for (size_t index = 0; index < sizeof(block); index += 2) {
        block[index] = (uint8_t)(color >> 8);
        block[index + 1] = (uint8_t)color;
    }
    gpio_set_level(BOARD_LCD_CS, 0);
    gpio_set_level(BOARD_LCD_DC, 0);
    const uint8_t ramwr = 0x2C;
    if (lcd_spi_tx(&ramwr, 1) != ESP_OK) {
        gpio_set_level(BOARD_LCD_CS, 1);
        return;
    }
    gpio_set_level(BOARD_LCD_DC, 1);
    const size_t frame_size = (size_t)LCD_WIDTH * LCD_HEIGHT * 2;
    for (size_t sent = 0; sent < frame_size; sent += sizeof(block)) {
        size_t remaining = frame_size - sent;
        if (lcd_spi_tx(block, remaining < sizeof(block) ? remaining : sizeof(block)) != ESP_OK) {
            ESP_LOGE(TAG, "填屏发送失败");
            break;
        }
    }
    gpio_set_level(BOARD_LCD_CS, 1);
}

// 附件 C_TEST_JD9853 序列 + 横屏 MADCTL（原文件未含 0x36）
typedef struct {
    uint8_t cmd;
    uint8_t data[32];
    uint8_t length;
    uint16_t delay_ms;
} lcd_init_step_t;

static const lcd_init_step_t init_steps[] = {
    {0xDF, {0x98, 0x53}, 2, 0},
    {0xDE, {0x00}, 1, 0},
    {0xB2, {0x23}, 1, 0},
    {0xB7, {0x00, 0x2D, 0x00, 0x55}, 4, 0},
    {0xBB, {0x03, 0x2B, 0x55, 0x73, 0x7F, 0xF0}, 6, 0},
    {0xC0, {0x33, 0xA3}, 2, 0},
    {0xC1, {0x16}, 1, 0},  // REV=1 TN Panel
    {0xC3, {0x7D, 0x07, 0x14, 0x06, 0xCB, 0x72, 0x6C, 0x77}, 8, 0},
    {0xC4, {0x00, 0x00, 0xA0, 0x79, 0x0C, 0x0A, 0x16, 0x79, 0x0C, 0x0A, 0x16, 0x82}, 12, 0},  // LN=320
    {0xC8, {0x3F, 0x39, 0x2C, 0x1D, 0x1A, 0x1B, 0x17, 0x19, 0x1C, 0x1D, 0x1E, 0x1C,
            0x1D, 0x1E, 0x1E, 0x00, 0x3F, 0x39, 0x2C, 0x1D, 0x1A, 0x1B, 0x17, 0x19,
            0x1C, 0x1D, 0x1E, 0x1C, 0x1D, 0x1E, 0x1E, 0x00}, 32, 0},
    {0xD0, {0x04, 0x06, 0x68, 0x0F, 0x00}, 5, 0},
    {0xD7, {0x00, 0x20}, 2, 0},  // SPI3W_2DL_EN
    {0xE6, {0x14}, 1, 0},
    {0xDE, {0x01}, 1, 0},
    {0xB7, {0x03, 0x13, 0xEF, 0x38, 0x38}, 5, 0},
    {0xC1, {0x55, 0x15, 0xC8}, 3, 0},
    {0xC2, {0x06, 0x3A, 0xC7}, 3, 0},
    {0xC4, {0x72, 0x12}, 2, 0},
    {0xC5, {0x01}, 1, 0},
    {0xBE, {0x00}, 1, 0},
    {0xDE, {0x00}, 1, 0},
    {0x35, {0x00}, 1, 0},  // TE on
    {0x3A, {0x05}, 1, 0},  // RGB565
    {0x36, {LAUNCHER_LCD_MADCTL}, 1, 0},  // 横屏（初始值，运行期可经 set_flip 切换）
    {0x11, {0}, 0, 120},  // Sleep Out（Display On 在画面就绪后单独发）
};

bool launcher_lcd_init(void)
{
    transfer_failed = false;
    // GPIO43 = 纯背光脚（硬件 RESET 悬空）：配置为输出并保持低电平（背光灭、屏黑）；
    // 背光在玩法首帧就绪后经 launcher_lcd_display_on() 拉高，之后不再改动。
    const gpio_config_t backlight = {
        .pin_bit_mask = 1ULL << BOARD_LCD_BACKLIGHT,
        .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    if (gpio_config(&backlight) != ESP_OK || gpio_set_level(BOARD_LCD_BACKLIGHT, 0) != ESP_OK) return false;

    // CS/DC 手动控制（厂商同款）：保证命令/数据完整成帧
    const gpio_config_t frame = {
        .pin_bit_mask = (1ULL << BOARD_LCD_CS) | (1ULL << BOARD_LCD_DC),
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    if (gpio_config(&frame) != ESP_OK || gpio_set_level(BOARD_LCD_CS, 1) != ESP_OK ||
        gpio_set_level(BOARD_LCD_DC, 1) != ESP_OK) return false;

    const spi_bus_config_t bus = {
        .mosi_io_num = BOARD_LCD_MOSI,
        .sclk_io_num = BOARD_LCD_SCLK,
        .miso_io_num = -1,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .max_transfer_sz = 8192,
    };
    if (spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_CH_AUTO) != ESP_OK) {
        ESP_LOGE(TAG, "SPI 总线初始化失败");
        return false;
    }
    const spi_device_interface_config_t dev = {
        .clock_speed_hz = LAUNCHER_LCD_SPI_HZ,  // 花屏则在 config 降回 10MHz
        .mode = 0,
        .spics_io_num = -1,  // CS 手动控制
        .queue_size = 1,
    };
    if (spi_bus_add_device(SPI2_HOST, &dev, &lcd_spi) != ESP_OK) {
        ESP_LOGE(TAG, "SPI 设备创建失败");
        return false;
    }

    // 软复位：硬件 RESET 悬空，这是面板复位的唯一手段（约 150ms 等待退出复位）
    lcd_write_cmd(0x01, NULL, 0);
    vTaskDelay(pdMS_TO_TICKS(150));

    for (size_t step = 0; step < sizeof(init_steps) / sizeof(init_steps[0]); ++step) {
        const lcd_init_step_t *item = &init_steps[step];
        lcd_write_cmd(item->cmd, item->length ? item->data : NULL, item->length);
        if (item->delay_ms) {
            vTaskDelay(pdMS_TO_TICKS(item->delay_ms));
        }
    }

    fill_screen(0xFFFF);
    if (transfer_failed) return false;
    // 此处不开背光、不发 Display On——屏保持黑；由玩法在首帧 flush 后
    // 调 launcher_lcd_display_on() 开显示+背光；未调用前屏全程不亮。
    ESP_LOGI(TAG, "屏初始化成功：JD9853 320x240 横屏（显示待 launcher_lcd_display_on）");
    return true;
}

bool launcher_lcd_display_on(void)
{
    if (!lcd_spi || transfer_failed) return false;
    lcd_write_cmd(0x29, NULL, 0);  // Display On：画面已在 GRAM，不会闪噪点
    if (transfer_failed || gpio_set_level(BOARD_LCD_BACKLIGHT, 1) != ESP_OK) return false;
    vTaskDelay(pdMS_TO_TICKS(10));
    return true;
}

void launcher_lcd_backlight(bool on)
{
    gpio_set_level(BOARD_LCD_BACKLIGHT, on ? 1 : 0);
}

void launcher_lcd_set_flip(bool flip)
{
    const uint8_t madctl = flip ? 0xA0 : LAUNCHER_LCD_MADCTL;
    lcd_write_cmd(0x36, &madctl, 1);
}

void launcher_lcd_window(uint16_t x, uint16_t y, uint16_t w, uint16_t h)
{
    if (!w || !h || x >= LCD_WIDTH || y >= LCD_HEIGHT) {
        return;
    }
    set_window(x, y, x + w - 1, y + h - 1);
    gpio_set_level(BOARD_LCD_CS, 0);
    gpio_set_level(BOARD_LCD_DC, 0);
    const uint8_t ramwr = 0x2C;
    if (lcd_spi_tx(&ramwr, 1) != ESP_OK) {
        gpio_set_level(BOARD_LCD_CS, 1);
    }
    gpio_set_level(BOARD_LCD_DC, 1);
}

void launcher_lcd_write(const void *data, size_t bytes)
{
    if (lcd_spi_tx(data, bytes) != ESP_OK) {
        ESP_LOGE(TAG, "像素发送失败");
    }
}

void launcher_lcd_window_end(void)
{
    gpio_set_level(BOARD_LCD_CS, 1);
}
