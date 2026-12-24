// 玩法屏显实现：PSRAM 帧缓冲 + 5x7 ASCII 字库（2 倍放大）+ 整屏与局部推帧。
// 帧缓冲放 PSRAM（320*240*2=150KB），DMA 不能直读 PSRAM/flash，
// flush 时经内部 RAM staging 分块拷贝（与 Launcher lcd 驱动同策略）。
#include "game_display.h"

#include <string.h>

#include "esp_heap_caps.h"
#include "launcher_lcd.h"

#define FB_PIXELS (GAME_LCD_WIDTH * GAME_LCD_HEIGHT)
#define STAGING_LEN 8192

static uint16_t *framebuffer;
static uint8_t *staging;

// 经典 5x7 点阵（列位序，bit0 在上），ASCII 0x20~0x7E
static const uint8_t font5x7[][5] = {
    {0x00, 0x00, 0x00, 0x00, 0x00},  // 空格
    {0x00, 0x00, 0x5F, 0x00, 0x00},  // !
    {0x00, 0x07, 0x00, 0x07, 0x00},  // "
    {0x14, 0x7F, 0x14, 0x7F, 0x14},  // #
    {0x24, 0x2A, 0x7F, 0x2A, 0x12},  // $
    {0x23, 0x13, 0x08, 0x64, 0x62},  // %
    {0x36, 0x49, 0x55, 0x22, 0x50},  // &
    {0x00, 0x05, 0x03, 0x00, 0x00},  // '
    {0x00, 0x1C, 0x22, 0x41, 0x00},  // (
    {0x00, 0x41, 0x22, 0x1C, 0x00},  // )
    {0x08, 0x2A, 0x1C, 0x2A, 0x08},  // *
    {0x08, 0x08, 0x3E, 0x08, 0x08},  // +
    {0x00, 0x50, 0x30, 0x00, 0x00},  // ,
    {0x08, 0x08, 0x08, 0x08, 0x08},  // -
    {0x00, 0x60, 0x60, 0x00, 0x00},  // .
    {0x20, 0x10, 0x08, 0x04, 0x02},  // /
    {0x3E, 0x51, 0x49, 0x45, 0x3E},  // 0
    {0x00, 0x42, 0x7F, 0x40, 0x00},  // 1
    {0x42, 0x61, 0x51, 0x49, 0x46},  // 2
    {0x21, 0x41, 0x45, 0x4B, 0x31},  // 3
    {0x18, 0x14, 0x12, 0x7F, 0x10},  // 4
    {0x27, 0x45, 0x45, 0x45, 0x39},  // 5
    {0x3C, 0x4A, 0x49, 0x49, 0x30},  // 6
    {0x01, 0x71, 0x09, 0x05, 0x03},  // 7
    {0x36, 0x49, 0x49, 0x49, 0x36},  // 8
    {0x06, 0x49, 0x49, 0x29, 0x1E},  // 9
    {0x00, 0x36, 0x36, 0x00, 0x00},  // :
    {0x00, 0x56, 0x36, 0x00, 0x00},  // ;
    {0x08, 0x14, 0x22, 0x41, 0x00},  // <
    {0x14, 0x14, 0x14, 0x14, 0x14},  // =
    {0x00, 0x41, 0x22, 0x14, 0x08},  // >
    {0x02, 0x01, 0x51, 0x09, 0x06},  // ?
    {0x32, 0x49, 0x79, 0x41, 0x3E},  // @
    {0x7E, 0x11, 0x11, 0x11, 0x7E},  // A
    {0x7F, 0x49, 0x49, 0x49, 0x36},  // B
    {0x3E, 0x41, 0x41, 0x41, 0x22},  // C
    {0x7F, 0x41, 0x41, 0x22, 0x1C},  // D
    {0x7F, 0x49, 0x49, 0x49, 0x41},  // E
    {0x7F, 0x09, 0x09, 0x09, 0x01},  // F
    {0x3E, 0x41, 0x49, 0x49, 0x7A},  // G
    {0x7F, 0x08, 0x08, 0x08, 0x7F},  // H
    {0x00, 0x41, 0x7F, 0x41, 0x00},  // I
    {0x20, 0x40, 0x41, 0x3F, 0x01},  // J
    {0x7F, 0x08, 0x14, 0x22, 0x41},  // K
    {0x7F, 0x40, 0x40, 0x40, 0x40},  // L
    {0x7F, 0x02, 0x0C, 0x02, 0x7F},  // M
    {0x7F, 0x04, 0x08, 0x10, 0x7F},  // N
    {0x3E, 0x41, 0x41, 0x41, 0x3E},  // O
    {0x7F, 0x09, 0x09, 0x09, 0x06},  // P
    {0x3E, 0x41, 0x51, 0x21, 0x5E},  // Q
    {0x7F, 0x09, 0x19, 0x29, 0x46},  // R
    {0x46, 0x49, 0x49, 0x49, 0x31},  // S
    {0x01, 0x01, 0x7F, 0x01, 0x01},  // T
    {0x3F, 0x40, 0x40, 0x40, 0x3F},  // U
    {0x1F, 0x20, 0x40, 0x20, 0x1F},  // V
    {0x3F, 0x40, 0x38, 0x40, 0x3F},  // W
    {0x63, 0x14, 0x08, 0x14, 0x63},  // X
    {0x03, 0x04, 0x78, 0x04, 0x03},  // Y
    {0x61, 0x51, 0x49, 0x45, 0x43},  // Z
    {0x00, 0x7F, 0x41, 0x41, 0x00},  // [
    {0x02, 0x04, 0x08, 0x10, 0x20},  // '\'
    {0x00, 0x41, 0x41, 0x7F, 0x00},  // ]
    {0x04, 0x02, 0x01, 0x02, 0x04},  // ^
    {0x40, 0x40, 0x40, 0x40, 0x40},  // _
    {0x00, 0x01, 0x02, 0x04, 0x00},  // `
    {0x20, 0x54, 0x54, 0x54, 0x78},  // a
    {0x7F, 0x48, 0x44, 0x44, 0x38},  // b
    {0x38, 0x44, 0x44, 0x44, 0x20},  // c
    {0x38, 0x44, 0x44, 0x48, 0x7F},  // d
    {0x38, 0x54, 0x54, 0x54, 0x18},  // e
    {0x08, 0x7E, 0x09, 0x01, 0x02},  // f
    {0x0C, 0x52, 0x52, 0x52, 0x3E},  // g
    {0x7F, 0x08, 0x04, 0x04, 0x78},  // h
    {0x00, 0x44, 0x7D, 0x40, 0x00},  // i
    {0x20, 0x40, 0x44, 0x3D, 0x00},  // j
    {0x7F, 0x10, 0x28, 0x44, 0x00},  // k
    {0x00, 0x41, 0x7F, 0x40, 0x00},  // l
    {0x7C, 0x04, 0x18, 0x04, 0x78},  // m
    {0x7C, 0x08, 0x04, 0x04, 0x78},  // n
    {0x38, 0x44, 0x44, 0x44, 0x38},  // o
    {0x7C, 0x14, 0x14, 0x14, 0x08},  // p
    {0x08, 0x14, 0x14, 0x18, 0x7C},  // q
    {0x7C, 0x08, 0x04, 0x04, 0x08},  // r
    {0x48, 0x54, 0x54, 0x54, 0x20},  // s
    {0x04, 0x3F, 0x44, 0x40, 0x20},  // t
    {0x3C, 0x40, 0x40, 0x20, 0x7C},  // u
    {0x1C, 0x20, 0x40, 0x20, 0x1C},  // v
    {0x3C, 0x40, 0x30, 0x40, 0x3C},  // w
    {0x44, 0x28, 0x10, 0x28, 0x44},  // x
    {0x0C, 0x50, 0x50, 0x50, 0x3C},  // y
    {0x44, 0x64, 0x54, 0x4C, 0x44},  // z
    {0x00, 0x08, 0x36, 0x41, 0x00},  // {
    {0x00, 0x00, 0x7F, 0x00, 0x00},  // |
    {0x00, 0x41, 0x36, 0x08, 0x00},  // }
    {0x08, 0x08, 0x2A, 0x1C, 0x08},  // ~
};

