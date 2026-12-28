# Sending a prompt to Antigravity via the desktop UI

Use when the user says "把这个发给反重力" / "让反重力做 X". There is no CLI or HTTP endpoint for submitting a chat prompt, so drive the Antigravity window with `computer_use`.

## Recipe (worked on Antigravity 2.43.x, Windows 10)

1. `computer_use(action="list_windows")` → find `Antigravity.exe` (pid, window_id). Confirm it is running; if not, launch it first (see SKILL.md).
2. `computer_use(action="capture", pid=<pid>, window_id=<wid>, mode="som")` — read the screenshot to locate the composer box (bottom centre of the main pane, placeholder `随时提问，@ 可提及，/ 可执行操作`).
3. Put the prompt on the clipboard — CJK text pastes reliably, direct `type()` of Chinese does not:
   `powershell -NoProfile -Command "Set-Clipboard -Value '<prompt>'"`
4. In `computer_use(action="program", delivery_mode="foreground", code=...)`, using **screenshot-local pixels**:
   `click(700,735); key('ctrl+a'); key('ctrl+v'); wait(800); shot()`
   (click directly on the placeholder text area; a click in the middle of the box plus `type()` did nothing in practice).
5. Verify the text is in the box from the returned screenshot/vision summary **before** sending. If the box still shows the placeholder, re-capture and click again — do not re-type blind (duplicate text).
6. `key('Return')` to send. The window title flips to the prompt text; the sidebar gains a new conversation row.
7. Confirm it started: `conversation_summaries.db` gets a new row with an auto title and `CASCADE_RUN_STATUS_RUNNING` (see `scripts/agy_tasks.py`).

## Coordinate spaces (easy to get wrong)

- Screenshot returned by capture is 1456x788 while the desktop/window is 1920x1040 (scale ~1.32x).
- `program`-mode `click(x,y)` / `drag(...)` take **screenshot pixels**.
- The single-action `click` with `coordinate=[x,y]` takes **native desktop pixels** (element `bounds` are native too).
- Derive click points from the screenshot for `program`, from element bounds for the `coordinate` action — mixing them lands off-target.

## Other gotchas

- `bind(pid, window_id)` cannot appear as a step inside `program` code (`run_steps_invalid: expected an input action`). Call `shot()` first (it refreshes the window list and binds the frontmost/target window), or `bind(...)` as its own call.
- The Antigravity webview exposes no Edit/TextBox row in the AX dump (only Text/Button/Group/Hyperlink/Document, ~183 rows), so `press(index)` cannot focus the composer — click by coordinate.
- The window may be maximized with rect (-8,-8)-(1928,1048); verify with `GetWindowRect` if clicks seem off.
- Before typing, make sure the app is not showing the `重启以完成更新` pending-update state in a way that blocks input — if typing produces nothing after two attempts, check `~/AppData/Roaming/Antigravity/logs/main.log`.
