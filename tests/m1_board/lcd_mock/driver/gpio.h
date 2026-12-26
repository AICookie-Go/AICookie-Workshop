#pragma once
#include "../../mock/driver/gpio.h"

enum { GPIO_NUM_11 = 11, GPIO_NUM_12, GPIO_NUM_13, GPIO_NUM_14, GPIO_MODE_OUTPUT = 2 };
esp_err_t gpio_set_level(gpio_num_t pin, int level);