int game_display_init(void)
{
    if (framebuffer) {
        return 0;
    }
    framebuffer = heap_caps_calloc(FB_PIXELS, sizeof(uint16_t), MALLOC_CAP_SPIRAM);
    staging = heap_caps_malloc(STAGING_LEN, MALLOC_CAP_INTERNAL | MALLOC_CAP_DMA);
    if (!framebuffer || !staging) {
        free(framebuffer);
        free(staging);
        framebuffer = NULL;
        staging = NULL;
        return -1;
    }
    return 0;
}

void game_display_clear(uint16_t color)
{
    if (!framebuffer) {
        return;
    }
    for (int index = 0; index < FB_PIXELS; ++index) {
        framebuffer[index] = color;
    }
}

void game_display_pixel(int x, int y, uint16_t color)
{
    if (!framebuffer || x < 0 || y < 0 || x >= GAME_LCD_WIDTH || y >= GAME_LCD_HEIGHT) {
        return;
    }
    framebuffer[y * GAME_LCD_WIDTH + x] = color;
}

void game_display_fill_rect(int x, int y, int w, int h, uint16_t color)
{
    if (!framebuffer || w <= 0 || h <= 0) {
        return;
    }
    int x0 = x < 0 ? 0 : x;
    int y0 = y < 0 ? 0 : y;
    int x1 = x + w > GAME_LCD_WIDTH ? GAME_LCD_WIDTH : x + w;
    int y1 = y + h > GAME_LCD_HEIGHT ? GAME_LCD_HEIGHT : y + h;
    for (int row = y0; row < y1; ++row) {
        for (int column = x0; column < x1; ++column) {
            framebuffer[row * GAME_LCD_WIDTH + column] = color;
        }
    }
}

