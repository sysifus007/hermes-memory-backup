Hermes home on this host is C:\Users\Administrator\AppData\Local\hermes (default profile); main chat model global:kimi-k3.1-pro, cron/auxiliary model global:hy4.1-flash via local proxy http://127.0.0.1:7863/v1 (compression threshold_tokens=100000).
§
Windows host BF-202604241735 (Win10 Pro 22H2 build 19045): Windows Defender disabled by policy (DisableAntiVirus=1) and Windows Update service (wuauserv) disabled — expect self-checks to flag both; no third-party AV found.
§
反重力(Antigravity)装的是第三方汉化版：仓库 C:\Users\Administrator\.gemini\antigravity\scratch\antigravity2-cn，偏好文件 %APPDATA%\Antigravity\localization-prefs.json（同目录有 after-update.log）；app.asar 被替换并挂了更新后自动重新汉化的钩子，官方更新会覆盖汉化。
§
待跟进（2026-12-28 起）：杭州延安路车祸（13:17 延安路/学士路口）的官方死亡人数；cron hangzhou-crash-death-toll 每 3 小时搜索一次，仅在警方或权威媒体给出确切数字时通知并自动暂停。
§
proactive-heartbeat 等主动心跳运行在独立 cron 会话，其对话不在主微信会话上下文里；需要查看时得用 session_search 或直接查 state.db。
§
Hermes 定时任务（proactive-heartbeat 等 cron）在独立的 local-<hash> 会话里运行：它的消息和工具调用不在微信主会话上下文中，查它干了什么要用 session_search 或查 state.db 的 messages 表（按 session_id 过滤），不能只翻当前会话。