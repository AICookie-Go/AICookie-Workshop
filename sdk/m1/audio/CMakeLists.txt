idf_component_register(SRCS "m1_audio.c"
                       INCLUDE_DIRS "."
                       REQUIRES esp_driver_i2c
                       PRIV_REQUIRES game_sdk esp_driver_i2s esp_driver_gpio)
