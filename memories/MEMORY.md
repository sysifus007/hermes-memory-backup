Hermes home on this host is C:\Users\Administrator\AppData\Local\hermes (default profile); 主会话默认模型已从 deepseek-v4.1-flash 切到 global:kimi-k3.1-pro（走本地反代 http://127.0.0.1:7863/v1，以避开 deepseek 上游 429 限额），cron/辅助模型 global:hy4.1-flash（compression threshold_tokens=100000）。
§
Windows host BF-202604241735 (Win10 Pro 22H2 build 19045): Windows Defender disabled by policy (DisableAntiVirus=1) and Windows Update service (wuauserv) disabled — expect self-checks to flag both; no third-party AV found.
§
反重力(Antigravity)装的是第三方汉化版：仓库 C:\Users\Administrator\.gemini\antigravity\scratch\antigravity2-cn，偏好文件 %APPDATA%\Antigravity\localization-prefs.json（同目录有 after-update.log）；app.asar 被替换并挂了更新后自动重新汉化的钩子，官方更新会覆盖汉化。
§
待跟进（2026-12-28 起）：杭州延安路车祸（13:17 延安路/学士路口）官方死亡人数；截至 2027-01-01 08:30 仍无官方数字（12-29、12-30、12-31 及 1-1 凌晨均无新警方通报；12-28 警方通报多人受伤、2 人重伤、司机高某某 25 岁排除酒驾；网传“至少 9 人”无官方来源；12-29 上城区政府另发湖滨商圈跨年夜 12-31 15:00 至 1-1 07:00 临时管控通告）。cron hangzhou-crash-death-toll 每 3 小时搜索，仅在警方或权威媒体给出确切数字时通知并自动暂停。
§
所有 cron 任务（proactive-heartbeat、早安/晚间复盘等）在独立的 local-<hash> 会话运行，消息不在微信主会话上下文中；查看需 session_search 或查 state.db 的 messages 表（按 session_id 过滤）。
§
WorkBuddy 反代 wb2api.exe 运行在 127.0.0.1:7863；截至 2027-01-01 08:30 余额 125/125 积分（12-31 23:59:59 到期的 125 分已作废；剩余 25 分 2027-01-31 到期，100 分 2035-03-17 到期；12-31 签到后 last_checkin_day=2026-12-31）；1-1 00:00-08:30 共 26 次请求、0 报错、约 56.6 万 tokens。该模型每笔 credit=0.0000，面板“今日消耗积分”显示 0，余额主要靠每日签到 +25 涨。
§
微信通道：iLink 会话 context token 在约 24 小时无用户主动发消息后会过期，随后 cron 主动外发报 `iLink sendmessage session not ready: ret=-2`（需用户先给机器人发一条消息或重新配对才能恢复推送）；用户自 12-29 09:25 起未主动发消息，12-30 21:30 早睡提醒、12-31 全天早安/早睡/晚间复盘等主动推送均未送达。