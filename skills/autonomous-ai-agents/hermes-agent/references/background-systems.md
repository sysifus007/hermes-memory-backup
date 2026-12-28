# Durable & Background Systems

Four systems run alongside the main conversation loop. Quick reference
here; full developer notes live in `AGENTS.md`, user-facing docs under
`apps/docs/content/en/user-guide/features/`.

### Delegation (`delegate_task`)

Spawn a subagent with an isolated context + terminal session.

- **Single:** `delegate_task(goal, context)`.
- **Batch:** `delegate_task(tasks=[{goal, ...}, ...])` runs children in
  parallel, capped by `delegation.max_concurrent_children` (default 10).
- **Background:** top-level calls run in the background wherever the
  session can receive a later message: a handle returns immediately and
  the result is posted back as a new message (the API server stores it
  for the client's next turn). One-shot runs, cron jobs, Kanban workers,
  stateless API requests, inline gateway chats and a call made while the
  background pool is full wait for their children inside the call. The
  `background` argument is ignored.
- **Nesting:** decided from depth, not per call: a child may delegate
  while depth stays below `delegation.max_spawn_depth` (default 1 =
  flat) and `delegation.orchestrator_enabled` is on.
- **Not durable.** A backgrounded child is still process-local — if the
  parent process exits, the child is lost. For work that must outlive
  the process, use `cronjob`;
  `terminal(background=True, persist_on_release=True)` survives the
  session ending, not a gateway or host shutdown.

Config: `delegation.*` in `config.yaml`.

### Cron (scheduled jobs)

Durable scheduler — `cron/jobs.py` + `cron/scheduler.py`. Drive it via
the `cronjob` tool, the `hermes cron` CLI (`list`, `add`, `edit`,
`pause`, `resume`, `run`, `remove`), or the `/cron` slash command.

- **Schedules:** duration (`"30m"`, `"2h"`), "every" phrase
  (`"every monday 9am"`), 5-field cron (`"0 9 * * *"`), or ISO timestamp.
  A bare duration is **recurring** (`"30m"` = every 30 minutes); `"in 30m"`
  and ISO timestamps (`"2026-12-28T21:30:00"`) are **one-shot**; 5-field cron
  is recurring. A naive ISO timestamp is read on the job's `--timezone`
  clock, so pass `--timezone Asia/Shanghai` for this user.
- **Reminders (the common request):** "remind me at 21:30" → one-shot:
  `hermes cron create "2026-12-28T21:30:00" --name early-sleep-reminder
  --deliver weixin --no-wrap-response --timezone Asia/Shanghai "<prompt>"`.
  "every day" → 5-field cron `"30 21 * * *"`. When the user extends an
  existing reminder to daily, **edit that job in place**
  (`hermes cron edit <id> --schedule "30 21 * * *"`) rather than creating a
  second one — two jobs means duplicate messages. `--no-wrap-response` keeps
  the cron header out of chat; the prompt should ask for natural first-person
  wording and say not to mention "定时任务"/"心跳".
- **Always confirm the job exists before telling the user it is set:**
  `hermes cron list | grep -A8 <id>` — one-shot shows `Repeat: 0/1`, cron shows
  `∞` and a `Next run`. If the `hermes cron create` terminal call was moved to
  the background (`yielded_to_background`, e.g. the user sent another message
  mid-run), poll `process_manage` for its output first, then verify with
  `cron list`.
- **Watch-and-notify jobs ("关注这条新闻，有 X 了通知我"):** create with `--continuity` (each run sees the previous run's output, so it can avoid repeats), `--no-wrap-response`, `--failure-deliver local`, and a prompt that states the known baseline, names the authoritative sources, says to output exactly `[SILENT]` when nothing new qualifies, and says to notify only on the confirmed condition (e.g. police-released death toll — never on rumor or speculation). Embed the job id in the prompt and end with "确认并通知后立即执行 `hermes cron pause <id>`" so the job stops itself once it has delivered; otherwise it polls forever. Changing the cadence later is `hermes cron edit <id> --schedule "every 3h"` in place.
- **Per-job knobs:** `skills`, `model`/`provider` override, `script`
  (pre-run data collection; `no_agent=True` makes the script the whole
  job), `context_from` (chain job A's output into job B), `workdir`
  (run in a specific dir with its `AGENTS.md` / `CLAUDE.md` loaded),
  multi-platform delivery.
- **Invariants:** 3-minute hard interrupt per run, `.tick.lock` file
  prevents duplicate ticks across processes, cron sessions pass
  `skip_memory=True` by default, and cron deliveries are framed with a
  header/footer instead of being mirrored into the target gateway
  session (keeps role alternation intact).

User docs: https://hermesagent.com/docs/user-guide/features/cron

### Curator (skill lifecycle)

Background maintenance for agent-created skills. Tracks usage, marks
idle skills stale, archives stale ones, keeps a pre-run tar.gz backup
so nothing is lost.

- **CLI:** `hermes curator <verb>` — `status`, `usage`, `run`, `pause`,
  `resume`, `pin`, `unpin`, `archive`, `restore`, `list-archived`, `prune`,
  `backup`, `rollback`.
- **Slash:** `/curator <subcommand>` mirrors the CLI.
- **Scope:** only touches skills with `created_by: "agent"` provenance.
  Bundled + hub-installed skills are off-limits. **Never deletes** —
  max destructive action is archive. Pinned skills are exempt from
  every auto-transition and every LLM review pass.
- **Cost:** the deterministic inactivity/prune sweep runs for free. The
  aux-model "consolidate overlapping skills into umbrellas" pass is
  **off by default** — opt in with `curator.consolidate: true` or
  `hermes curator run --consolidate`. Routine background curation costs
  zero tokens.
- **Telemetry:** sidecar at `~/.hermes/skills/.usage.json` holds
  per-skill `use_count`, `view_count`, `patch_count`,
  `last_activity_at`, `state`, `pinned`.
- **Seeing what the silent self-improvement pass changed:** every turn's
  background review runs in-process and is not delivered to chat; its edits
  are one JSON line each in `$HERMES_HOME/skills/.curator_ledger.jsonl`
  (`actor`, `action`, `skill`, `file_path`, before/after sha256), and each run
  leaves `agent.background_review: Background review complete ... result=skill`
  in `logs/agent.log`. Read the ledger before telling the user "nothing was
  changed" or reconstructing which skill a review touched.

Config: `curator.*` (`enabled`, `interval_hours`, `min_idle_hours`,
`stale_after_days`, `archive_after_days`, `backup.*`).
User docs: https://hermesagent.com/docs/user-guide/features/curator

### Kanban (multi-agent work queue)

Durable SQLite board for multi-profile / multi-worker collaboration.
Users drive it via `hermes kanban <verb>`; dispatcher-spawned workers
see a focused `kanban_*` toolset gated by `HERMES_KANBAN_TASK`, and
orchestrator profiles can opt into the broader `kanban` toolset. Normal
sessions still have zero `kanban_*` schema footprint unless configured.

- **CLI verbs (common):** `init`, `create`, `list` (alias `ls`),
  `show`, `assign`, `link`, `unlink`, `comment`, `complete`, `block`,
  `unblock`, `archive`, `tail`. Less common: `watch`, `stats`, `runs`,
  `log`, `dispatch`, `daemon`, `gc`.
- **Worker/orchestrator toolset:** `kanban_show`, `kanban_complete`,
  `kanban_block`, `kanban_heartbeat`, `kanban_comment`, `kanban_create`,
  `kanban_link`; profiles that explicitly enable the `kanban` toolset
  outside a dispatcher-spawned task also get `kanban_list` and
  `kanban_unblock` for board routing.
- **Dispatcher** runs inside the gateway by default
  (`kanban.dispatch_in_gateway: true`) — reclaims stale claims,
  promotes ready tasks, atomically claims, spawns assigned profiles.
  Auto-blocks a task after `failure_limit` consecutive spawn failures
  (default 2; configurable via `kanban.failure_limit` or per-task
  `max_retries`).
- **Isolation:** board is the hard boundary (workers get
  `HERMES_KANBAN_BOARD` pinned in env); tenant is a soft namespace
  within a board for workspace-path + memory-key isolation.

Project-linked tasks (worktree + branch by default under a Project's primary folder, when it has one):
`references/projects-and-folders.md`.
User docs: https://hermesagent.com/docs/user-guide/features/kanban
