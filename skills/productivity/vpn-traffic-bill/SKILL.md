---
name: vpn-traffic-bill
description: Query the user's Mihomo/VPN traffic bill and usage.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [vpn, mihomo, traffic, billing, sqlite, local-data]
    related_skills: [hermes-agent]
---

# VPN (Mihomo) traffic bill

## When to Use

"查询我的 VPN 账单" / "流量账单" / "今天 VPN 用了多少" — the user runs a local Mihomo (Clash Meta) traffic monitor that records per-connection usage and multiplier-weighted billed bytes. Answer from its SQLite DB, not from the proxy provider's website.

## Where the data lives

- Project: `~/mihomo-traffic-monitor/` (Windows: `C:\Users\Administrator\mihomo-traffic-monitor`)
  - `config.json` — `vortex_dir` (proxy client config dir, `~/.config/com.vortex.helper`), `default_multiplier`, `multiplier_overrides`, `poll_interval_sec`, `flush_interval_sec`, `big_conn_threshold_mb`, `retention_days`. **No price/currency field.**
  - `data/traffic.db` — SQLite (WAL):
    - `hourly_traffic(date, hour, route_type, proxy_group, node_name, multiplier, process, host, rule, up_bytes, down_bytes, billed_bytes, conn_hits)`
    - `daily_kernel_totals(date, kernel_up_bytes, kernel_down_bytes, tracked_up_bytes, tracked_down_bytes, samples, updated_at)`
    - `big_connections(conn_id, date, start_time, last_seen, route_type, proxy_group, node_name, multiplier, process, host, rule, up_bytes, down_bytes, billed_bytes)`
  - `reports/traffic_<from>_to_<to>.csv` + `reports/traffic_report_<from>_to_<to>.html` — produced by `report.py --days 7 --match-audit --export-html`.
  - `查看账单.bat` — regenerates the 7-day report and opens the HTML.
  - `data/collector.pid`, `logs/collector.log`; `管理监控.ps1` starts/stops the collector.
- Collector process: `cat data/collector.pid`, then `tasklist | grep -i python`.

## Procedure

1. Confirm the monitor is alive and fresh: read `collector.pid`, then `select max(updated_at) from daily_kernel_totals`.
2. Aggregate with a scratch `.py` file (not `python -c` — regex/SQL quoting breaks under MSYS bash):
   - totals from `hourly_traffic`: `sum(up_bytes), sum(down_bytes), sum(billed_bytes)`
   - `group by route_type` (DIRECT bills 0)
   - `group by node_name, multiplier`
   - `group by process`; top-10 `host`; all rows of `big_connections`
3. `billed_bytes = (up_bytes + down_bytes) * multiplier`. Report both actual MB and 倍率折算 MB.
4. Answer in Chinese, compact: date + data window (`big_connections.start_time` → `daily_kernel_totals.updated_at`), total MB up/down, billed MB, table by process, top hosts, big connections, and the path to the HTML report / `查看账单.bat`.
5. State the caveats in the reply: the monitor only covers since it started (window is minutes if it just launched); config has no per-GB price, so this is a **traffic** bill (扣费流量), not money; if the user wants the provider account balance/renewal, that is the airport site behind the `proxy_group` label (e.g. 拓扑门topman8848.com), not this DB.

## Pitfalls

- When "VPN 账单" has no path attached and no obvious monitor dir, check Chrome history for the term: copy `~/AppData/Local/Google/Chrome/User Data/Default/History` to the scratch dir first (the live DB is locked while Chrome runs), then `select url, title, last_visit_time from urls` and grep `vpn|账单|机场|订阅`. A `file:///…/mihomo-traffic-monitor/reports/traffic_report_….html` title "Mihomo 流量账单" points straight at the project.
- The DB is WAL and the collector flushes every `flush_interval_sec` (15 s) — numbers trail live traffic; read with a plain sqlite3 connection, no need to stop the collector.
- `hourly_traffic` has rows only for hours that carried proxied traffic — do not present the day as complete when the collector started mid-day.
- `node_name` suffixes like `|2x` match the `multiplier` column; DIRECT rows have multiplier 0.
- `language_server.exe` is Antigravity's (反重力) backend process, not malware — the user has explicitly cleared it (防火墙双向 Allow). Report its traffic normally, never flag it as suspicious or suggest blocking it.
- Never invent money amounts: with no price in config, say "扣费流量" and offer to open the airport's account page instead.
