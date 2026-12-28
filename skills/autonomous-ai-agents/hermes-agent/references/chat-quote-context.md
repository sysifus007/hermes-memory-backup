# Resolving a quoted / replied chat message

When the user replies to a message on a chat platform, Hermes prepends a quote marker (`[引用: msg <id>]` on WeChat) to the turn text and does **not** include the quoted body. The id is a platform pointer, not a Hermes key: grepping `$HERMES_HOME` for it matches only `logs/agent.log` (the turn line) and `state.db-wal`. Do not expect to look the content up by id directly.

## Finding what was quoted (WeChat)

1. Read `$HERMES_HOME/weixin/seen_message_ids.json`: `{"message_ids": {"<id>": <epoch seconds>}}` for recent **inbound** messages (the gateway's dedupe set).
2. WeChat ids rise monotonically with time, so bracket the quoted id between the two nearest recorded ids to get the time window in which the quoted message was sent.
3. An id that is absent from the file but brackets cleanly is an **outgoing (assistant)** message from that window. Match it to what the bot actually sent: `state.db` table `messages` (`session_id, role, content, timestamp`), or the `conversation turn: ... msg='[引用: ...]'` lines in `logs/agent.log`.
4. **Search ALL sessions in the window, not just the current one.** Cron/heartbeat runs are their own sessions in `state.db` (`session_id` like `local-…`, `sessions.source = 'cron'`, title like `proactive-heartbeat · Dec 28 18:32`) but their output is delivered into the same chat. Query `select session_id, role, content from messages where timestamp between <t0> and <t1> and role='assistant' order by id` with no `session_id` filter; if the id hits a `local-…` session, that is the one that spoke. When the quoted message describes something seen on screen ("屏幕中间挂着一个弹窗"), check that session's tool calls: `select tool_name, content from messages where session_id='<that session>' and tool_name='computer_use'` — the `computer_use` (cua-driver) window list / SOM screenshot is how it saw the desktop; the main chat session never took a screenshot.
5. If the window contains a single assistant message (the previous reply), that is the quoted one.

## Answering

- A bare "what is this" on a quote wants the most opaque element of that message explained in plain language, not the message re-sent.
- If the whole previous reply was quoted and it was a list or report, explain the concept behind it (what the thing is, what the newest entry did) and offer to expand one named row.
- The `[引用: msg <id>]` prefix is stored verbatim in the user message content, so FTS / `session_search` on the quote text finds the turn.
- When the user says "这是你自己说的" about a message you cannot find in the current session, do not deny it from the current-session history alone — search every session in the bracketed time window first (step 4). If it came from a cron/heartbeat session, own it: name the job/session, quote what it said, and explain the difference (e.g. that run used `computer_use` screenshots; this chat session did not). Also do not claim "I cannot see the screen" as a blanket fact — the `computer_use` tool exists and heartbeat runs may use it.
