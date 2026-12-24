#pragma once
#include <stddef.h>
#include "esp_err.h"
typedef struct adc_oneshot_unit_ctx_t *adc_oneshot_unit_handle_t;
typedef int adc_channel_t;
enum { ADC_CHANNEL_2 = 2, ADC_BITWIDTH_12 = 12, ADC_ATTEN_DB_12 = 3 };
typedef struct { int atten, bitwidth; } adc_oneshot_chan_cfg_t;
esp_err_t adc_oneshot_config_channel(adc_oneshot_unit_handle_t handle,
    adc_channel_t channel, const adc_oneshot_chan_cfg_t *config);
esp_err_t adc_oneshot_read(adc_oneshot_unit_handle_t handle, adc_channel_t channel, int *raw);
