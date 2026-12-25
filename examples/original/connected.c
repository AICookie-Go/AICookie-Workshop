/* Minimal services demo. No request at startup. Only the selected public
   forecast URL leaves the app. The last station is stored locally. */
#include "play.h"
#include "play_services.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define API "https://api.open-meteo.com/v1/forecast?"
#define BG RGB(12, 21, 35)
#define INK RGB(241, 246, 249)
#define MINT RGB(80, 239, 193)
#define GOLD RGB(255, 194, 86)

static const char *const city[] = {"BEIJING", "SHANGHAI"};
static const char *const url[] = {
    API "latitude=39.90&longitude=116.41&current=temperature_2m",
    API "latitude=31.23&longitude=121.47&current=temperature_2m"
};
static int selected, pending;
static const char *save_state;
static char body[4096], reading[24];

static const char *source(int result) {
    switch (result) {
        case NET_LIVE: return "LIVE";
        case NET_CACHE: return "CACHE";
        case NET_STALE: return "OFFLINE / STALE";
        case NET_OFFLINE: return "OFFLINE / EMPTY";
        case NET_UNSUPPORTED: return "UNSUPPORTED";
        case NET_DENIED: return "DENIED";
        case NET_TOO_LARGE: return "TOO LARGE";
        case NET_BUSY: return "BUSY";
        default: return "FETCH FAILED";
    }
}

/* For this response shape only. Ignore the similarly named units object. */
static bool temperature(void) {
    const char *current = strstr(body, "\"current\"");
    const char *key = current ? strstr(current, "\"temperature_2m\"") : NULL;
    const char *value = key ? strchr(key, ':') : NULL;
    if (!value) return false;
    char *end;
    float c = strtof(value + 1, &end);
    if (end == value + 1 || !isfinite(c) || c < -100 || c > 100) return false;
    end += strspn(end, " \r\n\t");
    if (*end != '}' && *end != ',') return false;
    snprintf(reading, sizeof reading, "TEMP  %.1f C", (double)c);
    return true;
}

static void draw(const char *state) {
    rect(0, 0, WIDTH, HEIGHT, BG);
    text(16, 14, "OPEN-METEO", MINT, BG);
    text(16, 48, city[selected], INK, BG);
    text(16, 72, reading[0] ? reading : "NO READING", INK, BG);
    text(16, 98, state, GOLD, BG);
    text(16, 124, save_state, MINT, BG);
    rect(16, 161, 288, 2, MINT);
    text(16, 180, "< > CITY + SAVE", INK, BG);
    text(16, 208, "A READ    B REFRESH", INK, BG);
    present(0, 0, WIDTH, HEIGHT);
}

void play_init(void) {
    char saved[2];
    int n = store_read("city", saved, sizeof saved);
    bool valid = n == 1 && (saved[0] == '0' || saved[0] == '1');
    selected = valid && saved[0] == '1';
    save_state = n < 0 ? "STORE UNAVAILABLE" : valid ? "RESTORED" : "DEFAULT";
    pending = 0;
    reading[0] = 0;
    draw("READY");
}

void play_tick(uint32_t ms, unsigned held, unsigned pressed) {
    (void)ms;
    (void)held;
    if (pressed & (KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B)) {
        if (pressed & (KEY_LEFT | KEY_RIGHT)) {
            selected ^= 1;
            save_state = store_write("city", selected ? "1" : "0") == 0
                         ? "SAVED" : "STORE UNAVAILABLE";
        }
        reading[0] = 0;  /* Never carry a value across stations. */
        int r = (pressed & KEY_B) ? net_refresh_async(url[selected])
                                  : net_get_async(url[selected]);
        pending = r == 1;
        draw(pending ? "LOADING" : source(r));
        return;
    }
    if (!pending) return;
    int n = net_poll(body, sizeof body);
    if (!n) return;
    pending = 0;
    if (n < 0) draw(source(n));
    else draw(temperature() ? source(net_status()) : "INVALID DATA");
}
