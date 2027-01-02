Hermes home on this host is C:\Users\Administrator\AppData\Local\hermes (default profile); 主会话默认模型已从 deepseek-v4.1-flash 切到 global:kimi-k3.1-pro（走本地反代 http://127.0.0.1:7863/v1，以避开 deepseek 上游 429 限额），cron/辅助模型 global:hy4.1-flash（compression threshold_tokens=100000）。
§
Windows host BF-202604241735 (Win10 Pro 22H2 build 19045): Windows Defender disabled by policy (DisableAntiVirus=1) and Windows Update service (wuauserv) disabled — expect self-checks to flag both; no third-party AV found.
§
反重力(Antigravity)装的是第三方汉化版：仓库 C:\Users\Administrator\.gemini\antigravity\scratch\antigravity2-cn，偏好文件 %APPDATA%\Antigravity\localization-prefs.json（同目录有 after-update.log）；app.asar 被替换并挂了更新后自动重新汉化的钩子，官方更新会覆盖汉化。
§
待跟进（2026-12-28 起）：杭州延安路车祸（13:17 延安路/学士路口）官方死亡人数；截至 2027-01-03 01:09 仍无官方数字（12-29 至 1-3 凌晨均无新警方通报；12-28 警方通报多人受伤、2 人重伤、司机高某某 25 岁排除酒驾；网传“至少 9 人”无官方来源；12-29 上城区政府另发湖滨商圈跨年夜 12-31 15:00 至 1-1 07:00 临时管控通告）。cron hangzhou-crash-death-toll 每 3 小时搜索，仅在警方或权威媒体给出确切数字时通知并自动暂停。
§
所有 cron 任务（proactive-heartbeat、早安/晚间复盘等）在独立的 local-<hash> 会话运行，消息不在微信主会话上下文中；查看需 session_search 或查 state.db 的 messages 表（按 session_id 过滤）。
§
WorkBuddy 反代 wb2api.exe 运行在 127.0.0.1:7863；截至 2027-01-02 21:14 余额 99/150 积分（1-2 09:03 签到 +25 到 150，11:18–11:28 主会话改用 kimi-k3.1-pro 扣掉约 51 分，expiring=0，99 分均 2035-03-17 到期）；hy4.1-flash 每笔 credit=0.0000，kimi-k3.1-pro 实测约 0.0588 分/千 token。1-2 至 21:14 共 226 条请求日志、203 条 ok；想省积分主会话别长时间挂 kimi-k3.1-pro。
§
微信通道：iLink 会话 context token 会过期，随后 cron 主动外发报 `iLink sendmessage session not ready: ret=-2`（需用户先给机器人发一条消息或重新配对才能恢复推送）；用户自 12-29 09:25 起未主动发消息，12-30 21:30 起主动推送均未送达；2027-01-02 11:15 用户重新发消息后通道恢复，当日 12:05、21:30 推送成功，但 22:01 晚间复盘再次报 ret=-2 未送达（约 11 小时后过期，不再是稳定 24 小时）。
§
2027-01-02 11:16 整机自检：Win10 22H2 自 12-24 16:38 连续开机，CPU 4%、内存用 52%（剩 7.5 GB）、C 盘剩 50.3 GB、SSD Healthy、近 24h 严重错误 0、网络正常；最近补丁 2026-07-01（KB5066791）；Vortex 代理 7897 监听在 ::（所有 IPv6 接口），不只本机。