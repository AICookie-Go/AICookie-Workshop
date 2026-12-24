// AICookie M1 V1.1, ES8311 output. Uses the shared I2C bus, IDF I2S and GPIO.
#include "m1_audio.h"
#include "board_pins.h"
#include "driver/i2s_std.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static i2s_chan_handle_t tx;

bool m1_audio_open(i2c_master_bus_handle_t bus)
{
    gpio_set_level(BOARD_PA_MUTE, 0);
    if (gpio_set_direction(BOARD_PA_MUTE, GPIO_MODE_OUTPUT) != ESP_OK) return false;
    i2c_device_config_t cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7, .device_address = 0x18, .scl_speed_hz = 100000
    };
    if (i2c_master_probe(bus, 0x18, 50) != ESP_OK) {
        if (i2c_master_probe(bus, 0x19, 50) != ESP_OK) return false;
        cfg.device_address = 0x19;
    }
    i2c_master_dev_handle_t codec;
    if (i2c_master_bus_add_device(bus, &cfg, &codec) != ESP_OK) return false;
    bool enabled = false;
    i2s_chan_config_t ch = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    ch.auto_clear_after_cb = true;
    ch.dma_frame_num = 48;
    ch.dma_desc_num = 4;
    if (i2s_new_channel(&ch, &tx, NULL) != ESP_OK) goto fail;
    const i2s_std_config_t std = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(24000),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = BOARD_I2S_MCLK, .bclk = BOARD_I2S_BCLK, .ws = BOARD_I2S_WS,
            .dout = BOARD_I2S_DOUT, .din = I2S_GPIO_UNUSED
        }
    };
    if (i2s_channel_init_std_mode(tx, &std) != ESP_OK || i2s_channel_enable(tx) != ESP_OK)
        goto fail;
    enabled = true;
    // M1 ES8311 output path with MCLK = 256 * sample rate.
    static const uint8_t seq[][2] = {
        {0x0D, 0xFA}, {0x44, 0x08}, {0x44, 0x08}, {0x01, 0x30}, {0x02, 0x00}, {0x03, 0x10}, {0x16, 0x24},
        {0x04, 0x10}, {0x05, 0x00}, {0x0B, 0x00}, {0x0C, 0x00}, {0x10, 0x1F}, {0x11, 0x7F}, {0x00, 0x80},
        {0x00, 0x80}, {0x01, 0x3F}, {0x06, 0x00}, {0x13, 0x10}, {0x1B, 0x0A}, {0x1C, 0x6A}, {0x44, 0x08},
        // 数据格式：I2S、16 位
        {0x09, 0x0C}, {0x0A, 0x0C},
        // 时钟：MCLK = 256 fs
        {0x02, 0x00}, {0x05, 0x00}, {0x03, 0x10}, {0x04, 0x10}, {0x07, 0x00}, {0x08, 0xFF}, {0x06, 0x03},
        // 启动
        {0x00, 0x80}, {0x01, 0x3F}, {0x09, 0x0C}, {0x0A, 0x0C}, {0x17, 0xB2}, {0x0E, 0x02}, {0x12, 0x00},
        {0x14, 0x1A}, {0x0D, 0x01}, {0x15, 0x40}, {0x37, 0x08}, {0x45, 0x00},
        // 取消静音
        {0x32, 0xB2}, {0x31, 0x00},
    };
    for (unsigned i = 0; i < sizeof seq / sizeof seq[0]; ++i) {
        if (i2c_master_transmit(codec, seq[i], 2, 50) != ESP_OK) goto fail;
    }
    i2c_master_bus_rm_device(codec);
    vTaskDelay(pdMS_TO_TICKS(20));
    gpio_set_level(BOARD_PA_MUTE, 1);
    return true;
fail:
    if (enabled) i2s_channel_disable(tx);
    if (tx) i2s_del_channel(tx);
    tx = NULL;
    i2c_master_bus_rm_device(codec);
    return false;
}

bool m1_audio_write(const void *stereo, size_t bytes)
{
    size_t written = 0;
    return tx && i2s_channel_write(tx, stereo, bytes, &written, 20) == ESP_OK && written == bytes;
}

void m1_audio_mute(void)
{
    gpio_set_level(BOARD_PA_MUTE, 0);
}
