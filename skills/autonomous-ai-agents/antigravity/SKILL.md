---
name: antigravity
description: "Drive Antigravity (反重力): tasks, prompts, phone QR."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [antigravity, ide, sqlite, local-data]
    related_skills: [computer-use, hermes-agent]
---

# Antigravity (反重力) task inspection

## When to Use

Use when the user asks what Antigravity ("反重力") tasks/chats exist, whether one is still running, what the latest one did, asks to open ("打开反重力") the app, or says to send something to it ("把这个发给反重力"). Read status from Antigravity's local SQLite stores, not from the UI; submit prompts through the desktop UI (see references/send-prompt-ui.md).

The user calls Google Antigravity "反重力". "看看反重力的任务" means: list the tasks/conversations in the Antigravity IDE, their status, and what the latest one is doing.

## Where the data lives (Windows)

- `~/AppData/Roaming/Antigravity/` — Electron shell state: `app_storage.json` (UI prefs, last selected project, embedded browser history), `window_state.json`, `logs/`.
- `~/.gemini/antigravity/` — the real data root:
  - `conversation_summaries.db` — SQLite, table `conversation_summaries`, one row per task: `conversation_id, title, preview, step_count, last_modified_time, status, workspace_uris, project_id, agent_name, parent_conversation_id, not_fully_idle, killed`.
  - `conversations/<conversation_id>.db` — per-task SQLite, table `steps(idx, step_type, status, step_payload BLOB …)`; payloads are protobuf.
  - `brain/<conversation_id>/` — scratch artifacts; `agyhub_summaries_proto.pb`, `antigravity_state.pbtxt`.
- Is the app running: `tasklist | grep -i antigravity` (Antigravity.exe + language_server.exe).

## Procedure

1. `python <skill_dir>/scripts/agy_tasks.py 20` → recent tasks (title, steps, status flags, workspace) plus any unindexed conversation dbs. Or query `conversation_summaries` ordered by `last_modified_time desc` directly.
2. Cross-check for a task in progress: compare the newest `conversations/*.db` mtime against the newest summary row. A running task has a db written in the last few minutes and may not appear in `conversation_summaries` yet. Match its first user message against the summary table before calling it a new task: if it matches an existing row, the db is a checkpoint of that task — report it under the existing title.
3. Read what the newest task actually did: `python <skill_dir>/scripts/agy_tasks.py --conv <id-prefix> --steps 5`.
4. Report: total task count, status breakdown (all `CASCADE_RUN_STATUS_IDLE` = nothing running), recent tasks with LOCAL times, and the outcome of the newest one. If the newest task set up Hermes cron jobs, confirm they are live with `hermes cron list` before saying so.

## Reporting

- Lead with the answer: total task count + status line (all idle = nothing running), then the newest task's outcome. Do not just dump the raw table.
- Gloss every English task title with a one-line Chinese description of what the task actually did and produced. Raw English titles are opaque to this user and trigger a follow-up asking what they are; saying what the task was preempts it.
- When the user quotes the report and asks what it is, explain the concept rather than repeating the list: Antigravity is Google's agentic coding IDE installed on this PC (`~/AppData/Roaming/Antigravity`, `~/.gemini/antigravity`), a task is one chat with its built-in agent; then say what the newest task did. Offer to expand one named row.

## Launching the app ("打开反重力")

