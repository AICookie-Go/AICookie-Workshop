/* Native preview only. Each preview page has its own driver process.
 * Frame commands stay unchanged. W/Q travel to the host, K/N come back
 * before a tick. Hex keeps embedded newlines out of the line protocol. */
#pragma once
#include "play_services.h"
#include <stdio.h>
#include <string.h>

static struct { char key[24], value[512]; } slots[10];
static unsigned used, request_id;
static int source_status, ready;
static char response[4096];

static int valid_key(const char *key) {
    static const char alphabet[] = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_";
    return key && *key && strlen(key) < sizeof slots[0].key && key[strspn(key, alphabet)] == 0;
}

static int put(const char *key, const char *value, bool send) {
    if (!valid_key(key) || !value || !*value) return NET_ERROR;
    if (strlen(value) >= sizeof slots[0].value) return NET_TOO_LARGE;
    unsigned i = 0;
    while (i < used && strcmp(slots[i].key, key)) ++i;
    if (i == used) {
        if (used >= sizeof slots / sizeof slots[0]) return NET_TOO_LARGE;
        ++used;
        strcpy(slots[i].key, key);
    }
    if (!strcmp(slots[i].value, value)) return 0;
    strcpy(slots[i].value, value);
    if (send) {
        printf("W %s ", key);
        for (const unsigned char *p = (const unsigned char *)value; *p; ++p)
            printf("%02x", (unsigned)*p);
        putchar('\n');
    }
    return 0;
}

int store_write(const char *key, const char *value) { return put(key, value, true); }

int store_read(const char *key, char *out, int cap) {
    if (!valid_key(key) || !out || cap < 1) return NET_ERROR;
    *out = 0;
    for (unsigned i = 0; i < used; ++i) {
        if (strcmp(slots[i].key, key)) continue;
        int count = (int)strlen(slots[i].value);
        if (count >= cap) return NET_TOO_LARGE;
        memcpy(out, slots[i].value, (size_t)count + 1);
        return count;
    }
    return 0;
}

static int enqueue(const char *url, unsigned force) {
    if (!url || !*url) return NET_ERROR;
    if (strlen(url) > 511) return NET_TOO_LARGE;
    for (const unsigned char *p = (const unsigned char *)url; *p; ++p)
        if (*p < 33 || *p > 126) return NET_DENIED;
    if (!++request_id) ++request_id;
    ready = 0;
    source_status = NET_PENDING;
    printf("Q %u %u %s\n", request_id, force, url);
    return 1;
}

int net_get_async(const char *url) { return enqueue(url, 0); }
int net_refresh_async(const char *url) { return enqueue(url, 1); }
int net_status(void) { return source_status; }

int net_poll(char *out, int cap) {
    if (!out || cap < 1) return NET_ERROR;
    if (!ready) return 0;
    ready = 0;
    *out = 0;
    if (source_status < 0) return source_status;
    int count = (int)strlen(response);
    if (count >= cap) return source_status = NET_TOO_LARGE;
    memcpy(out, response, (size_t)count + 1);
    return count;
}

static int nibble(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static bool unpack(char *out, size_t cap, const char *hex) {
    size_t n = strlen(hex);
    if (!n || n % 2 || n / 2 >= cap) return false;
    for (size_t i = 0; i < n; i += 2) {
        int a = nibble(hex[i]), b = nibble(hex[i+1]);
        if (a < 0 || b < 0 || !(a || b)) return false;
        out[i/2] = (char)(a * 16 + b);
    }
    out[n/2] = 0;
    return true;
}

static void receive(char *line) {
    line[strcspn(line, "\r\n")] = 0;
    if (line[0] == 'K') {
        char *key = line + 2, *hex = strchr(key, ' ');
        if (!hex) return;
        *hex++ = 0;
        char value[512];
        if (unpack(value, sizeof value, hex)) put(key, value, false);
        return;
    }
    unsigned id;
    int status, start = 0;
    if (sscanf(line, "N %u %d %n", &id, &status, &start) != 2 ||
        !start || !id || id != request_id || source_status != NET_PENDING) return;
    if (status == NET_LIVE || status == NET_STALE || status == NET_CACHE) {
        if (!unpack(response, sizeof response, line + start)) status = NET_ERROR;
    } else if (status >= 0 || status < NET_BUSY) status = NET_ERROR;
    source_status = status;
    ready = 1;
}
