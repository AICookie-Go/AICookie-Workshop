// Single-page I2C mock. Reject every transaction outside the boot marker.
#include <assert.h>
#include <string.h>
#include "launcher_eeprom.h"

static uint8_t page[8];
static unsigned writes, delays;
static bool fail_io;

void vTaskDelay(int ticks) {
    assert(ticks == 5);
    ++delays;
}

esp_err_t i2c_master_bus_add_device(void *bus, const i2c_device_config_t *cfg, void **out) {
    assert(bus && cfg->device_address == 0x50 && cfg->scl_speed_hz == 100000);
    *out = bus;
    return ESP_OK;
}

esp_err_t i2c_master_transmit(void *device, const uint8_t *data, size_t len, int timeout) {
    assert(device && len == 9 && data[0] == 0x80 && timeout > 0);
    if (fail_io) return ESP_FAIL;
    ++writes;
    memcpy(page, data + 1, sizeof page);
    return ESP_OK;
}

esp_err_t i2c_master_transmit_receive(void *device, const uint8_t *request, size_t len,
                                       uint8_t *data, size_t count, int timeout) {
    assert(device && len == 1 && request[0] == 0x80 && count == sizeof page && timeout > 0);
    if (fail_io) return ESP_FAIL;
    memcpy(data, page, count);
    return ESP_OK;
}

static void seed(uint8_t slot) {
    memcpy(page, "BOOT", 4);
    page[4] = slot;
    page[5] = 0;
    page[6] = (uint8_t)('B' + 'O' + 'O' + 'T' + slot);
    page[7] = 0;
}

int main(void) {
    uint8_t slot = 3, failures = 9;
    assert(!launcher_eeprom_boot_clear() && !writes);
    assert(!launcher_eeprom_init(NULL) && launcher_eeprom_init(page) && !writes);
    assert(!launcher_eeprom_boot_get(&slot, &failures) && !slot && !failures);
    seed(5);  // Valid checksum, invalid slot.
    assert(!launcher_eeprom_boot_get(&slot, &failures));
    seed(4);
    page[6] ^= 1;
    assert(!launcher_eeprom_boot_get(&slot, &failures));
    assert(launcher_eeprom_boot_fail_inc() == UINT8_MAX && !writes);

    seed(4);
    assert(launcher_eeprom_boot_get(&slot, &failures) && slot == 4 && !failures);
    for (unsigned i = 1; i <= 3; ++i) {
        assert(launcher_eeprom_boot_fail_inc() == i);
        assert(page[4] == 4 && page[5] == i && page[7] == 0);
        assert(page[6] == (uint8_t)('B' + 'O' + 'O' + 'T' + 4 + i));
    }
    assert(launcher_eeprom_boot_fail_inc() == 3 && writes == 3);
    assert(launcher_eeprom_boot_reset_failures() && writes == 4);
    assert(launcher_eeprom_boot_get(&slot, &failures) && slot == 4 && !failures);

    fail_io = true;
    assert(launcher_eeprom_boot_fail_inc() == UINT8_MAX);
    assert(!launcher_eeprom_boot_clear() && writes == 4);
    fail_io = false;
    assert(launcher_eeprom_boot_clear() && writes == 5 && delays == 5);
    assert(launcher_eeprom_boot_get(&slot, &failures) && !slot && !failures);
    assert(launcher_eeprom_boot_fail_inc() == UINT8_MAX && writes == 5);
    return 0;
}
