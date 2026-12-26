#pragma once
#include <stdio.h>
#define ESP_LOGI(tag, ...) ((void)(tag), fprintf(stderr, __VA_ARGS__))
#define ESP_LOGE ESP_LOGI
#define esp_err_to_name(err) "mock"
