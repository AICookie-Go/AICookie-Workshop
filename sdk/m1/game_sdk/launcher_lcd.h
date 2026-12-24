#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// JD9853 SPI 屏驱动（game_sdk 版，与 Launcher 修复版同传输层）：
// 裸 SPI（手动 CS/DC 成帧 + spi_device_polling_transmit）+ JD9853 厂商初始化序列
// + 软复位 0x01。不用 esp_lcd 组件——其分帧方式在该面板上出现过色条/噪点/白屏。
// GPIO43 = 纯背光脚（硬件 RESET 悬空）：init 阶段保持低（屏黑），
// 玩法首帧绘制完成（flush 后）再调 launcher_lcd_display_on() 开显示+背光。
// 首次初始化返回 false 时不得继续提交画面。
bool launcher_lcd_init(void);

// 开显示 + 开背光（Display On 0x29 + GPIO43 拉高）：首帧送出后调用，不闪噪点。
// 初始化或首帧 SPI 传输失败时返回 false。
bool launcher_lcd_display_on(void);

// 背光独立开关（一般玩法用不到：display_on 后常亮即可）。
void launcher_lcd_backlight(bool on);

// 画面旋转 180 度（横屏 MADCTL 0x60 <-> 0xA0）。
void launcher_lcd_set_flip(bool flip);

// ---- 设窗推帧三件套（game_display flush 用；也可做局部刷新）----
// window(x,y,w,h)：设窗口并发 0x2C 进入写 GRAM；
// write(data,bytes)：连续写像素（data 必须位于内部 RAM——DMA 不可达 PSRAM/flash）；
// window_end()：拉高 CS 结束本次写。
void launcher_lcd_window(uint16_t x, uint16_t y, uint16_t w, uint16_t h);
void launcher_lcd_write(const void *data, size_t bytes);
void launcher_lcd_window_end(void);
