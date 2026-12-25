#pragma once
/* Optional services v1. Include explicitly after play.h. No device credentials.
 * Results are SDK states, not HTTP response codes. See docs/development/services.md. */
enum {
    NET_PENDING = 0, NET_LIVE = 200, NET_STALE = 201, NET_CACHE = 202,
    NET_ERROR = -1, NET_UNSUPPORTED = -2, NET_TOO_LARGE = -3,
    NET_DENIED = -4, NET_OFFLINE = -5, NET_BUSY = -6
};

/* 1 accepted, negative on failure. One active selection per play. A new
 * accepted request supersedes older replies. Refresh bypasses fresh cache. */
int net_get_async(const char *url);
int net_refresh_async(const char *url);
/* Poll once per tick. >0 bytes, 0 pending/consumed, <0 error. Include space
 * for the trailing NUL in cap. No partial result. Check status for origin. */
int net_poll(char *out, int cap);
int net_status(void);

/* Keys: 1..23 ASCII letters/digits/underscores. At most ten 1..511 byte
 * text values per play. Read: bytes or 0 missing. Write: 0 accepted.
 * Negative on error or unsupported backend. Never store credentials here. */
int store_read(const char *key, char *out, int cap);
int store_write(const char *key, const char *value);
