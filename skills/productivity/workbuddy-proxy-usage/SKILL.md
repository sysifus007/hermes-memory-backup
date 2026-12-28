---
name: workbuddy-proxy-usage
description: Query WorkBuddy2API proxy usage, tokens, and balance.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [workbuddy, wb2api, proxy, usage, billing, sqlite, local-data]
    related_skills: [vpn-traffic-bill, hermes-agent]
---

# WorkBuddy2API reverse-proxy usage ("workbuddy 反代的用量")

## When to Use

"看一下 workbuddy 反代的用量" / "WorkBuddy 用量" / "wb2api 用了多少" — the user runs a local reverse proxy `wb2api.exe` (WorkBuddy2API, project `workbuddy2api-panel`) that fronts a WorkBuddy account. Answer from its data files, not by asking the panel web UI (its `/panel/api/*` endpoints return 401 without the panel token).

## Where the data lives

Project dir: `C:\Users\Administrator\.gemini\antigravity\scratch\workbuddy2api-panel` (launched by `start.bat` / `wb2api.lnk`, listens `127.0.0.1:7863`).

- `config.json` — `listen`, `api_key`, `accounts`, `pool`, `logging`; no price fields.
- `data/usage.json` — `{"saved": ISO, "buckets": [ … ]}`. Bucket keys: `s` = `h:YYYY-MM-DDTHH` (local time), `r` realm, `u` account uid, `m` model, `q` requests, `e` errors, `p` prompt tokens, `c` completion tokens, `t` total tokens, `ch` cache-hit tokens, `cm` cache-miss tokens, `l`/`ln` latency sum/count, `v`/`vn` a credit-like value and its sample count. Buckets older than ~90 days are folded into day buckets with the same shape.
- `data/state.json` — per-account `credits` (remaining), `credits_total`, `credits_expiring`, `credits_expiry_buckets[{date,expires_at,remain}]`, `success_count`, `last_success`, `last_checkin_day`, `token_usage{request_count,usage_count,prompt_tokens,completion_tokens,total_tokens,last_latency_ms,last_used_at,last_model}`, `model_costs`.
- `data/balance_history.json` — `{"points":[{"t": epoch, "u": uid, "c": credits}]}`, sampled every 30 min; credits only ever rise here because they come from daily check-in.
- `data/credit-history.json` — check-in deltas (`delta`, `before`, `after`).
- `data/request-logs/requests-YYYY-MM-DD.jsonl` — one JSON per request: `time, path, model, status, ok, duration_ms, ttfb_ms, prompt_tokens, completion_tokens, total_tokens, cache_hit_tokens, cache_miss_tokens, reasoning_effort, client_ip, user_agent`. Retention 7 days.
- `data/panel-logs/panel-YYYY-MM-DD.jsonl` — the panel's chat lines (`#883 | 18:45:32 | model | stream | 200 | account | TTFB=… | tok=… | cache=99% | … | credit=0.0000 | …`).
- Daemon log: `%APPDATA%\workbuddy2api\wb2api-YYYY-MM-DD.log` (daily, 7 days).

## Procedure

1. Confirm the proxy is up: `tasklist | grep -i wb2api` (if not running, say so; the data files are still readable up to their `saved` timestamp).
2. Run the bundled aggregator: `python <skill_dir>/scripts/wb_usage.py` (optional `--dir <project dir>`). It prints: today's totals (requests, errors, prompt/completion/total tokens, cache-hit ratio), today's per-hour table, all-time totals, per-model totals, and the account balance / expiry buckets.
3. Report in Chinese, compact: service state + listen addr + account; today's window (`saved` time and first/last request time), requests, errors, tokens (prompt + completion = total), cache-hit %, avg/max duration; a small per-hour table (only the hours that matter); balance `credits/credits_total` plus expiring buckets; all-time totals since first bucket.
4. Caveats to state when relevant: this model bills `credit=0.0000` per request (check a panel-log line) so the panel's "今日消耗积分" is 0 and the balance only grows from check-in; the `v` field in usage buckets is NOT the account credit balance — do not sum it as 积分; `request-logs` count can slightly exceed `usage.json` (usage is flushed periodically, `saved` shows how fresh it is).

## Pitfalls

- Do not call `python -c` with the aggregation SQL/JSON under MSYS bash — write a `.py` file (the bundled script) instead.
- `/panel/api/usage`, `/panel/api/stats`, `/panel/api/summary` all return 401; `/panel` 307-redirects to a login page. Read the files, don't scrape the panel.
- Only one account is configured here (`toshahilk@gmail.com`, uid `b3c86c02-…`), one model `global:deepseek-v4.1-flash`, and all traffic is `/v1/chat/completions`; if a different model shows up, group by `m`.
- The proxy is the same endpoint Hermes itself uses (`config.yaml` → `model.base_url: http://127.0.0.1:7863/v1`), so most of the traffic is this agent's own conversation — mention that when the numbers look large.
- `credits_expiry_buckets` matters: expiring credits (e.g. a few hundred due within days) are worth flagging to the user.

## Support files

- `scripts/wb_usage.py` — aggregate usage.json / state.json / request-logs into a compact summary.
