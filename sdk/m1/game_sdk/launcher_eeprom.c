// M1 V1.1 只操作 Launcher 规定的单页启动记录。
#include "launcher_eeprom.h"

#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "launcher_config.h"

#define EEPROM_TIMEOUT_MS    50
#define EEPROM_WRITE_MS       5
#define BOOT_MAGIC           "BOOT"
#define BOOT_RECORD_SIZE      8  // magic[4], slot, failures, checksum, reserved
_Static_assert(LAUNCHER_EEPROM_BOOT_OFFSET == 0x80 && BOOT_RECORD_SIZE == 8, "M1 V1.1 boot record");

static i2c_master_dev_handle_t device;

bool launcher_eeprom_init(i2c_master_bus_handle_t bus)
{
    if (!bus) return false;
    if (device) return true;
    const i2c_device_config_t config = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = LAUNCHER_EEPROM_ADDR,
        .scl_speed_hz = LAUNCHER_EEPROM_I2C_HZ,
    };
    if (i2c_master_bus_add_device(bus, &config, &device) != ESP_OK) {
        device = NULL;
        return false;
    }
    return true;
}

static uint8_t checksum(const uint8_t *record)
{
    uint8_t sum = 0;
    for (unsigned i = 0; i < 6; ++i) sum += record[i];
    return sum;
}

static bool boot_write(uint8_t slot, uint8_t fail_count)
{
    if (!device || slot > LAUNCHER_GAME_COUNT) return false;
    uint8_t packet[1 + BOOT_RECORD_SIZE] = {LAUNCHER_EEPROM_BOOT_OFFSET};
    uint8_t *record = packet + 1;
    memcpy(record, BOOT_MAGIC, 4);
    record[4] = slot;
    record[5] = fail_count;
    record[6] = checksum(record);
    if (i2c_master_transmit(device, packet, sizeof(packet), EEPROM_TIMEOUT_MS) != ESP_OK) return false;
    vTaskDelay(pdMS_TO_TICKS(EEPROM_WRITE_MS));
    return true;
}

bool launcher_eeprom_boot_get(uint8_t *slot, uint8_t *fail_count)
{
    if (!slot || !fail_count) return false;
    *slot = *fail_count = 0;
    const uint8_t offset = LAUNCHER_EEPROM_BOOT_OFFSET;
    uint8_t record[BOOT_RECORD_SIZE];
    if (!device || i2c_master_transmit_receive(device, &offset, 1, record, sizeof(record),
                                               EEPROM_TIMEOUT_MS) != ESP_OK ||
        memcmp(record, BOOT_MAGIC, 4) != 0 || record[6] != checksum(record) ||
        record[4] > LAUNCHER_GAME_COUNT) return false;
    *slot = record[4];
    *fail_count = record[5];
    return true;
}

uint8_t launcher_eeprom_boot_fail_inc(void)
{
    uint8_t slot, failures;
    if (!launcher_eeprom_boot_get(&slot, &failures) || !slot) return UINT8_MAX;
    if (failures >= LAUNCHER_BOOT_MAX_FAIL) return LAUNCHER_BOOT_MAX_FAIL;
    ++failures;
    return boot_write(slot, failures) ? failures : UINT8_MAX;
}

bool launcher_eeprom_boot_reset_failures(void)
{
    uint8_t slot, failures;
    if (!launcher_eeprom_boot_get(&slot, &failures)) return false;
    return !slot || !failures || boot_write(slot, 0);
}

bool launcher_eeprom_boot_clear(void)
{
    return boot_write(0, 0);
}
