#pragma once
#include <stdbool.h>
#include <stddef.h>
#include "driver/i2c_master.h"

// One output per boot. Mute before handing control back to the Launcher.
bool m1_audio_open(i2c_master_bus_handle_t bus);
bool m1_audio_write(const void *stereo, size_t bytes);
void m1_audio_mute(void);
