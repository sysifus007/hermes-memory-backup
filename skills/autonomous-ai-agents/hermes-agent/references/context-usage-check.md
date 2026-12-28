# Context usage check ("上下文情况，评估是否需要压缩")

Read the numbers from Hermes' own stores — never estimate.

## Procedure

1. **Current context size** = the `in=` value of the latest `API call #N: model=... in=<tokens> out=<tokens> ...` line for this session in `$HERMES_HOME/logs/agent.log` (`grep <session_id> logs/agent.log | grep "API call #" | tail -1`). `in` is the prompt actually sent, i.e. the live context.
2. **Model window**: `$HERMES_HOME/context_length_cache.yaml` maps `<model>@<base_url>: <tokens>` (a local proxy model can report e.g. 1,000,000). The model key is `model.default` in `config.yaml` plus `model.base_url`.
3. **Compression threshold**: defaults live in `hermes-agent/hermes_cli/config_defaults.py` → `compression`: `threshold: 0.50` (floored at 0.75, raise-only, for windows under 512K), `threshold_tokens: None`, `target_ratio: 0.20`, `tail_mode: lean`, `protect_last_n: 20`. No `compression:` block in `config.yaml` means the defaults apply. Trigger = threshold × window.
4. **Has it ever compressed?** `select count(*) from messages where session_id=? and compacted=1` in `$HERMES_HOME/state.db` (0 = never); also grep the session's log lines for `compress`/`compact` — none means it never fired.
5. **Session shape for the report**: the `sessions` row (`message_count, tool_call_count, input_tokens, output_tokens, cache_read_tokens, api_call_count`) and `select role,count(*),sum(length(content)) from messages where session_id=? group by role` — `tool` messages are usually the bulk of the characters.
6. **Report**: current tokens + % of window, threshold and remaining headroom, whether compression has run, message/tool counts and tool-output volume, growth (first vs latest `in=` for the session), then a one-line verdict (e.g. "不需要压缩"). Offer the levers: manual `/compress`, `compression.proactive_prune_tokens` (0 = off) for earlier pruning of old tool output, `compression.threshold`.

## Pitfalls

- `in=` can dip between calls when bulky tool outputs drop out of the prompt; judge the trend, not one reading.
- `sessions.input_tokens` is cumulative across every API call — do not quote it as the current context size.
- `sessions.message_count` can lag the `messages` table count; use the table count when reporting message numbers.
