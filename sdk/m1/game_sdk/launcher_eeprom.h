#pragma once

#include <stdbool.h>
#include <stdint.h>
#include "driver/i2c_master.h"

// M1 V1.1 启动记录专用。初始化仅挂载 I²C 设备，未进行容量探测或写入。
bool launcher_eeprom_init(i2c_master_bus_handle_t bus);

// 槽号 0 表示无标记，1 至 4 对应 game_0 至 game_3。记录无效时两项清零。
bool launcher_eeprom_boot_get(uint8_t *slot, uint8_t *fail_count);

// 仅变更已有标记的计数。无活动槽或读写失败时返回 UINT8_MAX。
uint8_t launcher_eeprom_boot_fail_inc(void);

// 供 launcher_boot 使用，不提供选择其他槽位的写接口。
bool launcher_eeprom_boot_reset_failures(void);
bool launcher_eeprom_boot_clear(void);