void game_display_frame_rect(int x, int y, int w, int h, uint16_t color)
{
    game_display_hline(x, y, w, color);
    game_display_hline(x, y + h - 1, w, color);
    game_display_vline(x, y, h, color);
    game_display_vline(x + w - 1, y, h, color);
}

void game_display_hline(int x, int y, int w, uint16_t color)
{
    game_display_fill_rect(x, y, w, 1, color);
}

void game_display_vline(int x, int y, int h, uint16_t color)
{
    game_display_fill_rect(x, y, 1, h, color);
}

// 5x7 字库 2 倍放大：字符格 12x16（含 2px 字距）
static void draw_char(int x, int y, char ch, uint16_t fg, uint16_t bg)
{
    if (ch < 0x20 || ch > 0x7E) {
        ch = 0x7F;  // 不可见字符画实心块
    }
    const uint8_t *glyph = font5x7[ch - 0x20];
    for (int column = 0; column < 5; ++column) {
        for (int row = 0; row < 7; ++row) {
            uint16_t color = (glyph[column] >> row) & 1 ? fg : bg;
            game_display_fill_rect(x + column * 2, y + row * 2, 2, 2, color);
        }
    }
    game_display_fill_rect(x + 10, y, 2, 14, bg);  // 字距
}

// ---- 自定义 CJK 字库（UTF-8 中英混排）----

static const game_font_t *cjk_font;

void game_display_set_cjk_font(const game_font_t *font)
{
    cjk_font = font;
}

// 在 (x,y) 绘制一个 CJK 字形；命中返回宽度，未命中返回 0。
static int draw_cjk_glyph(int x, int y, uint32_t code, uint16_t fg, uint16_t bg)
{
    if (!cjk_font) {
        return 0;
    }
    const game_glyph_t *glyph = NULL;
    for (uint16_t index = 0; index < cjk_font->count; ++index) {
        if (cjk_font->glyphs[index].code == code) {
            glyph = &cjk_font->glyphs[index];
            break;
        }
    }
    const int w = cjk_font->width;
    const int h = cjk_font->height;
    if (!glyph) {
        // 未命中：同尺寸空心方框占位（可见的"缺字"提示）
        game_display_frame_rect(x, y, w, h, fg);
        return w + 2;
    }
    const int stride = (w + 7) / 8;
    for (int row = 0; row < h; ++row) {
        for (int col = 0; col < w; ++col) {
            const uint8_t bit = (uint8_t)(glyph->bits[row * stride + col / 8] >> (7 - col % 8));
            game_display_pixel(x + col, y + row, (bit & 1) ? fg : bg);
        }
    }
    return w + 2;
}

