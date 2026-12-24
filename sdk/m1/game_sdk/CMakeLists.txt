# AICookie-Games 的 M1 V1.1 最小玩法组件。通过 EXTRA_COMPONENT_DIRS 接入。
idf_component_register(
    SRCS "launcher_boot.c" "launcher_eeprom.c" "launcher_battery.c"
         "launcher_lcd.c" "game_display.c" "game_keys.c"
    INCLUDE_DIRS "."
    REQUIRES esp_driver_gpio esp_driver_i2c esp_adc
    PRIV_REQUIRES esp_driver_spi esp_timer app_update esp_partition freertos log
)
