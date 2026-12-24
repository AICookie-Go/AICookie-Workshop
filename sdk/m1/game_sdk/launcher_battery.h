#pragma once

#include <stdbool.h>

#include "esp_adc/adc_oneshot.h"

// M1 V1.1 uses ADC1_CH9 for the battery and ADC1_CH2 for both auxiliary keys.
// This driver owns the unit. Keys borrow it without using the battery calibration.
adc_oneshot_unit_handle_t launcher_battery_adc_unit(void);
void launcher_battery_init(void);

// 电池电压 mV（节点 ×2 还原并钳位到 3000~4300mV），采样失败返回 -1。
int launcher_battery_voltage_mv(void);

// GPIO2 CHGB_DET, active high.
bool launcher_battery_charging(void);

// 分压节点原始电压 mV（未做任何换算，诊断用），采样失败返回 -1。
int launcher_battery_node_mv(void);

// 电量百分比 0~100（锂电放电曲线插值），采样失败返回 -1。
int launcher_battery_percent(void);

// 电池电压 mV → 电量百分比（锂电放电曲线插值；非法输入返回 -1）。
int launcher_battery_percent_from_mv(int millivolt);
