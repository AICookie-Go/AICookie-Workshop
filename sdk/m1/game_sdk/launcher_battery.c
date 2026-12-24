// WLX-TMDCJ-M1 V1.1. GPIO10 battery divider, GPIO2 charge input.
#include "launcher_battery.h"

#include "board_pins.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "launcher_config.h"

#define BAT_DIVIDER       2.0f   // 470k/470k：节点电压 ×2 = 电池电压
#define BAT_VBAT_MIN_MV   3000   // 电池电压合理区间钳位
#define BAT_VBAT_MAX_MV   4300

static const char *const TAG = "launcher_battery";

static int battery_node_mv(void);

static adc_oneshot_unit_handle_t adc_unit;
static adc_cali_handle_t adc_cali;
static bool ready, charge_input;

adc_oneshot_unit_handle_t launcher_battery_adc_unit(void) { return adc_unit; }

void launcher_battery_init(void)
{
    const gpio_config_t detect = {
        .pin_bit_mask = 1ULL << BOARD_CHGB_DET,
        .mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE, .intr_type = GPIO_INTR_DISABLE,
    };
    charge_input = gpio_config(&detect) == ESP_OK;
    const adc_oneshot_unit_init_cfg_t unit = {.unit_id = ADC_UNIT_1, .ulp_mode = ADC_ULP_MODE_DISABLE};
    if (adc_oneshot_new_unit(&unit, &adc_unit) != ESP_OK) {
        ESP_LOGW(TAG, "ADC1 初始化失败，电量不可用");
        return;
    }
    const adc_oneshot_chan_cfg_t channel = {.atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12};
    if (adc_oneshot_config_channel(adc_unit, ADC_CHANNEL_9, &channel) != ESP_OK) {
        ESP_LOGW(TAG, "ADC 通道配置失败（GPIO%d）", (int)BOARD_BAT_SENSE);
        return;
    }
#ifdef ADC_CALI_SCHEME_CURVE_FITTING_SUPPORTED
    const adc_cali_curve_fitting_config_t cali = {
        .unit_id = ADC_UNIT_1,
        .chan = ADC_CHANNEL_9,
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_12,
    };
    if (adc_cali_create_scheme_curve_fitting(&cali, &adc_cali) != ESP_OK) {
        adc_cali = NULL;
        ESP_LOGW(TAG, "ADC 校准不可用，使用近似换算");
    }
#endif
    // 分压电阻 470k×2 + 100nF，时间常数约 18ms，等电容充满再采
    vTaskDelay(pdMS_TO_TICKS(150));
    ready = true;
    ESP_LOGI(TAG, "电池检测就绪：GPIO%d（470k/470k ×2 还原）", (int)BOARD_BAT_SENSE);
    // 开机立即采样一轮并打印，便于确认 ADC 链路是否正常
    const int node_mv = battery_node_mv();
    ESP_LOGI(TAG, "开机首采：节点 %dmV ≈ VBAT %dmV（percent=%d%% charging=%d）", node_mv,
             node_mv > 0 ? node_mv * 2 : -1, launcher_battery_percent(),
             (int)launcher_battery_charging());
}

// 读分压节点电压（mV）。ADC oneshot 读有短暂关中断窗口，高频访问与 systimer
// 补偿读取存在竞态（曾致 esp_timer 任务自旋 + 中断看门狗超时复位），因此结果
// 缓存 5 秒：所有调用方共享，每 5 秒至多一轮采样。玩法侧同样适用（竞态是
// ADC/systimer 之间的，与 WiFi 无关）。
static int cached_node_mv = -1;
static int64_t cached_at_us = -1000000;
#define NODE_CACHE_US 5000000

static int battery_node_mv(void)
{
    const int64_t now_us = esp_timer_get_time();
    if (cached_node_mv >= 0 && now_us - cached_at_us < NODE_CACHE_US) {
        return cached_node_mv;
    }
    int sum = 0;
    int count = 0;
    for (int sample = 0; sample < LAUNCHER_BAT_SAMPLES; ++sample) {
        int raw = 0;
        if (adc_oneshot_read(adc_unit, ADC_CHANNEL_9, &raw) != ESP_OK) {
            continue;
        }
        int mv = 0;
#ifdef ADC_CALI_SCHEME_CURVE_FITTING_SUPPORTED
        if (adc_cali) {
            if (adc_cali_raw_to_voltage(adc_cali, raw, &mv) != ESP_OK) {
                continue;
            }
        } else {
            mv = raw * 3100 / 4095;  // 12dB 衰减满量程约 3.1V
        }
#else
        mv = raw * 3100 / 4095;
#endif
        sum += mv;
        ++count;
        vTaskDelay(pdMS_TO_TICKS(2));
    }
    if (count == 0) {
        return -1;
    }
    cached_node_mv = sum / count;
    cached_at_us = now_us;
    ESP_LOGI(TAG, "Battery node: %d mV", cached_node_mv);
    return cached_node_mv;
}

int launcher_battery_voltage_mv(void)
{
    if (!ready) {
        return -1;
    }
    const int node_mv = battery_node_mv();
    if (node_mv < 0) {
        return -1;
    }
    int vbat = (int)(node_mv * BAT_DIVIDER);  // 470k/470k 分压还原
    if (vbat < BAT_VBAT_MIN_MV) {
        vbat = BAT_VBAT_MIN_MV;
    }
    if (vbat > BAT_VBAT_MAX_MV) {
        vbat = BAT_VBAT_MAX_MV;
    }
    return vbat;
}

bool launcher_battery_charging(void)
{
    return charge_input && gpio_get_level(BOARD_CHGB_DET) != 0;
}

int launcher_battery_node_mv(void)
{
    return ready ? battery_node_mv() : -1;
}

// 电池电压 → 电量百分比（锂离子放电曲线线性插值，WLX 同款表）
static int vbat_to_percent(float v)
{
    static const float tab_v[] = {3.00f, 3.30f, 3.50f, 3.60f, 3.70f, 3.75f, 3.80f, 3.85f,
                                  3.90f, 3.95f, 4.00f, 4.05f, 4.10f, 4.20f};
    static const int tab_p[] = {0, 5, 12, 20, 40, 50, 60, 68, 75, 82, 88, 93, 96, 100};
    const int n = (int)(sizeof(tab_p) / sizeof(tab_p[0]));
    if (v <= tab_v[0]) {
        return 0;
    }
    if (v >= tab_v[n - 1]) {
        return 100;
    }
    for (int i = 1; i < n; ++i) {
        if (v <= tab_v[i]) {
            const float f = (v - tab_v[i - 1]) / (tab_v[i] - tab_v[i - 1]);
            return tab_p[i - 1] + (int)(f * (tab_p[i] - tab_p[i - 1]) + 0.5f);
        }
    }
    return 100;
}

int launcher_battery_percent_from_mv(int millivolt)
{
    return millivolt > 0 ? vbat_to_percent(millivolt / 1000.0f) : -1;
}

int launcher_battery_percent(void)
{
    return launcher_battery_percent_from_mv(launcher_battery_voltage_mv());
}
