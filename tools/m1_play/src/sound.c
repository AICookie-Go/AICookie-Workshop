#include "board_pins.h"
#include "driver/i2c_master.h"
#include "driver/i2s_std.h"
#ifdef AICOOKIE_M1_V11
#include "m1_audio.h"
#else
#include "esp_codec_dev.h"
#include "esp_codec_dev_defaults.h"
#endif
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "play_runtime/pcm_queue.h"
#include <math.h>
#include <stdatomic.h>

static TaskHandle_t player;
#ifdef AICOOKIE_M1_V11
void sound_stop(void) { m1_audio_mute(); }
#else
static esp_codec_dev_handle_t codec;
#endif
static atomic_uint blocks, errors, gaps;
static void pump(void *arg) {
    int16_t ring[192], mono[48], stereo[96];
    play_pcm_queue q;
    play_pcm_init(&q,ring,192);
    int remaining=0, hz=0;
    int64_t last=0;
    while(1) {
        uint32_t note;
        if (xTaskNotifyWait(0,UINT32_MAX,&note,0)) {
            hz=note;
            remaining=2400;
        }
        for (int i=0;i<48;i++) {
            mono[i]=0;
            if (remaining) {
                mono[i]=(int16_t)(5*remaining*sinf(6.2831853f*hz*(2400-remaining)/24000.f));
                remaining--;
            }
        }
        if (!play_pcm_push(&q,mono,48)) errors++;
        if (q.used<96) continue;
        play_pcm_pop(&q,mono,48);
        for(int i=0;i<48;i++) stereo[i*2]=stereo[i*2+1]=mono[i];
#ifdef AICOOKIE_M1_V11
        if (!m1_audio_write(stereo, sizeof stereo)) {
#else
        if (esp_codec_dev_write(codec,stereo,sizeof stereo)!=ESP_CODEC_DEV_OK) {
#endif
            errors++;
            vTaskDelay(2);
        }
        int64_t now=esp_timer_get_time();
        if(last && now-last>8000) gaps++;
        last=now;
        blocks++;
    }
}
void note(unsigned hz) { if(player) xTaskNotify(player,hz,eSetValueWithOverwrite); }
void sound_report(void) {printf("PCM blocks=%u err=%u gaps8=%u\n", (unsigned)blocks,(unsigned)errors,(unsigned)gaps);}
bool sound_start(i2c_master_bus_handle_t bus) {
#ifdef AICOOKIE_M1_V11
    if (!m1_audio_open(bus)) return false;
    if (xTaskCreatePinnedToCore(pump,"tone",4096,NULL,6,&player,1)==pdPASS) return true;
    sound_stop();
    return false;
#else
    if(i2c_master_probe(bus,0x18,30)!=ESP_OK) return false;
    i2s_chan_handle_t tx;
    i2s_chan_config_t chan=I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0,I2S_ROLE_MASTER);
    chan.dma_desc_num=4;
    chan.dma_frame_num=48;
    chan.auto_clear=true;
    if(i2s_new_channel(&chan,&tx,NULL)!=ESP_OK) return false;
    i2s_std_config_t fmt={
        .clk_cfg=I2S_STD_CLK_DEFAULT_CONFIG(24000),
        .slot_cfg=I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT,I2S_SLOT_MODE_STEREO),
        .gpio_cfg={.mclk=BOARD_I2S_MCLK,.bclk=BOARD_I2S_BCLK,.ws=BOARD_I2S_WS,.dout=BOARD_I2S_DOUT,.din=I2S_GPIO_UNUSED}};
    if(i2s_channel_init_std_mode(tx,&fmt)!=ESP_OK || i2s_channel_enable(tx)!=ESP_OK) return false;
    audio_codec_i2c_cfg_t i2c={.port=0,.addr=ES8311_CODEC_DEFAULT_ADDR,.bus_handle=bus};
    audio_codec_i2s_cfg_t i2s={.port=0,.tx_handle=tx};
    es8311_codec_cfg_t dac={.ctrl_if=audio_codec_new_i2c_ctrl(&i2c),
        .gpio_if=audio_codec_new_gpio(),.codec_mode=ESP_CODEC_DEV_WORK_MODE_DAC,
        .use_mclk=true,.pa_pin=-1,.mclk_div=256};
    esp_codec_dev_cfg_t dev={.dev_type=ESP_CODEC_DEV_TYPE_OUT,
        .codec_if=es8311_codec_new(&dac),.data_if=audio_codec_new_i2s_data(&i2s)};
    codec=esp_codec_dev_new(&dev);
    esp_codec_dev_sample_info_t samples={.sample_rate=24000,.channel=2,.bits_per_sample=16,.channel_mask=3};
    if(!codec || esp_codec_dev_open(codec,&samples) || esp_codec_dev_set_out_vol(codec,20)) return false;
    return xTaskCreatePinnedToCore(pump,"tone",4096,NULL,6,&player,1)==pdPASS;
#endif
}
