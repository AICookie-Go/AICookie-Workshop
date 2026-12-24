#pragma once

// 首帧提交并成功开屏后调用，确认 OTA 运行状态并清连续启动失败计数。
void launcher_boot_confirm_running(void);

// 清启动标记、切回 Launcher 所在的 factory 分区并重启。
void launcher_boot_exit_to_launcher(void);
