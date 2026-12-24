// AICookie M1 玩法侧的启动确认与返回。保留 Launcher 的回退机制。
#include "launcher_boot.h"

#include "esp_log.h"
#include "esp_ota_ops.h"
#include "esp_system.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "launcher_eeprom.h"

static const char *const TAG = "launcher_boot";

void launcher_boot_confirm_running(void)
{
    // 启动中的 OTA 只有进入 VALID 后才清除 Launcher 失败计数。
    if (esp_ota_mark_app_valid_cancel_rollback() != ESP_OK) {
        ESP_LOGE(TAG, "OTA 启动确认失败");
        return;
    }
    if (!launcher_eeprom_boot_reset_failures()) {
        ESP_LOGW(TAG, "无有效启动标记或重置失败");
    }
}

void launcher_boot_exit_to_launcher(void)
{
    const esp_partition_t *factory =
        esp_partition_find_first(ESP_PARTITION_TYPE_APP, ESP_PARTITION_SUBTYPE_APP_FACTORY, NULL);
    if (!launcher_eeprom_boot_clear()) {
        ESP_LOGW(TAG, "未能清除启动标记");
    }
    if (!factory || esp_ota_set_boot_partition(factory) != ESP_OK) {
        ESP_LOGE(TAG, "未能切回 Launcher 分区");
    }
    vTaskDelay(pdMS_TO_TICKS(300));
    esp_restart();
}
