# Pairing a phone with Antigravity (remote control QR)

Use when the user says "我要用手机连接电脑上的反重力" / "截图扫码连接界面给我" — they want the QR code that lets a phone drive the Antigravity desktop app.

## Where the feature lives

- Settings modal (gear at the bottom-left of the sidebar; screenshot coords ~(17,776) on the 1456x788 capture) → 运行环境 → 远程控制.
- It is **off by default**: toggle 「启用远程控制」 ("从其他设备操作本地智能体").
- After enabling it shows a 设备名称 field, a QR thumbnail (AX button `显示远程控制二维码`) and a 「复制链接」 button.

## Recipe

1. `computer_use(action="program", code="click(17,776); wait(1200); shot()", delivery_mode="foreground")` — opens the settings modal.
2. Search for the section: `press(<index of 搜索设置 ComboBox>)`, `type('远程')`, then the results list shows `启用远程控制 运行环境 › 远程控制` → `press(<that index>)`. (Or click the 运行环境 nav row directly.)
3. `press(<index of the 启用远程控制 button>)`; wait ~1.5s; the QR thumbnail appears in the row.
4. Click the thumbnail (`press(<显示远程控制二维码>)`) → dialog 「在远程控制中打开」 with a large QR (~167 px in the 1456x788 capture), the link text and 复制链接.
5. Crop the QR out of the returned screenshot, upscale 3x (nearest), add ~60 px white border (quiet zone), save PNG in the scratch dir, send with `MEDIA:<path>`.
6. Verify with `vision_analyze`: three finder patterns present and a white margin around them — a tight crop with no quiet zone scans poorly.

## Notes / pitfalls

- The QR/link is a Google AccountChooser URL continuing to `https://antigravity.google.com/r/<installation-uuid>-v2`; scanning asks to sign in with the same Google account (toshahilk@gmail.com on this host).
- Treat it as one-time: the dialog says 「一次性链接 — 请勿在对话中分享」. Send the QR image, not the link text; if scanning fails, point the user at the 复制链接 button instead.
- Flipping 启用远程控制 is a persistent setting change — tell the user you turned it on.
- `wait(ms)` inside a `program` cell is capped at 1500 ms per step; a 2000 ms wait fails with `run_steps_invalid`.
- The settings modal exposes real Button rows in the AX dump, so `press(index)` works there — unlike the chat composer, which has no Edit row.
- A pending update banner (「重启以完成更新」) does not block settings or QR generation.
