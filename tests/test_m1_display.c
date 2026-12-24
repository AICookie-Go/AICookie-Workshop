// Validate actual staged driver bytes with in-memory LCD and desktop allocation.
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "game_display.h"
#include "launcher_lcd.h"
static unsigned calls, opens, closes;
static int X,Y,W,H;
static size_t sent;
static uint16_t color(int x,int y) { return (uint16_t)((x * 2053u) ^ (y * 313u) ^ 0x1234u); }
void launcher_lcd_window(uint16_t x, uint16_t y, uint16_t w, uint16_t h) {
    assert(!opens && x==X && y==Y && w==W && h==H);
    ++opens;
}
void launcher_lcd_write(const void *buf, size_t n) {
    const unsigned char *p=buf;
    assert(opens && !closes && n && n<=8192 && !(n%2) && sent+n<=(size_t)W*H*2);
    for (size_t i=0;i<n;i+=2) {
        size_t index=(sent+i)/2;
        uint16_t expected=color(X+index%W,Y+index/W);
        assert(p[i]==(expected>>8) && p[i+1]==(expected&255));
    }
    sent+=n;
    ++calls;
}
void launcher_lcd_window_end(void) {assert(opens && !closes); ++closes;}
static void test(int x,int y,int w,int h,int expect) {
    X=x; Y=y; W=w; H=h; sent=calls=opens=closes=0;
    if (expect==2) game_display_flush(); else game_display_flush_rect(x,y,w,h);
    if (!expect) assert(!sent && !opens && !closes && !calls);
    else {
        assert(sent==(size_t)w*h*2 && opens==1 && closes==1 && calls);
        if (sent>8192) assert(calls>1);
    }
}
int main(void) {
    assert(game_display_init()==0);
    for(int y=0;y<240;++y) for (int x=0;x<320;++x) game_display_pixel(x,y,color(x,y));
    test(0,0,320,240,2);
    test(0,0,320,240,1); test(319,239,1,1,1);
    test(112,105,96,16,1); test(84,37,152,152,1);
    test(16,199,288,32,1); test(208,10,96,16,1);
    test(1,1,317,239,1); test(0,0,1,240,1);
    test(-1,0,20,1,0); test(319,239,2,2,0); test(0,0,1,0,0);
    puts("PASS 12 cases (1 full, 8 rectangle, 3 invalid) / RGB565 big endian / <=8192 per write. In-memory LCD; no hardware.");
}