- The executable is `~/AppData/Local/Programs/antigravity/Antigravity.exe` (per-user install, NOT under `Program Files`).
- Launch from MSYS bash with PowerShell: `powershell -NoProfile -Command "Start-Process -FilePath 'C:\Users\Administrator\AppData\Local\Programs\antigravity\Antigravity.exe'"`. `cmd //c start "" "<path>"` only printed the cmd banner and did not start the app.
- Verify it is really up: `tasklist | grep -i antigravity` should show several `Antigravity.exe` processes plus `language_server.exe`; wait ~10-15s and check again before telling the user it is open.
- The app can start and then exit on its own within ~10s (log ends with `Shutting down language server…`). When that happens, say so and read the last lines of `~/AppData/Roaming/Antigravity/logs/main.log` instead of claiming success. WSL probe errors in that log are noise, not the cause.
- On launch a Windows Security Alert dialog (`Windows 安全中心警报`, `rundll32.exe`) may appear in the middle of the screen asking whether to allow `language_server.exe` / `Antigravity.exe` through the firewall. The user has cleared these processes (bidirectional Allow firewall rules exist), so do not click the dialog on their behalf — just tell them it is there. If a previous heartbeat session already reported such a dialog, the `rundll32.exe` process may still be alive; say so instead of re-discovering it.
- `window_state.json` holds only the last saved geometry (`x,y,width,height,isMaximized`) — it is not evidence of what is currently on screen; only `computer_use` screenshots are.

## Sending a prompt to Antigravity ("把这个发给反重力")

No CLI/HTTP endpoint accepts a chat prompt — drive the window with `computer_use`. Short version: `list_windows` → `capture` (find the composer at the bottom of the main pane) → set the prompt on the clipboard with PowerShell `Set-Clipboard` → `program` cell `click(700,735); key('ctrl+a'); key('ctrl+v'); wait(800); shot()` → verify the text landed → `key('Return')` → confirm a new `CASCADE_RUN_STATUS_RUNNING` row in `conversation_summaries.db`. Paste, don't `type()`, for Chinese text. Full recipe, coordinate spaces and gotchas: `references/send-prompt-ui.md`.

## Phone remote control (QR pairing)

"我要用手机连接电脑上的反重力 / 截图扫码连接界面给我": Settings (bottom-left gear) → 运行环境 → 远程控制 → toggle 「启用远程控制」 on → click the QR thumbnail → dialog 「在远程控制中打开」 → crop the large QR from the `computer_use` screenshot, upscale, add a white quiet zone, send with `MEDIA:`. The feature is off by default and the link is one-time (send the QR image, not the link text). Full recipe: `references/remote-control-qr.md`.

## Pitfalls

- `last_modified_time` in `conversation_summaries` is UTC; file mtimes are local. Convert before quoting times to the user (this host is UTC+8).
- Several `conversations/*.db` and `brain/` dirs are checkpoints of the SAME task — identical first user message, different ids. Dedupe by the first step's user text, not by id.
- `step_payload` is protobuf. Decode bytes as UTF-8 with `errors='ignore'` and regex CJK/ASCII runs; do not try to parse the protobuf schema.
- Do not inline a non-trivial Python regex inside `python -c "..."` under MSYS bash — quoting/escaping breaks the pattern. Write a `.py` file to the scratch dir or use the bundled script.
- `status` values: `CASCADE_RUN_STATUS_IDLE` = finished. `not_fully_idle` / `killed` columns flag the rest; a task missing from the summary table entirely is usually the one currently open.
- Task workspaces often point at `~/.gemini/antigravity/scratch/...` — read `workspace_uris` (URL-encoded `file:///` URIs) to see where a task worked.
- The user conflates the two assistants: they also ask Antigravity about Hermes (pasting Hermes chat screenshots) and may attribute an Antigravity reply to Hermes ("前边你有发了一个 self-improvement"). When a claimed message is missing from Hermes `state.db`, grep the Antigravity `conversations/*.db` step payloads for the term before saying it does not exist — e.g. the harness comparison reply describes Hermes as a "self-improving learning loop" (long-term memory, automatic skill authoring). Report the two possible sources and ask which one they meant rather than guessing.

## Support files

- `scripts/agy_tasks.py` — list recent Antigravity tasks / dump recent steps of one conversation.
- `references/send-prompt-ui.md` — how to submit a prompt to the Antigravity window with `computer_use` (clipboard paste, coordinate spaces, send/verify).
- `references/remote-control-qr.md` — enable remote control and hand the phone-pairing QR to the user.
- App data lives under `~/.gemini/antigravity/` and the Electron shell state under `~/AppData/Roaming/Antigravity/`.
