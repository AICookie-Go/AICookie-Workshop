#pragma once

#include <stdint.h>

// 玩法屏显：320x240 RGB565 帧缓冲（PSRAM）+ 基础绘制 + 整屏与局部推帧。
// 用法：launcher_lcd_init() 之后 game_display_init()，主循环里改帧缓冲 ->
// game_display_flush() 推到 LCD（约 30ms@40MHz，帧率上限 ~30fps）。

#define GAME_LCD_WIDTH  320
#define GAME_LCD_HEIGHT 240

// RGB565 颜色（宏：可用于静态常量表初始化）
#define game_color565(r, g, b) \
    ((uint16_t)((((r) & 0xF8) << 8) | (((g) & 0xFC) << 3) | ((b) >> 3)))

// 分配帧缓冲（PSRAM）。失败返回非 0（玩法可降级为无显示运行）。
int game_display_init(void);

// 整屏填色（等价 clear，语义别名）。
void game_display_clear(uint16_t color);

// 单像素（越界忽略）。
void game_display_pixel(int x, int y, uint16_t color);

// 实心矩形。
void game_display_fill_rect(int x, int y, int w, int h, uint16_t color);

// 空心矩形（线宽 1）。
void game_display_frame_rect(int x, int y, int w, int h, uint16_t color);

// 水平/垂直线。
void game_display_hline(int x, int y, int w, uint16_t color);
void game_display_vline(int x, int y, int h, uint16_t color);

// ASCII 文本（0x20~0x7E，5x7 字库 2 倍放大，字符格 12x16；不支持自动换行）。
// bg 传入 fg 同色可实现"透底"效果之外的一律实底，保证可读。
void game_display_text(int x, int y, const char *text, uint16_t fg, uint16_t bg);

// 文本像素宽度（含尾随字符间距前的净宽，按字符格 12px/字估算）。
int game_display_text_width(const char *text);

// ---- 自定义点阵字库（中文等非 ASCII 文案由玩法自行装载）----

// 单字形：code = Unicode 码点；bits = 逐行位图，每行 (width+7)/8 字节，
// bit7 = 最左像素，1 = 前景色。生成工具/数组由玩法自带。
typedef struct {
    uint16_t code;
    const uint8_t *bits;
} game_glyph_t;

typedef struct {
    uint8_t width;              // 字形宽（1~24）
    uint8_t height;             // 字形高（1~24）
    const game_glyph_t *glyphs; // 按任意顺序，内部线性查找
    uint16_t count;
} game_font_t;

// 装载/卸载自定义字库（game_display_init 之后调用；传 NULL = 卸载）。
// 装载后 game_display_text / game_display_text_width 支持 UTF-8 中英混排：
// ASCII 仍走内置 5x7；多字节序列查字库渲染（字符格 width+2 像素宽），
// 未命中的码点画同尺寸空心方框；未装载字库时中文按半角宽跳过（不画乱码）。
// 位图数据放 const 数组（编译进 flash .rodata，不占堆）。
void game_display_set_cjk_font(const game_font_t *font);

// 把整幅帧缓冲推到 LCD（阻塞 DMA，全屏约 30ms）。
void game_display_flush(void);

// 仅发送完全在屏内且非空的矩形。坐标和宽高均以像素为单位。
void game_display_flush_rect(int x, int y, int w, int h);