// 解码 UTF-8 首字符：返回字节数（1=ASCII/非法），code 输出码点。
static int utf8_decode(const char *text, uint32_t *code)
{
    const uint8_t c = (uint8_t)*text;
    *code = c;
    if (c < 0x80) {
        return 1;
    }
    int len = 0;
    uint32_t value = 0;
    if ((c & 0xE0) == 0xC0) {
        len = 2;
        value = c & 0x1F;
    } else if ((c & 0xF0) == 0xE0) {
        len = 3;
        value = c & 0x0F;
    } else if ((c & 0xF8) == 0xF0) {
        len = 4;
        value = c & 0x07;
    } else {
        return 1;  // 非法首字节，按单字节跳过
    }
    for (int index = 1; index < len; ++index) {
        const uint8_t cc = (uint8_t)text[index];
        if ((cc & 0xC0) != 0x80) {
            return index ? index : 1;  // 序列中断，消费已读字节
        }
        value = (value << 6) | (cc & 0x3F);
    }
    *code = value;
    return len;
}

void game_display_text(int x, int y, const char *text, uint16_t fg, uint16_t bg)
{
    while (*text) {
        uint32_t code = 0;
        const int bytes = utf8_decode(text, &code);
        text += bytes;
        if (bytes == 1) {
            draw_char(x, y, (char)code, fg, bg);
            x += 12;
        } else {
            const int width = draw_cjk_glyph(x, y, code, fg, bg);
            x += width ? width : 6;  // 未装载字库时中文按半角宽跳过
        }
    }
}

int game_display_text_width(const char *text)
{
    int width = 0;
    while (*text) {
        uint32_t code = 0;
        const int bytes = utf8_decode(text, &code);
        text += bytes;
        if (bytes == 1) {
            width += 12;
        } else if (cjk_font) {
            // 已装载字库：按字库字格宽（缺字画框也占同宽，与绘制一致）
            width += cjk_font->width + 2;
        } else {
            width += 6;  // 未装载字库：按半角宽
        }
    }
    return width ? width - 2 : 0;
}

// 帧缓冲采用原生 RGB565，发送到 JD9853 前只转换一次。
static void pack_pixels(uint8_t *out, const uint16_t *pixels, size_t n)
{
    for (size_t i = 0; i < n; ++i) {
        out[2 * i] = (uint8_t)(pixels[i] >> 8);
        out[2 * i + 1] = (uint8_t)pixels[i];
    }
}

void game_display_flush(void)
{
    if (!framebuffer) {
        return;
    }
    // 裸 SPI 三件套（与 Launcher 修复版同步；esp_lcd 在该面板会花屏）：
    // PSRAM 帧缓冲 DMA 不可达，先拷进内部 staging 再分块发送。
    launcher_lcd_window(0, 0, GAME_LCD_WIDTH, GAME_LCD_HEIGHT);
    const uint16_t *cursor = framebuffer;
    size_t remain = sizeof(uint16_t) * FB_PIXELS;
    while (remain) {
        size_t chunk = remain < STAGING_LEN ? remain : STAGING_LEN;
        pack_pixels(staging, cursor, chunk / 2);
        launcher_lcd_write(staging, chunk);
        cursor += chunk / 2;
        remain -= chunk;
    }
    launcher_lcd_window_end();
}

_Static_assert(STAGING_LEN >= GAME_LCD_WIDTH * sizeof(uint16_t), "need one full row");

void game_display_flush_rect(int x, int y, int w, int h)
{
    if (!framebuffer || !staging || x < 0 || y < 0 || x >= GAME_LCD_WIDTH ||
        y >= GAME_LCD_HEIGHT || w <= 0 || h <= 0 ||
        w > GAME_LCD_WIDTH - x || h > GAME_LCD_HEIGHT - y) return;
    const size_t row_bytes = (size_t)w * sizeof(uint16_t);
    const size_t capacity = STAGING_LEN / row_bytes;
    launcher_lcd_window(x, y, w, h);
    for (size_t row = 0; row < (size_t)h;) {
        size_t rows = (size_t)h - row;
        if (rows > capacity) rows = capacity;
        for (size_t i = 0; i < rows; ++i) {
            const uint16_t *src = framebuffer + (y + row + i) * GAME_LCD_WIDTH + x;
            pack_pixels(staging + i * row_bytes, src, w);
        }
        launcher_lcd_write(staging, rows * row_bytes);
        row += rows;
    }
    launcher_lcd_window_end();
}
