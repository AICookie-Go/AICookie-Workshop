// Capture the actual SPI command stream. One line per CS frame, no pixel dump.
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "launcher_lcd.h"

static int cs = 1, dc, command = -1, light = -1;
static size_t pixels;
static const char *fault;

esp_err_t gpio_config(const gpio_config_t *config)
{
    assert(config->mode == GPIO_MODE_OUTPUT);
    return ESP_OK;
}

esp_err_t gpio_set_level(gpio_num_t pin, int level)
{
    if (pin == 43) {
        light = level;
        printf("light %d\n", light);
    } else if (pin == 11) {
        if (!cs && level) {
            putchar('\n');
            command = -1;
        }
        cs = level;
    } else {
        assert(pin == 13);
        dc = level;
    }
    return ESP_OK;
}

esp_err_t spi_bus_initialize(int host, const spi_bus_config_t *bus, int dma)
{
    assert(host == SPI2_HOST && dma == SPI_DMA_CH_AUTO && light == 0);
    assert(bus->mosi_io_num == 14 && bus->sclk_io_num == 12 && bus->miso_io_num == -1);
    return ESP_OK;
}

esp_err_t spi_bus_add_device(int host, const spi_device_interface_config_t *dev, spi_device_handle_t *handle)
{
    assert(host == SPI2_HOST && dev->clock_speed_hz == 40000000 && dev->mode == 0);
    *handle = &cs;
    return ESP_OK;
}

esp_err_t spi_device_polling_transmit(spi_device_handle_t handle, spi_transaction_t *transfer)
{
    assert(handle == &cs && !cs && light == 0 && transfer->length % 8 == 0);
    const uint8_t *data = transfer->tx_buffer;
    size_t n = transfer->length / 8;
    if (!dc) {
        assert(command == -1 && n == 1);
        command = data[0];
        if ((command == 0xC8 && !strcmp(fault, "init")) ||
            (command == 0x29 && !strcmp(fault, "on"))) return ESP_FAIL;
    } else if (command == 0x2C) {
        if (pixels == 320 * 240 * 2 && !strcmp(fault, "frame")) return ESP_FAIL;
        pixels += n;
        return ESP_OK;
    }
    assert(command >= 0 && n > 0 && n <= 32);
    for (size_t i = 0; i < n; i++) printf("%02x", data[i]);
    return ESP_OK;
}

void vTaskDelay(int ticks)
{
    assert(cs);
    printf("wait %d\n", ticks);
}

int main(int argc, char **argv)
{
    assert(argc == 2);
    fault = argv[1];
    assert(!launcher_lcd_display_on());
    bool ok = launcher_lcd_init();
    assert(cs && !light && ok == (strcmp(fault, "init") != 0));
    if (ok) {
        assert(pixels == 320 * 240 * 2);
        const uint8_t rgb565[] = {0xf8, 0x00};
        launcher_lcd_window(0, 0, 1, 1);
        launcher_lcd_write(rgb565, sizeof(rgb565));
        launcher_lcd_window_end();
    }
    assert(launcher_lcd_display_on() == !*fault);
    assert(cs && light == !*fault);
    return 0;
}
