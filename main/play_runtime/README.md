# 按需使用的玩法运行模块

[模块版本 v0.1.0](VERSION) · [配套工具与变更记录](../../iterations/MODULES.md)

在 main 下的玩法源文件引用所需头文件。各模块独立，无动态分配。运行 `bash tools/validate.sh --static` 可执行主机测试。

## 按键

默认演示已经接入 `play_runtime/key_policy.h`。空闲时最多等 10 ms（最少一个系统节拍），输入到达立即唤醒。每轮最多处理 32 条再交给 LVGL。最后 8 个空位不接受重复事件。队列完全满时新事件仍可能丢失。等待时间不能直接当成按键到屏幕的延迟。

## USB 等只读资源

引用 `play_runtime/media_read.h`，调用 `play_read_block(ctx, read_at, resync, offset, scratch, length)`。适配器负责 USB 初始化、超时、校验响应地址和内容，成功返回完整字节数，失败返回 0 或短读长度。重试前由 resync 清理残包并确认同步，缺少回调或同步失败就停止。总计最多三次读取。仅允许幂等读取，放在工作任务执行。返回 true 后才能发布 scratch 内容，不要把当前有效缓存传作临时区。

## PCM 音频

引用 `play_runtime/pcm_queue.h`，准备独立的单声道有符号 16 位样本数组。以样本数为单位调用 `play_pcm_init(&q, storage, capacity)` 并检查结果。成功后在同一任务中使用有效且不重叠的输入、输出和存储区。

- `play_pcm_push(&q, src, n)` 空间不足时整块拒绝，rejected 加一，由调用方决定稍后重试或丢弃。
- `play_pcm_pop(&q, dst, n)` 返回实际取出的样本数，缺样补零并累计 underruns。补零只能避免重复播放旧数据，不能消除音频断续。
- 跨任务访问需外部同步。设备采样率、I2S 写入、音量和 DMA 生命周期归驱动管理。默认演示不会启动音频或 USB 任务。

## RGB565 显示

M1 的 JD9853 裸 SPI 以高字节为先。绘图内存保留原生 16 位数值，在提交整屏或矩形数据前统一调用 `play_pack_rgb565_be(dst, pixels, count)`。count 为像素数，dst 至少容纳两倍字节，输入输出缓冲区必须分开。模拟器指定 `--lcd-endian be`。启用 LV_COLOR_16_SWAP 的 LVGL 已完成交换，不可重复处理。
